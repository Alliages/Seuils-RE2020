# Où trouver chaque valeur

Fichiers CSV, séparateur « ; », encodage UTF-8. Colonnes communes :

- `usage_id` (ou `usages`) : numéro de l'usage, de 1 à 28, voir `usages.csv` ; `*` = tous les usages ;
- `valeur` : `NA` = pas de valeur pour ce cas ;
- `source` : cellule du classeur Excel (`Calcul_bbio!E5`) ou texte officiel.

Un coefficient a son propre fichier quand il se lit dans un tableau (usage, zone, altitude…). Quand il se
calcule avec une formule et des conditions, il est dans `regles.csv` : filtrer la colonne `coefficient`.

## Valeurs moyennes : un fichier par indicateur

| Indicateur | Valeur moyenne | Fichier | Dépend de |
|---|---|---|---|
| Bbio_max | Bbio_maxmoyen | `moyen_bbio.csv` | usage |
| Cep,nr_max | Cep,nr_maxmoyen | `moyen_cepnr.csv` | usage |
| Cep_max | Cep_maxmoyen | `moyen_cep.csv` | usage |
| Icénergie_max | Icénergie_maxmoyen | `moyen_icenergie.csv` | usage, réseau de chaleur (`rcu`), période du PC |
| Icconstruction_max | Icconstruction_maxmoyen | `moyen_icconstruction.csv` | usage, période du PC |
| DH_max | aucune : le texte fixe directement DH_max | `regles.csv`, `DH_max` | usage, zone, catégorie, climatisation, surface moyenne des logements |

Deux cas particuliers :

- **Icénergie, dérogation gaz** (maisons, PC 2022-2024) : la valeur 280 est dans `regles.csv`,
  coefficient `Icenergie_maxmoyen_gaz`.
- **Icconstruction, IGH** : le coefficient 0,95 est dans le code (`COEF_IGH`, `seuils_re2020/variables.py`).
  Il s'applique à la valeur 2025-2027 pour un PC de 2028 à 2030, et à la valeur 2028-2030 pour un PC à
  partir de 2031.

## Coefficients Mb : Bbio_max

`Bbio_max = Bbio_maxmoyen × (1 + Mbgéo + Mbcombles + Mbsurf_moy + Mbsurf_tot + Mbbruit + MbHSP)`

| Coefficient | Fichier | Nom dans `regles.csv` | Dépend de |
|---|---|---|---|
| Mbgéo | `mbgeo.csv` | | usage, altitude, zone |
| Mbbruit | `mbbruit.csv` | | usage, exposition au bruit ou catégorie 3 (`CAT3`), zone |
| Mbcombles | `regles.csv` | `Mbcombles` | maisons : surface de combles, Sref |
| Mbsurf_moy | `regles.csv` | `Mbsurf_moy` | usage, surface moyenne des logements, période du PC |
| Mbsurf_tot | `regles.csv` | `Mbsurf_tot` | usage, Sref, période du PC |
| MbHSP | `regles.csv` | `MbHSP` | usage, hauteur sous plafond, Sref |

## Coefficients Mc : Cep,nr_max, Cep_max et Icénergie_max

`Seuil = valeur moyenne × (1 + Mcgéo + Mccombles + Mcsurf_moy + Mcsurf_tot + Mccat + McHSP)`

Les mêmes coefficients servent aux trois indicateurs ; seule la valeur moyenne change.

| Coefficient | Fichier | Nom dans `regles.csv` | Dépend de |
|---|---|---|---|
| Mcgéo | `mcgeo.csv` | | usage, altitude, zone |
| Mcgéo, exception | `mcgeo_exception.csv` | `Mcgeo_exception_MI` (condition) | maisons, moins de 400 m, zones H2d et H3, PC 2022-2024 |
| Mccat | `mccat.csv` | | usage, catégorie, zone |
| Mccombles | `regles.csv` | `Mccombles` | maisons : surface de combles, Sref |
| Mcsurf_moy | `regles.csv` | `Mcsurf_moy` | usage, surface moyenne des logements |
| Mcsurf_tot | `regles.csv` | `Mcsurf_tot` | usage, Sref, année du PC, réseau de chaleur |
| McHSP | `regles.csv` | `McHSP` | usage, hauteur sous plafond, Sref |

## Coefficients Mi : Icconstruction_max

`Icconstruction_max = Icconstruction_maxmoyen × (1 + Micombles + Misurf_moy + Misurf_tot)`
`+ Migéo + Miinfra + Mivrd + Mipv + Mided + Miagrément_ext + MiHSP + Miclim_RCU`

| Coefficient | Fichier | Nom dans `regles.csv` | Dépend de |
|---|---|---|---|
| Micombles | `regles.csv` | `Micombles` | maisons : surface de combles, Sref |
| Misurf_moy | `regles.csv` | `Misurf_moy` | usage, surface moyenne des logements, période du PC |
| Misurf_tot | `regles.csv` | `Misurf_tot` | usage, Sref, période du PC, IGH |
| Migéo | `migeo.csv` | | usage, altitude, zone |
| Miinfra | `miinfra_mivrd.csv`, colonne `seuil_infra` | | usage, lot 2 : part au-delà du seuil |
| Mivrd | `miinfra_mivrd.csv`, colonne `seuil_vrd` | | usage, lot 1 : part au-delà du seuil |
| Mipv | `regles.csv` | `Mipv` | usage, lot 13, période du PC, emprise au sol (bureaux) |
| Mided | `regles.csv` | `Mided` | usage, Icded, période du PC |
| Miagrément_ext | `regles.csv` | `Miagrement_ext` | logement collectif : surface d'agrément extérieur, Sref |
| MiHSP | `regles.csv` | `MiHSP` | usage, hauteur sous plafond |
| Miclim_RCU | `regles.csv` | `Miclim_RCU` | réseau de chaleur classé, climatisation, date du PC |

Pour un PC 2022-2024, l'outil affiche un seul coefficient Misurf : la somme de `Misurf_moy` et `Misurf_tot`.
MbHSP, McHSP, MiHSP, Miagrément_ext et Miclim_RCU n'existent que pour un PC déposé à partir du
1er juillet 2026 (décret n° 2026-200) : le code les retire avant cette date.

## Lire `regles.csv`

Pour un coefficient et un usage, les lignes sont lues **dans l'ordre** et la première condition vraie
l'emporte : ne pas trier le fichier. `defaut` s'applique si aucune autre ligne ne convient.

Exemple : `Misurf_moy;1;smoylgt > 120;-0.072` se lit « pour une maison (usage 1) dont la surface moyenne
des logements dépasse 120 m², Misurf_moy vaut -0,072 ».

| Nom dans les formules | Signification |
|---|---|
| `sref`, `smoylgt`, `scombles`, `sagrement` | Sref, surface moyenne des logements, combles, agrément extérieur (m²) |
| `hspmoy` | hauteur sous plafond (m) |
| `depotpc`, `depotpc_annee` | période de dépôt du PC, année représentative de cette période |
| `decret2026` | vrai si le décret n° 2026-200 s'applique |
| `zoneclim`, `elevation`, `expobruit`, `categorie` | zone climatique, altitude, exposition au bruit, catégorie |
| `climatise`, `rcu`, `rcu_classe`, `est_igh` | `'oui'` ou `'non'` |
| `emprise_1000`, `derogation_gaz` | `'oui'` ou `'non'` : emprise au sol de plus de 1 000 m², dérogation gaz |
| `iclot13`, `icded` | lot 13, données par défaut et forfaits (kg éq. CO₂/m²) |
| `bbiomaxmoyen`, `cepnrmaxmoyen`, `icconstructionmaxmoyen` | valeur moyenne de l'indicateur calculé |

Label Effinergie (hors réglementation) : `DH_effinergie`. `DH_effinergie_Q8` est une étape de calcul du
classeur, que le moteur n'utilise pas.

## Autres fichiers

| Fichier | Contenu |
|---|---|
| `usages.csv` | les 28 usages et leur numéro ; catégorie 3 possible ou non |
| `zones_departements.csv` | zone climatique de chaque département |
| `surfaces_minimales.csv` | messages pour les constructions de moins de 50 m² |
| `travaux_cas.csv` | extensions et surélévations : cas testés dans l'ordre et régime applicable |
| `travaux_regimes.csv` | indicateurs exigés par chaque régime |
| `travaux_dh.csv` | majoration de DH_max pour certaines surélévations |
| `aides.csv` | infobulles reprises du classeur |
| `aides_complements.csv` | infobulles des autres champs, d'après l'annexe |
