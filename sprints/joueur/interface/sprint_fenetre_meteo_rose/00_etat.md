# Sprint FENÊTRE MÉTÉO & GIROUETTE — état partagé

Conception FIGÉE le 2026-12-10 : `docs/joueur/interface/conception_fenetre_meteo_rose.md`.
Sources : D146 (q)(x), D54 (a). Golden **`bce813af…` intact à tous les tronçons**. Pas de DeepSeek.

## Décisions clés (Nico, 2026-12-10 ; détail au §2 du doc)
- Encart en splats au grain ×32 (densité 8, ×4 Nearest), réductible en languette.
- Fenêtre débloquée par une lettre du **vieux Gaston**, arrivée au palier 1 `météo` (A : survol pendant puis
  après une pluie ; B : plante flétrie → pluie → redressée ; premier venu). Lien « regarder le ciel » dans la
  lettre → ouverture immédiate.
- **Girouette coq** sur la cheminée (Atelier, après la fenêtre) ; **anémomètre** devant la porte (palier 2
  `météo`, 2ᵉ lettre de Gaston). Tout ce qui est débloqué se voit dans le jardin.
- Vent : mesure d'abord, remèdes sous portes. Banc de la chaîne complète (D10).
- Outils incarnés + usure → **D149**, conception séparée.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_banc_vent.md` — banc VM sauts / plantes figées + portes | à faire |
| ② | `02_remedes_vent.md` — lissage de la force, pose pendant recuisson (sous portes) | à faire |
| ③ | `03_moteur_pont.md` — palier 1 météo, lettres Gaston à action, girouette Atelier, pont 0.6.28, banc chaîne | à faire |
| ④ | `04_cuisson_pieces.md` — splats ciel + coq (16 lacets × 4 vues) + anémomètre | à faire |
| ⑤ | `05_vue_encart.md` — encart splats, languette, masqué avant déblocage | à faire |
| ⑥ | `06_vue_instruments_cloture.md` — girouette, anémomètre, liens lettres, Atelier, banc, clôture + §F5 | à faire |

## Points de vigilance
- Palier 2 `météo` = stagnations `froid` levées : le ③ mesure s'il est atteignable ; s'il ne l'est presque
  pas, le SIGNALER à Nico, ne pas changer le critère.
- Palier 1 peut aussi venir d'une stagnation `froid` levée (auto-découverte) : accepté.

## Mesures / verdicts
(remplis par les tronçons)

## §F5
(liste exhaustive écrite au ⑥)

## REPRISE
`/sprint-auto sprint_fenetre_meteo_rose` — reprend au premier tronçon « à faire ».
