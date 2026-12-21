"""
Palette et feuille de style de l'interface (maquette du 29/10/2026).

Les couleurs de base sont aussi déclarées dans .streamlit/config.toml (thème Streamlit) :
garder les deux fichiers cohérents.
"""
from html import escape

# ─── Palette ─────────────────────────────────────────────────────────────────
ASH_GREY = "#bdbea9"         # bordures, survol des étapes
MUTED_TEAL = "#8db38b"       # famille énergie
WISTERIA_BLUE = "#86a5d9"    # famille bioclimatique
GUNMETAL = "#3f4045"         # texte courant, étape ouverte, titre du menu
BRONZE_SPICE = "#c75000"     # couleur principale, famille carbone, survol des champs
BLEU_NUIT = "#1f2238"        # titre, bandeau, dégradé du menu (maquette)
JAUNE_ETE = "#ddd486"        # famille confort d'été (DH), ajoutée par la maquette
BRONZE_TEXTE = "#a84300"     # Bronze Spice foncé : texte sur le fond de page (contraste 5,2 : 1)
FOND = "#efefea"             # Ash Grey éclairci : fond de page
FOND_DETAIL = "#dcdcd5"      # carte « Détail des modulations »
BLANC = "#ffffff"
# Thème sombre (contrastes ≥ 4,5 : 1 sur chaque fond)
FOND_SOMBRE = "#14151f"      # fond de page
SURFACE_SOMBRE = "#1f2238"   # cartes, menu (bleu nuit)
SURFACE2_SOMBRE = "#2a2e4a"  # champs, détail des modulations
TEXTE_SOMBRE = "#e8e8e2"     # texte courant
TEXTE_DISCRET_SOMBRE = "#b9bacb"   # légendes
ORANGE_SOMBRE = "#ff8a3d"    # Bronze Spice éclairci : liens, icônes, formules
BORDURE_SOMBRE = "#4a4d63"
THEMES = {"clair": "Clair", "sombre": "Sombre", "auto": "Auto"}     # « auto » suit le réglage du système

# famille -> (fond clair de la carte, bande foncée et liseré, texte de la bande)
COULEURS_FAMILLE = {
    "bioclimatique": ("#b9cdf6", WISTERIA_BLUE, BLEU_NUIT),
    "energie": ("#c9eec8", MUTED_TEAL, BLEU_NUIT),
    "carbone": ("#ff9a57", BRONZE_SPICE, BLANC),
    "confort": ("#fbf39c", JAUNE_ETE, BLEU_NUIT),
}
# régime des travaux -> (fond du bandeau, texte) ; exigences de moyens en Bronze Spice (maquette)
COULEURS_REGIME = {"complete": (BLEU_NUIT, BLANC), "light": (MUTED_TEAL, BLEU_NUIT), "moyens": (BRONZE_SPICE, BLANC),
                   "rt2012": (GUNMETAL, BLANC)}
RAYON_CARTE = "20px"
OMBRE = "0 2px 14px rgba(31, 34, 56, 0.10)"
OMBRE_SURVOL = "0 8px 24px rgba(31, 34, 56, 0.22)"

# ─── Bouton du menu latéral : hors du menu, abaissé ; barre du haut masquée ──
TOP_BOUTON = "90px"        # distance depuis le haut (bouton abaissé)
GAUCHE_FERME = "8px"       # position du bouton quand le menu est replié
GAUCHE_OUVERT = "308px"    # largeur du menu (300 px) + 8 px : bouton hors du menu
LARGEUR_MOBILE = "640px"   # en dessous : le menu couvre l'écran, le bouton de fermeture passe à droite

# ─── Favicon et menu (1.0.4) : hexagone à six secteurs, un par indicateur ────
FAVICON_URL = "app/static/favicon.svg"     # servie par Streamlit (enableStaticServing)
LOGO_HUB_URL = "app/static/logo-hub.svg"   # logo du HUB (texte vectorisé), à droite du titre
# famille de chaque secteur, dans l'ordre de la favicon : Bbio, Cep,nr, Cep, Icénergie, Icconstruction, DH
SECTEURS = ["bioclimatique", "energie", "energie", "carbone", "carbone", "confort"]
# famille de chaque étape du menu, dans l'ordre d'affichage
FAMILLE_ETAPE = {"batiment": "bioclimatique", "permis": "energie", "contraintes": "confort", "carbone": "carbone",
                 "reseau": "energie"}
# trame d'hexagones très discrète sur le fond du menu
TRAME_MENU = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='56' height='97' "
              "viewBox='0 0 56 97'%3E%3Cpath d='M28 0 L56 16.2 V48.5 L28 64.7 L0 48.5 V16.2 Z M28 64.7 V97' "
              "fill='none' stroke='%23ffffff' stroke-opacity='.06' stroke-width='1.5'/%3E%3C/svg%3E\")")
# variables CSS par étape : --famille (liseré, en-tête ouvert), --clair (survol), --texte (en-tête ouvert)
CSS_ETAPES = "\n".join(
    f'section[data-testid="stSidebar"] div:nth-child({n}) > [data-testid="stExpander"] {{ '
    f'--famille: {COULEURS_FAMILLE[f][1]}; --clair: {COULEURS_FAMILLE[f][0]}; --texte: {COULEURS_FAMILLE[f][2]}; }}'
    for n, f in enumerate(FAMILLE_ETAPE.values(), start=2))     # 1er enfant du menu : son titre
CSS_REGIMES = "\n".join(f".bandeau.regime-{cle} {{ background: {fond}; color: {texte}; }}"
                         for cle, (fond, texte) in COULEURS_REGIME.items())

# Champs de saisie (listes déroulantes, nombres, texte) : survol et focus bien visibles
CHAMPS_SAISIE = ['[data-testid="stSelectbox"] div[data-rac][role="group"]', '[data-testid="stNumberInputContainer"]',
                 '[data-baseweb="select"] > div', '[data-baseweb="input"]']     # 2 derniers : anciennes versions
SURVOL_CHAMPS = ", ".join(f"{c}:hover" for c in CHAMPS_SAISIE)
FOCUS_CHAMPS = ", ".join(f"{c}:focus-within" for c in CHAMPS_SAISIE)

CSS = f"""
<style>
.block-container {{ padding-top: 2.2rem; max-width: 1400px; }}

/* ── Menu latéral : style de la favicon — bleu nuit à hexagones, étapes aux couleurs de leur famille ── */
section[data-testid="stSidebar"], section[data-testid="stSidebar"] > div {{ background: {BLEU_NUIT} {TRAME_MENU}; }}
.titre-menu {{ display: flex; align-items: center; gap: .55rem; color: {BLANC}; font-weight: 700; font-size: 1rem;
    white-space: nowrap; margin: 0 0 .7rem 0; }}
.titre-menu img {{ width: 2rem; height: 2rem; }}
.bande-six {{ display: flex; gap: 4px; margin: 0 0 1.2rem 0; }}
.bande-six span {{ flex: 1; height: 6px; border-radius: 2px; }}
{CSS_ETAPES}
section[data-testid="stSidebar"] [data-testid="stExpander"] details {{
    border: none; border-left: 7px solid var(--famille, {ASH_GREY}); border-radius: 6px; background: {BLANC};
    overflow: hidden; }}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary {{ font-weight: 600; color: {BLEU_NUIT};
    transition: background .15s; }}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary:hover {{ background: var(--clair, {ASH_GREY});
    color: {BLEU_NUIT}; }}
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary:hover {{
    background: var(--famille, {GUNMETAL}); color: var(--texte, {BLANC}); }}
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary *,
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary:hover * {{
    color: var(--texte, {BLANC}) !important; fill: var(--texte, {BLANC}); }}
section[data-testid="stSidebar"] label p {{ color: {GUNMETAL}; font-weight: 500; }}
section[data-testid="stSidebar"] .st-key-theme label p {{ color: {BLANC}; }}     /* sélecteur de thème : sur le fond du menu */
.st-key-theme {{ margin-bottom: .6rem; }}
[data-testid="stSidebarCollapseButton"] button, [data-testid="stExpandSidebarButton"] {{
    background: {ASH_GREY}; border-radius: 50%; color: {BLEU_NUIT}; }}

/* ── Barre du haut : invisible et non cliquable, mais gardée dans le DOM (le bouton du menu en dépend) ── */
[data-testid="stHeader"] {{ background: transparent !important; height: 0 !important; min-height: 0 !important;
    pointer-events: none !important; }}
[data-testid="stToolbarActions"], [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
[data-testid="stStatusWidget"], [data-testid="stDecoration"] {{ display: none !important; }}
/* Bouton d'ouverture (menu replié) : fixe, abaissé ; bouton de fermeture (menu ouvert) : à l'extérieur du menu */
[data-testid="stExpandSidebarButton"] {{ position: fixed !important; top: {TOP_BOUTON} !important;
    left: {GAUCHE_FERME} !important; pointer-events: auto !important; z-index: 1000000 !important; }}
[data-testid="stSidebarCollapseButton"] {{ position: fixed !important; top: {TOP_BOUTON} !important;
    left: {GAUCHE_OUVERT} !important; z-index: 1000000 !important; visibility: visible !important; }}
[data-testid="stSidebarCollapseButton"] button {{ visibility: visible !important; opacity: 1 !important; }}
@media (max-width: {LARGEUR_MOBILE}) {{
    [data-testid="stSidebarCollapseButton"] {{ left: auto !important; right: 8px !important; top: 8px !important; }}
    [data-testid="stExpandSidebarButton"] {{ top: 8px !important; }}
    .block-container {{ padding-top: 3.4rem; }}
    .titre-page, [data-testid="stMarkdownContainer"] h1.titre-page {{ font-size: 1.9rem !important; }}
    .logo-hub img {{ height: 2.6rem; }}
}}

/* ── Survol : champs, étapes, boutons, cartes ── */
{SURVOL_CHAMPS} {{ border-color: {BRONZE_SPICE} !important; background: {BLANC} !important; }}
{FOCUS_CHAMPS} {{ border-color: {BRONZE_SPICE} !important; background: {BLANC} !important;
    box-shadow: 0 0 0 2px {BRONZE_SPICE} !important; }}
/* Focus clavier visible partout (étapes du menu, onglets, boutons, liens) */
summary:focus-visible, button:focus-visible, a:focus-visible, [role="tab"]:focus-visible {{
    outline: 3px solid {BRONZE_SPICE} !important; outline-offset: 2px; }}
[data-testid="stExpander"] summary:hover {{ background: {ASH_GREY}; }}
.stDownloadButton button:hover, .stButton button:hover {{ background: {BRONZE_SPICE}; color: {BLANC};
    border-color: {BRONZE_SPICE}; }}
a:hover {{ color: {BLEU_NUIT} !important; }}

/* ── Cartes (conteneurs Streamlit dont la clé commence par « carte ») ── */
[class*="st-key-carte"] {{ background: {BLANC}; border-radius: {RAYON_CARTE}; padding: 1.2rem 1.4rem;
    box-shadow: {OMBRE}; }}
[class*="st-key-carte_detail"] {{ background: {FOND_DETAIL}; }}
[class*="st-key-carte_detail"] [data-testid="stExpander"] details {{ background: {BLANC}; border-radius: 14px; }}
.ico {{ font-family: 'Material Symbols Rounded'; font-weight: 400; font-style: normal; font-size: 1.25em;
    line-height: 1; vertical-align: -0.22em; margin-right: .4rem; letter-spacing: normal; display: inline-block; }}
.titre-carte .ico {{ color: {BRONZE_SPICE}; }}
.titre-carte, [data-testid="stMarkdownContainer"] h2.titre-carte {{ font-weight: 600; font-size: 1.1rem;
    line-height: 1.4; color: {BLEU_NUIT}; margin: 0 0 .4rem 0; padding: 0; letter-spacing: normal; }}
.formule {{ font-family: monospace; font-size: .85rem; color: {BLEU_NUIT}; line-height: 1.5; }}
.formule.chiffres {{ color: {BRONZE_TEXTE}; margin-bottom: .6rem; }}

/* ── Onglets ── */
[data-testid="stTabs"] button[role="tab"] p {{ font-size: 1.02rem; font-weight: 600; }}
[data-testid="stTabs"] button[role="tab"]:hover p {{ color: {BRONZE_TEXTE}; }}

/* ── En-tête ── */
.titre-page {{ font-family: 'Archivo Black', 'Work Sans', sans-serif; font-size: 2.75rem; color: {BLEU_NUIT};
    line-height: 1.05; letter-spacing: .02em; margin: 0; padding: 0; font-weight: 400; }}
[data-testid="stMarkdownContainer"] h1.titre-page {{ font-size: 2.75rem; padding: 0; }}
.titre-page img {{ height: .95em; width: .95em; margin-right: .35em; vertical-align: -0.08em; }}
.entete-titre {{ display: flex; align-items: center; gap: 1.4rem; }}
.logo-hub img {{ display: block; height: 3.6rem; width: auto; transition: transform .15s; }}
.logo-hub:hover img {{ transform: scale(1.04); }}
.version {{ display: inline-block; background: {BLANC}; border: 1px solid {ASH_GREY}; border-radius: 999px;
    padding: .4rem 1rem; font-size: .9rem; color: {GUNMETAL}; white-space: nowrap; cursor: help; }}
.barre-recap {{ background: {BLANC}; border-radius: 28px; padding: .8rem 1.6rem; box-shadow: {OMBRE};
    color: {GUNMETAL}; margin: .8rem 0 1.3rem 0; font-size: 1.05rem; }}
.barre-recap .details-saisies {{ font-size: .8rem; opacity: .8; margin-top: .3rem; line-height: 1.45; }}
.bandeau {{ background: {BLEU_NUIT}; color: {BLANC}; border-radius: {RAYON_CARTE}; padding: 1.2rem 1.6rem;
    margin-bottom: 1rem; font-size: 1.15rem; }}
.bandeau .sous-bandeau {{ font-size: .9rem; opacity: .85; margin-top: .3rem; }}

/* ── Onglet Extension et surélévation (maquette du 30/10/2026) ── */
[class*="st-key-carte_extension"] .titre-carte {{ margin-bottom: 1rem; }}
.titre-complement {{ font-weight: 400; font-size: 1rem; color: {GUNMETAL}; margin-left: 1.2rem; }}
.st-key-typologie [data-testid="stWidgetLabel"], .st-key-typologie [role="radiogroup"] {{
    justify-content: center; }}
.st-key-typologie [data-testid="stWidgetLabel"] p {{ font-size: 1.15rem; }}
.st-key-typologie [role="radiogroup"] p {{ font-size: 1.2rem; }}
.st-key-typologie [role="radiogroup"] {{ gap: 1.5rem; }}
[class*="st-key-encadre"] {{ border: 2.5px solid {BLEU_NUIT}; border-radius: 16px; padding: .8rem 1rem 1rem 1rem;
    min-height: 7.2rem; justify-content: center; overflow: visible; }}
[class*="st-key-encadre_existant"] [data-testid="stWidgetLabel"] {{ justify-content: center; }}
/* même taille de libellé que « Surface des travaux » ; champ sur le fond des champs du menu (à remplir) */
[class*="st-key-encadre_existant"] [data-testid="stWidgetLabel"] p {{ font-size: 1.05rem; color: {GUNMETAL};
    text-wrap: balance; text-align: center; }}
[class*="st-key-encadre_existant"] [data-testid="stNumberInputContainer"],
[class*="st-key-encadre_existant"] [data-testid="stNumberInputContainer"] input,
[class*="st-key-encadre_existant"] [data-testid="stNumberInputContainer"] button {{ background: {FOND}; }}
.rappel-travaux {{ text-align: center; color: {GUNMETAL}; font-size: 1.05rem; line-height: 1.6; }}
.valeur-travaux {{ display: inline-block; background: {FOND}; border-radius: 10px; padding: .1rem .9rem;
    font-weight: 700; font-size: 1.15rem; color: {BLEU_NUIT}; margin-top: .2rem; }}
.part-existant {{ font-size: .9rem; opacity: .85; margin-top: .4rem; }}
.bandeau-regime {{ position: relative; }}
.bandeau-regime::before {{ content: ""; position: absolute; left: -4.2rem; top: 50%; transform: translateY(-50%);
    border-style: solid; border-width: 1.6rem 0 1.6rem 2.4rem;
    border-color: transparent transparent transparent {BLEU_NUIT}; }}
@media (max-width: 1100px) {{ .bandeau-regime::before {{ display: none; }} }}
{CSS_REGIMES}

/* ── Menu : lien vers la carte des zones, sur une ligne ── */
.lien-zones {{ font-size: .82rem; white-space: nowrap; margin: -.4rem 0 .6rem 0; }}
.lien-zones .ico {{ color: {BRONZE_SPICE}; margin-right: .3rem; }}

/* ── Menu : renvoi vers l'onglet Extension et surélévation, sous la Sref ── */
.renvoi-onglet {{ font-weight: 600; font-size: .9rem; color: {BLEU_NUIT}; line-height: 1.35; margin: -.3rem 0 .9rem 0; }}
.renvoi-onglet .ico {{ color: {BRONZE_SPICE}; }}

/* ── Cartes de seuils : fond clair, liseré et bande d'évolution foncés ── */
.carte-seuil {{ background: var(--clair); border-radius: {RAYON_CARTE}; border-top: 7px solid var(--fonce);
    box-shadow: {OMBRE}; margin-bottom: 1rem; overflow: hidden; transition: transform .15s; }}
.carte-seuil:hover {{ transform: translateY(-3px); box-shadow: {OMBRE_SURVOL}; }}
@media (prefers-reduced-motion: reduce) {{
    .carte-seuil, .logo-hub img, summary {{ transition: none !important; }}
    .carte-seuil:hover, .logo-hub:hover img {{ transform: none; }}
}}
.carte-seuil .haut {{ padding: 1rem 1.3rem .7rem 1.3rem; }}
.carte-seuil .nom {{ font-weight: 600; font-size: .95rem; color: {BLEU_NUIT}; display: flex; align-items: baseline;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.carte-seuil .valeur {{ font-variant-numeric: tabular-nums; font-family: 'Archivo Black', 'Work Sans', sans-serif; font-size: 2.2rem; color: {BLEU_NUIT};
    margin-top: .25rem; }}
.carte-seuil .unite {{ font-size: .82rem; color: {BLEU_NUIT}; opacity: .8; }}
.carte-seuil .evol {{ background: var(--fonce); color: var(--texte-bande); font-size: .78rem; font-weight: 500;
    padding: .55rem 1.3rem; min-height: 2.2rem; }}
[data-testid="stTable"] td {{ font-variant-numeric: tabular-nums; }}
.sr-only {{ position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden;
    clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }}
.pastille {{ display: inline-block; width: .7rem; height: .7rem; border-radius: 50%; background: var(--fonce);
    margin-right: .45rem; flex-shrink: 0; }}
</style>
"""

# ─── Thème sombre : surcharges, injectées seulement si le thème est « sombre » (ou « auto » + système sombre) ──
# Les éléments natifs de Streamlit (champs, onglets, tableaux…) n'ont pas de variables CSS : ils sont repris ici.
CSS_SOMBRE = f"""
:root {{ color-scheme: dark; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{ background: {FOND_SOMBRE}; color: {TEXTE_SOMBRE}; }}
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] {{ color: {TEXTE_SOMBRE}; }}
[data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stMain"] [data-testid="stCaptionContainer"] p {{
    color: {TEXTE_DISCRET_SOMBRE}; }}
[data-testid="stMain"] a, [data-testid="stMain"] a * {{ color: {ORANGE_SOMBRE}; }}
a:hover {{ color: {BLANC} !important; }}
/* menu */
section[data-testid="stSidebar"] [data-testid="stExpander"] details {{ background: {SURFACE_SOMBRE};
    border-top: 1px solid {BORDURE_SOMBRE}; border-right: 1px solid {BORDURE_SOMBRE};
    border-bottom: 1px solid {BORDURE_SOMBRE}; }}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary, section[data-testid="stSidebar"] label p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p, .renvoi-onglet {{ color: {TEXTE_SOMBRE}; }}
section[data-testid="stSidebar"] [data-testid="stExpander"] details:not([open]) > summary:hover,
section[data-testid="stSidebar"] [data-testid="stExpander"] details:not([open]) > summary:hover * {{
    color: {BLEU_NUIT} !important; }}
section[data-testid="stSidebar"] a, .lien-zones a {{ color: {ORANGE_SOMBRE}; }}
.lien-zones .ico, .renvoi-onglet .ico, .titre-carte .ico {{ color: {ORANGE_SOMBRE}; }}
/* champs */
[data-testid="stSelectbox"] div[data-rac][role="group"], [data-testid="stNumberInputContainer"],
[data-testid="stNumberInputContainer"] input, [data-testid="stNumberInputContainer"] button,
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="input"] input {{
    background: {SURFACE2_SOMBRE}; color: {TEXTE_SOMBRE}; border-color: {BORDURE_SOMBRE}; }}
[data-baseweb="select"] svg, [data-testid="stNumberInputContainer"] svg {{ fill: {TEXTE_SOMBRE}; }}
[data-testid="stSelectbox"] *, [data-baseweb="select"] * {{ color: {TEXTE_SOMBRE}; }}
[data-testid="stTextInputRootElement"], [data-testid="stTextInputRootElement"] input {{
    background: {SURFACE2_SOMBRE} !important; color: {TEXTE_SOMBRE}; }}
[data-testid="stTextInputRootElement"]:not(:focus-within) {{ border-color: {BORDURE_SOMBRE}; }}
[data-testid="stTextInput"] input::placeholder {{ color: {TEXTE_DISCRET_SOMBRE}; }}
[data-testid="stSelectbox"] input:disabled {{ color: {TEXTE_DISCRET_SOMBRE}; -webkit-text-fill-color: {TEXTE_DISCRET_SOMBRE}; }}
.logo-hub img {{ background: {FOND}; border-radius: 8px; padding: 4px; box-sizing: content-box; }}
[data-baseweb="popover"] > div, [data-baseweb="menu"], ul[role="listbox"], ul[role="listbox"] li {{
    background: {SURFACE2_SOMBRE}; color: {TEXTE_SOMBRE}; }}
ul[role="listbox"] li:hover, ul[role="listbox"] li[aria-selected="true"] {{ background: {SURFACE_SOMBRE}; }}
[data-testid="stSelectbox"] div[data-rac][role="group"]:hover, [data-testid="stNumberInputContainer"]:hover,
[data-baseweb="select"] > div:hover, [data-baseweb="input"]:hover {{ background: {SURFACE2_SOMBRE} !important; }}
[data-testid="stSelectbox"] div[data-rac][role="group"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within,
[data-baseweb="select"] > div:focus-within, [data-baseweb="input"]:focus-within {{
    background: {SURFACE2_SOMBRE} !important; box-shadow: 0 0 0 2px {ORANGE_SOMBRE} !important; }}
[data-testid="stCheckbox"] label span, [data-testid="stRadio"] label span {{ color: {TEXTE_SOMBRE}; }}
/* onglets, cartes, bandeaux */
[data-testid="stTabs"] button[role="tab"] p {{ color: {TEXTE_SOMBRE}; }}
[data-testid="stTabs"] button[role="tab"]:hover p {{ color: {ORANGE_SOMBRE}; }}
[class*="st-key-carte"], .barre-recap {{ background: {SURFACE_SOMBRE}; color: {TEXTE_SOMBRE}; }}
[class*="st-key-carte_detail"] {{ background: {SURFACE2_SOMBRE}; }}
[class*="st-key-carte_detail"] [data-testid="stExpander"] details, [data-testid="stExpander"] details {{
    background: {SURFACE_SOMBRE}; border-color: {BORDURE_SOMBRE}; }}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {{ color: {TEXTE_SOMBRE}; }}
[data-testid="stExpander"] summary:hover {{ background: {SURFACE2_SOMBRE}; }}
.titre-carte, [data-testid="stMarkdownContainer"] h2.titre-carte, .titre-complement, .rappel-travaux,
.part-existant {{ color: {TEXTE_SOMBRE}; }}
.formule {{ color: {TEXTE_SOMBRE}; }}
.formule.chiffres {{ color: {ORANGE_SOMBRE}; }}
.version {{ background: {SURFACE_SOMBRE}; border-color: {BORDURE_SOMBRE}; color: {TEXTE_SOMBRE}; }}
.titre-page, [data-testid="stMarkdownContainer"] h1.titre-page {{ color: {TEXTE_SOMBRE}; }}
.valeur-travaux {{ background: {SURFACE2_SOMBRE}; color: {TEXTE_SOMBRE}; }}
[class*="st-key-encadre"] {{ border-color: {TEXTE_DISCRET_SOMBRE}; }}
[class*="st-key-encadre_existant"] [data-testid="stWidgetLabel"] p {{ color: {TEXTE_SOMBRE}; }}
[class*="st-key-encadre_existant"] [data-testid="stNumberInputContainer"],
[class*="st-key-encadre_existant"] [data-testid="stNumberInputContainer"] input,
[class*="st-key-encadre_existant"] [data-testid="stNumberInputContainer"] button {{ background: {SURFACE2_SOMBRE}; }}
.bandeau {{ border: 1px solid {BORDURE_SOMBRE}; }}
/* tableaux, code, boutons */
[data-testid="stTable"] table, [data-testid="stTable"] th, [data-testid="stTable"] td {{
    color: {TEXTE_SOMBRE}; background: transparent; border-color: {BORDURE_SOMBRE}; }}
[data-testid="stCode"] pre, [data-testid="stCode"] code, [data-testid="stCode"] {{
    background: {SURFACE2_SOMBRE}; color: {TEXTE_SOMBRE}; }}
.stDownloadButton button, .stButton button {{ background: {SURFACE2_SOMBRE}; color: {TEXTE_SOMBRE};
    border-color: {BORDURE_SOMBRE}; }}
.stDownloadButton button:hover, .stButton button:hover {{ background: {ORANGE_SOMBRE}; color: {FOND_SOMBRE};
    border-color: {ORANGE_SOMBRE}; }}
summary:focus-visible, button:focus-visible, a:focus-visible, [role="tab"]:focus-visible {{
    outline-color: {ORANGE_SOMBRE} !important; }}
"""


def css(theme="clair"):
    """Feuille de style complète pour le thème choisi (« clair », « sombre » ou « auto » = réglage du système)."""
    if theme == "sombre":
        return CSS + f"<style>{CSS_SOMBRE}</style>"
    if theme == "auto":
        return CSS + f"<style>@media (prefers-color-scheme: dark) {{ {CSS_SOMBRE} }}</style>"
    return CSS


def carte_seuil(nom, valeur, unite, famille, evolution="", icone=None, icone_evolution=None):
    """Carte HTML d'un seuil ; le texte est échappé. Sans icône : pastille de couleur."""
    clair, fonce, texte = COULEURS_FAMILLE[famille]
    marque = (f'<span class="ico" aria-hidden="true" style="color:{BLEU_NUIT}">{escape(icone)}</span>' if icone
              else '<span class="pastille" aria-hidden="true"></span>')
    fleche = (f'<span class="ico" aria-hidden="true">{escape(icone_evolution)}</span>'
              if icone_evolution and evolution else "")
    return (f'<div class="carte-seuil" style="--clair:{clair};--fonce:{fonce};--texte-bande:{texte}">'
            f'<div class="haut"><div class="nom" title="{escape(nom)}">{marque}{escape(nom)}</div>'
            f'<div class="valeur">{escape(valeur)}</div><div class="unite">{escape(unite)}</div></div>'
            f'<div class="evol">{fleche}{escape(evolution) or "&nbsp;"}</div></div>')


def logo():
    """Favicon (hexagone à six secteurs) en image, pour le titre de la page et celui du menu."""
    return f'<img src="{FAVICON_URL}" alt="" width="32" height="32">'


def logo_hub(url, infobulle):
    """Logo du HUB, cliquable : ouvre le site du HUB dans un nouvel onglet."""
    return (f'<a class="logo-hub" href="{escape(url)}" target="_blank" rel="noopener noreferrer" '
            f'title="{escape(infobulle)}" aria-label="{escape(infobulle)} (nouvel onglet)">'
            f'<img src="{LOGO_HUB_URL}" alt="" width="44" height="58"></a>')


def bande_six():
    """Bande de six segments aux couleurs des secteurs de la favicon (sous le titre du menu)."""
    segments = "".join(f'<span style="background:{COULEURS_FAMILLE[f][1]}"></span>' for f in SECTEURS)
    return f'<div class="bande-six">{segments}</div>'
