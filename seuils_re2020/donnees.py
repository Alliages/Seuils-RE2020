"""
Lecture des tables de donnees/ (une seule fois, puis gardées en mémoire).
"""
import csv
from functools import lru_cache

from .variables import DOSSIER_DONNEES, SEPARATEUR_CSV


def _ids(texte):
    """Colonne « usages » : '*' -> None (tous les usages), '1,2' -> {1, 2}."""
    return None if texte == "*" else {int(x) for x in texte.split(",")}


def _nombre(texte):
    """'0.15' -> 0.15 ; 'NA' -> None (valeur absente dans le texte réglementaire)."""
    if texte in ("NA", "", None):
        return None
    return float(texte)


@lru_cache(maxsize=None)
def table(nom):
    """Liste de dictionnaires lus depuis donnees/<nom>.csv."""
    with open(DOSSIER_DONNEES / f"{nom}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=SEPARATEUR_CSV))


@lru_cache(maxsize=None)
def usages():
    """{id: {'principal': …, 'detaille': …, 'categorie3_possible': bool}}"""
    return {int(l["id"]): {"principal": l["usage_principal"], "detaille": l["usage_detaille"],
                           "categorie3_possible": l["categorie3_possible"] == "1"}
            for l in table("usages")}


@lru_cache(maxsize=None)
def zones_par_departement():
    return {l["departement"]: l["zone"] for l in table("zones_departements")}


def _ordre_numero(numero):
    """'01' … '19', '2A', '2B', '21' … : la Corse se range entre 19 et 21."""
    return float(numero.replace("2A", "20.1").replace("2B", "20.2"))


@lru_cache(maxsize=None)
def departements():
    """{nom: (numéro, zone)}, dans l'ordre des numéros."""
    lignes = sorted(table("zones_departements"), key=lambda l: _ordre_numero(l["numero"]))
    return {l["departement"]: (l["numero"], l["zone"]) for l in lignes}


@lru_cache(maxsize=None)
def index(nom, *cles):
    """Index d'une table de valeurs : (clés…) -> valeur numérique ou None."""
    return {tuple(l[c].lower() for c in cles): _nombre(l["valeur"]) for l in table(nom)}


@lru_cache(maxsize=None)
def moyennes():
    """{id: {'bbio': …, 'cepnr': …, 'cep': …}} : valeurs moyennes qui ne dépendent que de l'usage."""
    tables = {cle: index(f"moyen_{cle}", "usage_id") for cle in ("bbio", "cepnr", "cep")}
    return {i: {cle: t[(str(i),)] for cle, t in tables.items()} for i in usages()}


@lru_cache(maxsize=None)
def seuils_lots():
    """{id: (seuil du lot 2 pour Miinfra, seuil du lot 1 pour Mivrd)}"""
    return {int(l["usage_id"]): (float(l["seuil_infra"]), float(l["seuil_vrd"])) for l in table("miinfra_mivrd")}


@lru_cache(maxsize=None)
def regles(coefficient):
    """Règles d'un coefficient, dans l'ordre du classeur (la première vraie l'emporte)."""
    return [(_ids(l["usages"]), l["condition"], l["formule"], l["source"])
            for l in table("regles") if l["coefficient"] == coefficient]


@lru_cache(maxsize=None)
def aides():
    """Infobulles par champ : colonne I de l'Excel, complétée par donnees/aides_complements.csv."""
    sortie = {l["champ"]: l["texte"] for l in table("aides_complements")}
    sortie.update({l["champ"]: l["texte"] for l in table("aides")})   # l'Excel l'emporte
    return sortie


@lru_cache(maxsize=None)
def surfaces_minimales():
    """[(usages ou None pour tous, Sref limite exclue, message)] : petites constructions hors RE2020 complète."""
    return [(_ids(l["usages"]), float(l["sref_limite"]), l["texte"]) for l in table("surfaces_minimales")]


# ─── Extensions et surélévations ─────────────────────────────────────────────
@lru_cache(maxsize=None)
def travaux_cas():
    """[(ordre, condition, régime, cas, source)] dans l'ordre du fichier."""
    return [(int(l["ordre"]), l["condition"], l["regime"], l["cas"], l["source"]) for l in table("travaux_cas")]


@lru_cache(maxsize=None)
def travaux_regimes():
    """{régime: {libelle, indicateurs, texte, source}}"""
    return {l["regime"]: {"libelle": l["libelle"], "texte": l["texte"], "source": l["source"],
                          "indicateurs": [i for i in l["indicateurs"].split(",") if i]}
            for l in table("travaux_regimes")}
