"""
Interface Streamlit : affichage, champs selon l'usage, sauvegarde et relecture par lien.
"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from interface import lien

# ─── Paramètres ──────────────────────────────────────────────────────────────
APP = str(Path(__file__).resolve().parent.parent / "app.py")
NB_SEUILS = 6
DELAI_S = 30


def lancer(params=None):
    app = AppTest.from_file(APP, default_timeout=DELAI_S)
    for nom, valeur in (params or {}).items():
        app.query_params[nom] = valeur
    return app.run()


def textes(app):
    return " ".join(m.value for m in app.markdown)


def test_affichage_par_defaut():
    app = lancer()
    assert not app.exception
    assert " ".join(m.value for m in app.tabs[0].markdown).count('class="carte-seuil"') == NB_SEUILS
    assert "Paris (H1a)" in textes(app)
    assert "déposé : 2025 à 2027, à partir du 1er juillet 2026" in textes(app)
    assert "référence" not in " ".join(c.value for c in app.caption)


def test_lien_relu_au_demarrage():
    app = lancer({"usage": "1", "dep": "Var", "pc": "2025 à 2027", "juillet": "0", "sref": "150"})
    assert not app.exception
    assert app.session_state["usage_id"] == 1 and app.session_state["departement"] == "Var"
    assert "83 – Var (H3)" in textes(app) and "avant le 1er juillet 2026" in textes(app)
    assert app.query_params["usage"] == "1" and app.query_params["v"]


def test_lien_invalide_ignore():
    app = lancer({"usage": "99", "sref": "abc", "cat": "7"})
    assert not app.exception
    assert app.session_state["usage_id"] == lien.DEFAUTS["usage_id"]


def test_categorie_3_proposee_seulement_si_possible():
    app = lancer({"usage": "2"})                       # logements collectifs : pas de catégorie 3
    choix = next(s for s in app.sidebar.selectbox if "Catégorie de contraintes" in s.label)
    assert choix.options == ["Catégorie 1", "Catégorie 2"]


def test_aller_retour_du_lien():
    valeurs = {**lien.DEFAUTS, "usage_id": 3, "sref": 1234.5, "igh": True, "categorie": 3, "nb_logements": 12}
    assert lien.lire(lien.parametres(valeurs)) == {k: v for k, v in valeurs.items() if v != lien.DEFAUTS[k]}


def test_nombre_de_logements_entier():
    app = lancer({"nl": "40.0"})
    assert app.session_state["nb_logements"] == 40 and isinstance(app.session_state["nb_logements"], int)
    assert lancer({"nl": "40.5"}).session_state["nb_logements"] == lien.DEFAUTS["nb_logements"]


def test_agrement_en_pourcentage_de_la_shab():
    app = lancer({"agr": "450", "sref": "3000"})
    assert any("15,0 % de la SHAB" in c.value for c in app.sidebar.caption)


def test_deux_onglets_et_icones():
    app = lancer()
    assert len(app.tabs) == 2 and "Extension et surélévation" in app.tabs[1].label
    assert any(":material/" in s.label for s in app.sidebar.selectbox)
    assert 'class="ico"' in textes(app)


def test_alerte_petite_surface_selon_usage():
    maison = lancer({"usage": "1", "sref": "45", "nl": "1"})
    assert any("art. 50-3, I)" in w.value for w in maison.warning)
    bureaux = lancer({"usage": "3", "sref": "49"})
    assert any("art. 50-3, III)" in w.value for w in bureaux.warning)
    assert not any("50-3" in w.value for w in lancer({"usage": "3", "sref": "50"}).warning)   # moins de 50 m²
    commerce = lancer({"usage": "17", "sref": "40"})
    assert any("RT2012" in w.value for w in commerce.warning)


def test_renvoi_extension_sous_200_m2():
    renvoi = lambda app: any("voir l’onglet" in m.value for m in app.sidebar.markdown)
    assert renvoi(lancer({"sref": "199"}))
    assert not renvoi(lancer({"sref": "200"}))


def test_explication_dh_au_dessus_de_1250():
    from seuils_re2020 import Projet
    from seuils_re2020.presentation import explication_dh
    projet = Projet(usage_id=2, zone="H3", altitude="<400m", sref=3000, periode_pc="2028 à 2030",
                    nb_logements=50, climatise=True)
    assert "H2d ou H3" in explication_dh(projet, 1400) and "Smoylgt" in explication_dh(projet, 1400)
    assert explication_dh(projet, 1250) == ""


def test_igh_grise_avant_juillet_2026():
    case = lambda app: next(c for c in app.sidebar.checkbox if "IGH" in c.label)
    avant = lancer({"pc": "2025 à 2027", "juillet": "0", "igh": "1"})
    assert case(avant).disabled and avant.session_state["igh"] is False
    apres = lancer({"pc": "2028 à 2030", "igh": "1"})
    assert not case(apres).disabled and apres.session_state["igh"] is True


def test_favicon_et_style_du_menu():
    """Favicon devant le titre et dans le menu ; une famille de couleur par étape, dans l'ordre du menu."""
    from interface import style
    from interface.parametres import ETAPES
    assert list(style.FAMILLE_ETAPE) == list(ETAPES)
    assert len(style.SECTEURS) == NB_SEUILS
    assert (Path(APP).parent / "static" / "favicon.svg").exists()
    html = textes(lancer())
    assert html.count(style.FAVICON_URL) == 2 and "bande-six" in html


def test_periode_2022_2024_avec_l_annexe_avant_2025():
    """1.1.0 : PC 2022-2024 de nouveau calculés, avec l'annexe avant le décret 2024-1258."""
    app = lancer({"pc": "2022 à 2024"})
    assert not app.exception and not app.error
    assert " ".join(m.value for m in app.tabs[0].markdown).count('class="carte-seuil"') == NB_SEUILS
    assert "avant le décret n° 2024-1258" in textes(app)
    assert any("Misurf)" in m.value for m in app.tabs[0].markdown)            # formule à Misurf unique
    assert any("2022-2024" in w.value for w in app.tabs[1].warning)           # régime des travaux à vérifier


def test_champs_propres_a_2022_2024():
    bureaux = lancer({"usage": "3", "pc": "2022 à 2024", "emprise": "1"})
    assert any("Emprise au sol" in c.label and c.value for c in bureaux.sidebar.checkbox)
    assert bureaux.query_params["emprise"] == "1"
    maison = lancer({"usage": "1", "pc": "2022 à 2024", "nl": "1", "sref": "120", "gaz": "1"})
    assert any("Dérogation gaz" in c.label and c.value for c in maison.sidebar.checkbox)
    assert "dérogation gaz (Icénergie_maxmoyen = 280) : oui" in textes(maison)
    # hors 2022-2024 : champs masqués, sans effet, absents du lien
    assert "emprise" not in lancer({"usage": "3", "emprise": "1"}).query_params


def test_usage_soumis_depuis_le_1er_mai_2026():
    hotel = {"usage": "8", "sref": "2000", "juillet": "0"}
    avant_mai = lancer({**hotel, "mai": "0"})
    assert not avant_mai.exception and len(avant_mai.tabs) == 0
    assert any("pas soumis à la RE2020" in e.value for e in avant_mai.error)
    assert any("Aucun seuil pour cet usage" in e.value for e in avant_mai.sidebar.error)
    mai_juin = lancer(hotel)
    assert len(mai_juin.tabs) == 2 and "entre le 1er mai et le 30 juin 2026" in textes(mai_juin)
    assert len(lancer({"usage": "8", "pc": "2022 à 2024"}).tabs) == 0


# ─── Accessibilité, bornes des champs, thème (1.2.0) ─────────────────────────
def page_html(app):
    return " ".join(m.value for m in app.markdown)


def test_titre_de_niveau_1_et_icones_masquees():
    html = page_html(lancer())
    assert html.count("<h1 ") == 1 and "<h2 " in html
    assert '<span class="ico">' not in html and 'class="ico" aria-hidden="true"' in html


def test_bornes_des_champs_alignees_sur_le_lien():
    app = lancer()
    sref = next(n for n in app.sidebar.number_input if n.key == "sref")
    assert sref.max == lien.VALEURS_MAX["sref"]
    hsp = next(n for n in app.sidebar.number_input if n.key == "hsp")
    assert hsp.max == lien.VALEURS_MAX["hsp"]


def test_theme_sombre_et_lien():
    clair = lancer()
    assert "color-scheme: dark" not in page_html(clair)
    sombre = lancer({"theme": "sombre"})
    assert not sombre.exception and "color-scheme: dark" in page_html(sombre)
    assert sombre.query_params["theme"] == "sombre"
    auto = lancer({"theme": "auto"})
    assert "prefers-color-scheme: dark" in page_html(auto)
    assert lancer({"theme": "rose"}).session_state["theme"] == "clair"       # valeur inconnue : ignorée


def test_explication_igh_visible_quand_la_case_est_grisee():
    app = lancer({"pc": "2022 à 2024"})
    assert any("décret n° 2026-200" in c.value for c in app.sidebar.caption)
