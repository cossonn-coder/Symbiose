# sprint_rapport_perf — D147 outillage du rapport perf F5

**État** : conception FIGÉE le 2026-12-03 (`/conception D147`, accord Nico) — prêt pour `/sprint-auto`.
Conception : `docs/meta/outillage/conception_rapport_perf.md` (décisions R1-R9, forme cible du rapport §3).
Golden attendu : **`bce813af…` INTACT partout** (rien dans le tick moteur ; pont touché au ① seulement).

## Décisions clés (détail : conception §2)
- **Contaminé** = attente (mur − CPU) > 25 % OU charge ≥ 85 % [seuils non calibrés]. 3 pires PROPRES
  détaillés + 3 pires contaminés en une ligne (le top-5 par durée seule laissait les contaminés éjecter les
  propres) ; médiane + p95 sur 52 semaines.
- Espèces : total par tuile + 3 dominantes. **Chronique sur Maj+C**, sortie du rapport C.
- Rendu par palier visité (on ignore ~2 s après un changement de palier) + précuisson par famille.
- Planche ancien ↔ splats sur la VM : ×1→×32, plantes / maison-structures / sol / faune-champignons,
  icônes exclues ; ancien cassé = noté, pas réparé.

## Tronçons
| # | Kickoff | Contenu | État |
|---|---|---|---|
| ① | `01_serveur_ticks.md` | Python : classification, 2 classements, fenêtre, espèces compressées, pont +1 | à faire |
| ② | `02_vue_rapport.md` | C# : rapport C recentré, Maj+C, rendu par palier, précuisson par famille | à faire |
| ③ | `03_planche_comparaison.md` | banc capture VM, 24 PNG composés dans Godot + constats ; clôture | à faire |

## Notes d'exécution
(à remplir par chaque tronçon : clés du pont réellement livrées, écarts, mesures)

## §REPRISE
Lire `CLAUDE.md` + ce fichier + le kickoff du premier tronçon « à faire ». Lancer : `/sprint-auto sprint_rapport_perf`.
