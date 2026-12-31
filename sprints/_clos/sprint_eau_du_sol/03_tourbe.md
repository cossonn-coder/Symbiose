# ③ Les plantes de tourbe vivent au bord de la mare (moteur)

**Lire** : `CLAUDE.md`, `00_etat.md`, conception §3 fin et §5. Dépend de ① et ②.

**Objectif** : sphaigne et rossolis du monde `full` survivent. Réglages validés ENSEMBLE ; la tolérance à la
noyade seule n'a aucun effet.

| Où | Réglage | Avant → après | Pourquoi |
|---|---|---|---|
| `plants/species/sauvages.py`, `Sphagnum` | `temp_min_growth` | 5 → −2 | une mousse travaille presque à 0 °C |
| | `t_gel_tendre` | −5 → −15 | tuée par un coup de froid à −8 °C (seed 2026) |
| | `asphyxie_tolerance_base` | 4 → 15 | pas de vraies racines à noyer |
| | goût (`genetique`, `appetence_feuille`) | absent → −1,0 | presque rien ne broute la sphaigne |
| `plants/physiologie.py`, `SURCHARGES` | `photo_max` de `Sphagnum` | 2 → 3 | réglée en plante d'ombre, elle vit au soleil |
| `sauvages.py`, `Drosera` | `t_gel_tendre` | −6 → −15 | hiverne en bourgeon |
| | `asphyxie_tolerance_base` | 3 → 10 | pieds dans la tourbe |
| | goût | absent → −0,8 | feuilles collantes |
| `sim/mare_initiale.py`, `SEMIS_MARE` | aulnes | (10,3),(10,7) → (0,3),(0,8) | leur ombre tombait sur la tourbe |
| | sphaignes | (6,4),(6,5),(8,3) → (10,4),(10,5),(9,3) | berge ensoleillée |
| | rossolis | (6,6),(8,7) → (10,6),(9,7) | idem |

Mettre à jour les commentaires de ces lignes : ils justifient l'ancien placement (« berge SUD », « hors des
angles »). Vérifier que les aulnes tiennent à leur nouvelle place.

**Golden : INTACT** (aucune sphaigne, aucun rossolis, pas de mare dans le smoke). S'il bouge, c'est un bug.

**Mesure d'effet** (obligatoire) : 100 semaines, seeds 42, 7, 2026, en parallèle : les 5 plants de tourbe et
les 2 aulnes vivants. Référence du prototype : 5/5 plants vivants à
100 semaines dans les 3 seeds. À 10 ans (conception §5), la sphaigne tient ; le rossolis non (sprint relève).
**Voix** : relire les fiches de la sphaigne et du rossolis ; corriger une phrase qui contredirait ces réglages.
