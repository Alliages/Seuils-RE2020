"""
Adresse du projet -> département et altitude, avec les services publics de la Géoplateforme (IGN).

Géocodage (Base Adresse Nationale) puis altimétrie (RGE ALTI), sans clé d'accès. L'adresse saisie est
envoyée à ces deux services et à eux seuls ; elle n'entre ni dans le lien de sauvegarde, ni dans l'export.
"""
import json
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from interface.parametres import ADRESSE_HORS_METROPOLE, ADRESSE_INDISPONIBLE, ADRESSE_INTROUVABLE
from seuils_re2020 import donnees
from seuils_re2020.variables import ALTITUDES

# ─── Paramètres ──────────────────────────────────────────────────────────────
URL_GEOCODAGE = "https://data.geopf.fr/geocodage/search"
URL_ALTIMETRIE = "https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json"
RESSOURCE_ALTI = "ign_rge_alti_wld"
DELAI_S = 5
ALTITUDE_ABSENTE = -99999           # valeur renvoyée par l'IGN hors de sa couverture
LONGUEUR_MAX = 200                  # limite du service de géocodage


class AdresseErreur(Exception):
    """Recherche sans résultat utilisable ; le message est affiché tel quel."""


def _json(url, **params):
    with urlopen(f"{url}?{urlencode(params)}", timeout=DELAI_S) as reponse:
        return json.load(reponse)


def classe_altitude(metres):
    """Altitude en mètres -> choix du menu ; 400 et 800 m pile sont dans la classe « 400 à 800 m »."""
    basse, moyenne, haute = ALTITUDES
    return basse if metres < 400 else moyenne if metres <= 800 else haute


def chercher(texte):
    """Adresse -> {'libelle', 'metres', 'departement', 'altitude'} ; AdresseErreur sinon."""
    try:
        lieux = _json(URL_GEOCODAGE, q=texte, limit=1)["features"]
        if not lieux:
            raise AdresseErreur(ADRESSE_INTROUVABLE)
        lieu = lieux[0]
        # « 2A, Corse-du-Sud, Corse » : depcode ne convient pas, il vaut « 97 » pour tout l'outre-mer
        numero = lieu["properties"]["context"].split(",")[0]
        departement = next((nom for nom, (n, _zone) in donnees.departements().items() if n == numero), None)
        if departement is None:
            raise AdresseErreur(ADRESSE_HORS_METROPOLE)
        lon, lat = lieu["geometry"]["coordinates"]
        metres = _json(URL_ALTIMETRIE, lon=lon, lat=lat, resource=RESSOURCE_ALTI)["elevations"][0]["z"]
        if metres <= ALTITUDE_ABSENTE:
            raise AdresseErreur(ADRESSE_INDISPONIBLE)
        return {"libelle": lieu["properties"]["label"], "metres": metres, "departement": departement,
                "altitude": classe_altitude(metres)}
    except HTTPError as erreur:                       # 400 : texte trop court ou refusé par le géocodage
        raise AdresseErreur(ADRESSE_INTROUVABLE if erreur.code == 400 else ADRESSE_INDISPONIBLE) from erreur
    except (OSError, HTTPException, ValueError, KeyError, IndexError, TypeError) as erreur:
        raise AdresseErreur(ADRESSE_INDISPONIBLE) from erreur
