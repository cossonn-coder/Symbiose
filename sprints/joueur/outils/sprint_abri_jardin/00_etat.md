# Sprint ABRI DE JARDIN (D185, 1ᵉʳ des 4 sprints) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§1). Suite, dans l'ordre :
`sprints/rendu/splatting/sprint_perspective_interieurs/` → `sprints/rendu/splatting/sprint_interieur_atelier/` →
`sprints/joueur/gestes/sprint_minijeux_atelier/`. Golden `bce813af…` **intact à tous les tronçons**.
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Décisions clés
- Trois lieux : appentis = RESSOURCES (bois, osier, feuilles, billot+hache, broyeur) ; **abri = OUTILS** (neuf,
  pignon OPPOSÉ à l'appentis, présent dès le départ, pris sur l'emprise → ni ombre ni vent neufs) ; atelier =
  construire / entretenir / réparer.
- `ranger` par défaut → abri ; pierre à aiguiser dans le kit de départ, à l'abri ; affûter à l'abri = pierre requise.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_abri.md` — lieu `abri`, rangement par défaut, pierre, affûtage, pont | **FAIT** (2026-12-20, non commité) |
| ② | `02_vue_abri_jardin.md` — l'abri en splats au pignon, clic → onglet, banc | à faire |

## §① — fait (2026-12-20)
- `sim/abri_lieu.py` (neuf, 34 LDC) : `geometrie`/`poser`/`lire` (clé `abri_lieu`), pignon OPPOSÉ au `cote` de
  l'appentis, profondeur bornée à la demi-largeur de l'emprise (jamais de chevauchement, vérifié 12 seeds) ;
  `equiper(gs, player)` = pierre livrée `abri` + marqueur `posseder_pierre`. Pas d'occulteur.
- `sim/outils_usure.py` : `ABRI`, `ABRI_CLE`, `HACHE`, `PIERRE` ; `RANGES = (appentis, abri, atelier)` ;
  `abri_present`, `lieu_abri(gs, outil)` (livraison / démontage), `lieu_rangement(gs, player, outil)`,
  `refus_lieu(...)` ; `affuter` : monde à abri → lieu ∈ (abri, atelier) + pierre au même lieu, sinon
  « il te faudrait une pierre » AVANT dépense ; 1ᵉʳ affûtage à la pierre → fiche `pierre-à-aiguiser` découverte.
- `sim/outils.py` : entrée `pierre` (provenance NEUVE `depart`, `fiche`, sans geste ni pièce, `offre` False).
- `sim/outils_objets.py` : `ranger` passe par `refus_lieu` ; `LIEU_RANGEMENT` RETIRÉ (remplacé par `lieu_abri`
  dans `outils.acquerir_outil` et `catalogue._recevoir_outil`) ; `atelier_batiment.demonter` → `lieu_abri`.
- Voix : `outil_corpus` fiche 3 niveaux + `encyclopedie_types.ETABLI`.
- Pont 0.6.44 : `world.abri`, `commands` pose l'abri + `equiper` (mondes `full`/`propre`), `ranger_outil {lieu:"abri"}`.
- C# (minimal, pour ne pas casser l'existant avant ②) : `"abri"` traité comme `"appentis"` (rangé) dans
  `WorldView.Outils.cs` (grisé palette + saisie auto) et `AtelierPanel.cs` (Prendre / Affûter / libellé).
- Tests : `tests/test_abri.py` 22/22 ; adaptés : `test_ranger_lieu`, `test_appentis_lieu`, `test_atelier_batiment`,
  `test_outils_objets`, versions dans `tests/simserver/*` ; suites outils vertes, `test_sim_server` 414/414. Golden `bce813af…` INCHANGÉ ; `dotnet build` vert.

### Décisions / écarts au kickoff
- **Défaut de `ranger` dans un monde à abri = l'abri, même Atelier bâti** (conception §1 : « nouveau défaut ») ;
  l'Atelier se choisit (`lieu="atelier"`). Sans abri : règle G7 d'avant (atelier bâti sinon appentis).
- **Hache** : mécanisme = `lieu_abri`/`lieu_rangement` renvoient `appentis` pour `hache` ; `refus_lieu` refuse
  l'appentis à tout autre outil quand l'abri existe. La hache ne s'affûte pas au billot (à porter à l'abri).
- Démontage de l'Atelier : outils → `lieu_abri` (abri, hache à l'appentis) au lieu de l'appentis.
- `serialize.py` à 360 LDC (🟡, pré-existant à 359) : +1 ligne.

## REPRISE
Lancer ② (`/sprint-auto sprint_abri_jardin`). Clés de pont réelles : `world.abri` {x0_cm, y0_cm, x1_cm, y1_cm, cote,
hauteur_cm} ; `player.outils[*].lieu == "abri"` ; outil `pierre` (lieu `abri`, `gestes` [], `pieces` {}).
