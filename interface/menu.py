"""
Menu latéral : saisie du projet en cinq étapes repliables.
Les valeurs saisies restent dans st.session_state, sous le nom du champ (voir lien.CHAMPS).
"""
import streamlit as st

from interface import icones as I
from interface import adresse, lien, style
from interface.parametres import (AFFICHER_LIENS_OUTILS, AIDE_ICDED_AVANT_RETEX, AIDE_IGH_GRISE, AIDES_REMPLACEES, ETAPES, EXEMPLE_ADRESSE, LIBELLES,
                                  LIBELLE_THEME, LIEN_ZONES, MESSAGE_HORS_CHAMP_MENU, RENVOI_TRAVAUX, SREF_RENVOI_TRAVAUX, TEXTE_ADRESSE,
                                  TEXTE_ADRESSE_TROUVEE, TEXTE_AGREMENT, TEXTE_CARBONE, TEXTE_SMOYLGT, TITRE_MENU, URL_ZONES)
from seuils_re2020 import decret_applicable, donnees, hors_champ_saisie
from seuils_re2020.presentation import (champs_utiles, libelle_departement, libelle_usage, nombre_fr,
                                        unite_surface)
from seuils_re2020.variables import (ALTITUDES, CATEGORIES, CLASSES_INERTIE, EXPOSITIONS_BRUIT, LIBELLES_ALTITUDE,
                                     PERIODE_AVANT_RETEX, PERIODE_DECOUPEE_2026, PERIODES_PC, SEUIL_AGREMENT, USAGE_LOGEMENT_COLLECTIF,
                                     USAGE_MAISON, USAGES_EFFINERGIE, USAGES_LOGEMENT)

# ─── Paramètres ──────────────────────────────────────────────────────────────
AIDES = {**donnees.aides(), **AIDES_REMPLACEES}
DEPARTEMENTS = list(donnees.departements())          # dans l'ordre des numéros
etat = st.session_state


def borne_max(cle, entier=False):
    """Borne haute d'un champ numérique : la même que celle du lien (lien.VALEURS_MAX), sinon une valeur
    saisie au-delà serait refusée à la relecture du lien sauvegardé."""
    return int(lien.VALEURS_MAX[cle]) if entier else float(lien.VALEURS_MAX[cle])


def champ(cle, aide=None, **valeurs):
    """Arguments communs d'un champ : libellé avec icône, clé d'état, infobulle (celle du classeur par défaut)."""
    return {"label": I.ico_libelle(cle, LIBELLES[cle].format(**valeurs)), "key": cle, "help": aide or AIDES.get(cle)}


def _etape(cle, ouverte=False):
    """Étape repliable, avec son icône dans le titre (garde la flèche de Streamlit)."""
    return st.expander(f"{I.ico(I.ETAPES[cle])} {ETAPES[cle]}", expanded=ouverte)


def _changement_usage():
    """Maison : un logement par défaut (Smoylgt = Sref), comme dans le classeur."""
    if etat["usage_id"] == USAGE_MAISON:
        etat["nb_logements"] = 1


def _changement_adresse():
    """Adresse validée : remplit département et altitude. Effacée ou en échec : rend la main sur les deux champs."""
    etat["_lieu"] = etat["_erreur_adresse"] = None
    texte = etat["adresse"].strip()
    if not texte:
        return
    try:
        lieu = adresse.chercher(texte)
    except adresse.AdresseErreur as erreur:
        etat["_erreur_adresse"] = str(erreur)
        return
    etat["_lieu"] = lieu
    etat["departement"], etat["altitude"] = lieu["departement"], lieu["altitude"]


def _adresse():
    """Champ adresse et résultat de la recherche ; renvoie True si l'adresse fixe département et altitude."""
    st.text_input(placeholder=EXEMPLE_ADRESSE, max_chars=adresse.LONGUEUR_MAX, on_change=_changement_adresse,
                  **champ("adresse"))
    lieu, erreur = etat.get("_lieu"), etat.get("_erreur_adresse")
    if erreur:
        st.warning(erreur)
    elif lieu:
        st.caption(TEXTE_ADRESSE_TROUVEE.format(libelle=lieu["libelle"], metres=nombre_fr(lieu["metres"], 0)))
    else:
        st.caption(TEXTE_ADRESSE)
    return bool(lieu)


def afficher():
    with st.sidebar:
        st.markdown(f'<div class="titre-menu">{style.logo()}{TITRE_MENU}</div>{style.bande_six()}',
                    unsafe_allow_html=True)
        st.radio(LIBELLE_THEME, options=list(style.THEMES), format_func=style.THEMES.get, key="theme",
                 horizontal=True, label_visibility="collapsed")
        _batiment()
        _permis()
        _contraintes()
        _carbone()
        _reseau()


def _batiment():
    with _etape("batiment", ouverte=True):
        st.selectbox(options=list(donnees.usages()), format_func=libelle_usage, on_change=_changement_usage,
                     **champ("usage_id"))
        usage = etat["usage_id"]
        par_adresse = _adresse()
        st.selectbox(options=DEPARTEMENTS, format_func=libelle_departement, disabled=par_adresse,
                     **champ("departement"))
        if AFFICHER_LIENS_OUTILS:
            st.markdown(f'<div class="lien-zones">{I.ico_html(I.LIENS["zones"])}<a href="{URL_ZONES}" target="_blank" rel="noopener noreferrer">'
                        f'{LIEN_ZONES}<span class="sr-only"> (nouvel onglet)</span></a></div>', unsafe_allow_html=True)
        st.selectbox(options=ALTITUDES, format_func=lambda a: LIBELLES_ALTITUDE[a][len("altitude "):],
                     disabled=par_adresse, **champ("altitude"))
        st.number_input(min_value=1.0, max_value=borne_max("sref"), step=10.0, **champ("sref", unite=unite_surface(usage)))
        if etat["sref"] < SREF_RENVOI_TRAVAUX:
            st.markdown(f'<div class="renvoi-onglet">{I.ico_html(I.DIVERS["alerte"])}{RENVOI_TRAVAUX}</div>',
                        unsafe_allow_html=True)
        if usage in USAGES_LOGEMENT:
            st.number_input(min_value=1, max_value=borne_max("nb_logements", entier=True), step=1, format="%d",
                        **champ("nb_logements"))
            st.caption(TEXTE_SMOYLGT.format(smoylgt=nombre_fr(etat["sref"] / etat["nb_logements"], 1)))
        if usage == USAGE_MAISON:
            st.number_input(min_value=0.0, max_value=borne_max("scombles"), **champ("scombles"))
        if usage in USAGES_LOGEMENT:
            st.number_input(min_value=2.0, max_value=borne_max("hsp"), step=0.05, **champ("hsp"))
        if usage == USAGE_LOGEMENT_COLLECTIF:
            st.number_input(min_value=0.0, max_value=borne_max("sagrement"), **champ("sagrement"))
            st.caption(TEXTE_AGREMENT.format(taux=nombre_fr(100 * etat["sagrement"] / etat["sref"], 1),
                                             seuil=nombre_fr(100 * SEUIL_AGREMENT, 0)))
        if usage != USAGE_MAISON:
            # case IGH active seulement si le décret 2026-200 s'applique (PC déposé à partir du 1er juillet 2026)
            igh_possible = decret_applicable(etat["periode_pc"], etat["pc_apres_juillet_2026"])
            if not igh_possible:
                etat["igh"] = False
            st.checkbox(disabled=not igh_possible, **champ("igh"))
            if not igh_possible:                    # explication visible (une infobulle de case grisée est inaccessible)
                st.caption(AIDE_IGH_GRISE)


def _utiles():
    """Champs utiles pour l'usage et la date de dépôt saisis (voir presentation.champs_utiles)."""
    return champs_utiles(etat["usage_id"], etat["periode_pc"], etat["pc_apres_juillet_2026"])


def _oui_non(cle):
    st.radio(options=[True, False], format_func=lambda b: "Oui" if b else "Non", horizontal=True, **champ(cle))


def _permis():
    with _etape("permis"):
        st.selectbox(options=PERIODES_PC, **champ("periode_pc"))
        if etat["periode_pc"] == PERIODE_DECOUPEE_2026:
            _oui_non("pc_apres_juillet_2026")
        if _utiles()["pc_apres_mai_2026"]:
            _oui_non("pc_apres_mai_2026")
        # usage soumis depuis le 1er mai 2026 seulement : pas de seuil RE2020 avant (voir app.py)
        if hors_champ_saisie(etat["usage_id"], etat["periode_pc"], etat["pc_apres_juillet_2026"],
                             etat["pc_apres_mai_2026"]):
            st.error(MESSAGE_HORS_CHAMP_MENU)


def _contraintes():
    with _etape("contraintes"):
        categories = CATEGORIES if donnees.usages()[etat["usage_id"]]["categorie3_possible"] else CATEGORIES[:2]
        if etat["categorie"] not in categories:
            etat["categorie"] = categories[0]
        st.selectbox(options=categories, format_func=lambda c: f"Catégorie {c}", **champ("categorie"))
        st.selectbox(options=EXPOSITIONS_BRUIT, **champ("exposition_bruit"))
        st.checkbox(**champ("climatise"))


def _carbone():
    with _etape("carbone"):
        st.caption(TEXTE_CARBONE)
        avant_retex = etat["periode_pc"] == PERIODE_AVANT_RETEX
        for cle in ("iclot1", "iclot2", "iclot13", "icded"):
            # PC 2022-2024 : définition d'Icded de l'annexe avant le décret 2024-1258 (lot 13 compté)
            aide = AIDE_ICDED_AVANT_RETEX if cle == "icded" and avant_retex else None
            st.number_input(min_value=0.0, max_value=borne_max(cle), **champ(cle, aide=aide))
            if cle == "iclot13" and _utiles()["emprise_sup_1000"]:
                st.checkbox(**champ("emprise_sup_1000"))


def _reseau():
    with _etape("reseau"):
        st.checkbox(**champ("rcu"))
        if not etat["rcu"]:
            etat["rcu_classe"] = False
        st.checkbox(disabled=not etat["rcu"], **champ("rcu_classe"))
        if _utiles()["derogation_gaz"]:
            st.checkbox(**champ("derogation_gaz"))
        if etat["usage_id"] in USAGES_EFFINERGIE:
            st.selectbox(options=CLASSES_INERTIE, **champ("classe_inertie"))
