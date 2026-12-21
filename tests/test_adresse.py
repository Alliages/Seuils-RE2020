"""
Adresse du projet : département et altitude remplis par la Géoplateforme (réponses simulées, sans réseau).
"""
from urllib.error import HTTPError, URLError

import pytest

from interface import adresse
from interface.parametres import ADRESSE_HORS_METROPOLE, ADRESSE_INDISPONIBLE, ADRESSE_INTROUVABLE
from tests.test_app import lancer


def simuler(monkeypatch, contexte="38, Isère, Auvergne-Rhône-Alpes", z=212.28, erreur=None):
    """Remplace les deux services ; contexte None = aucune adresse trouvée."""
    def reponse(url, **_params):
        if erreur:
            raise erreur
        if url == adresse.URL_ALTIMETRIE:
            return {"elevations": [{"z": z}]}
        return {"features": [] if contexte is None else [
            {"geometry": {"coordinates": [5.72, 45.19]}, "properties": {"label": "Lieu trouvé", "context": contexte}}]}
    monkeypatch.setattr(adresse, "_json", reponse)


def champ(app, cle):
    return next(c for c in [*app.sidebar.selectbox, *app.sidebar.text_input] if c.key == cle)


@pytest.mark.parametrize("metres,classe", [(-2, "<400m"), (399.9, "<400m"), (400, "400m-800m"), (800, "400m-800m"),
                                           (800.1, ">800m")])
def test_classe_altitude(metres, classe):
    assert adresse.classe_altitude(metres) == classe


def test_corse(monkeypatch):
    simuler(monkeypatch, contexte="2B, Haute-Corse, Corse")
    assert adresse.chercher("Bastia")["departement"] == "Corse Haute-Corse"


@pytest.mark.parametrize("reglage,message", [
    ({"contexte": None}, ADRESSE_INTROUVABLE),
    ({"contexte": "974, La Réunion"}, ADRESSE_HORS_METROPOLE),
    ({"z": -99999.0}, ADRESSE_INDISPONIBLE),
    ({"erreur": URLError("panne")}, ADRESSE_INDISPONIBLE),
    ({"erreur": HTTPError("", 400, "", None, None)}, ADRESSE_INTROUVABLE),
    ({"erreur": HTTPError("", 503, "", None, None)}, ADRESSE_INDISPONIBLE),
])
def test_erreurs(monkeypatch, reglage, message):
    simuler(monkeypatch, **reglage)
    with pytest.raises(adresse.AdresseErreur) as e:
        adresse.chercher("adresse")
    assert str(e.value) == message


def test_adresse_remplit_et_grise_puis_rend_la_main(monkeypatch):
    simuler(monkeypatch, z=950)
    app = lancer()
    assert not champ(app, "departement").disabled and not champ(app, "altitude").disabled
    champ(app, "adresse").input("Un lieu en Isère").run()
    assert not app.exception
    assert champ(app, "departement").disabled and champ(app, "altitude").disabled
    assert app.session_state["departement"] == "Isère" and app.session_state["altitude"] == ">800m"
    assert "38 – Isère (H1c)" in " ".join(m.value for m in app.markdown)
    assert any("Lieu trouvé" in c.value and "950 m" in c.value for c in app.sidebar.caption)
    assert app.query_params["dep"] == "Isère" and "Un lieu" not in str(app.query_params)     # adresse hors du lien
    # adresse effacée : champs de nouveau modifiables, valeurs gardées
    champ(app, "adresse").input("").run()
    assert not champ(app, "departement").disabled and app.session_state["departement"] == "Isère"


def test_echec_apres_une_adresse_trouvee(monkeypatch):
    simuler(monkeypatch)
    app = lancer()
    champ(app, "adresse").input("Grenoble").run()
    simuler(monkeypatch, contexte=None)
    champ(app, "adresse").input("zzzz").run()
    assert not champ(app, "departement").disabled and not champ(app, "altitude").disabled
    assert any(ADRESSE_INTROUVABLE in w.value for w in app.sidebar.warning)
