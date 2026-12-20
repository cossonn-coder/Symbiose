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
| ① | `01_moteur_abri.md` — lieu `abri`, rangement par défaut, pierre, affûtage, pont | à faire |
| ② | `02_vue_abri_jardin.md` — l'abri en splats au pignon, clic → onglet, banc | à faire |

## REPRISE
Lancer ① (`/sprint-auto sprint_abri_jardin`).
