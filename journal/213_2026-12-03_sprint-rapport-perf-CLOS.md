# 2026-12-03 — sprint RAPPORT PERF (D147, outillage) CLOS côté code ①→③

`/sprint-auto sprint_rapport_perf` — conception : `docs/meta/outillage/conception_rapport_perf.md`.
Golden **`bce813af…` intact** aux trois tronçons. Build C# vert.

## ① Serveur (Python, pont 0.6.27) — `b7261216`
- `tools/simserver/perf_fenetre.py` : tick **contaminé** = attente > 25 % ou charge ≥ 85 % [seuils non calibrés].
- 3 pires ticks **propres** + 3 pires **contaminés** (deux classements séparés : les contaminés n'éjectent plus
  les propres) ; seuls les records propres vont sur disque. Fenêtre 52 ticks : médiane + p95 (toutes / propres).
- Espèces compressées : `dominantes` (3) + `n_especes` au lieu de `par_espece`. `worst` conservé (= `propres`),
  plus lu par la vue → retirable de `commands.py` au prochain passage.

## ② Vue (C#) — `d3184991`
- Rapport C réordonné selon la conception §3 ; contaminés sur une ligne (coupable = plus gros consommateur CPU).
- **Maj+C** copie la chronique des espèces à part (aide F1 à jour).
- Rendu **par palier visité** (relevés des 2 s suivant une bascule ignorés) : `WorldView.PerfPaliers.cs`.
- Précuisson **par famille** + contrôle « somme des familles = total » : `visuals/PrecuissonFamilles.cs`.
- Banc : `capture_vm.sh -e SEC` imprime le rapport C. Monde full sur VM : 7 paliers listés, 179 Mo.
- Écarts : seul `PiecesSol` mélange les familles (prémisse du kickoff fausse) ; pavés et bois de `StructuresSplats`
  absents de `BudgetCuisson.Courant` (consigné, pas touché) ; ×32 = 1436 Mo pour 1024 de budget [VM, n=1].

## ③ Planche ancien ↔ splats — `ec5e3715`
- `capture_vm.sh -V FAMILLE` + `WorldView.Comparaison.cs` : splats ON/OFF par palier, composés dans Godot.
- **30 PNG** (5 familles : maison et structures séparées faute de banc qui pose des objets près de la maison)
  + `sprints/meta/outillage/sprint_rapport_perf/planche/README.md`.
- Lecture agent : splats gagnants sur la maison ×1-×4 et sur les structures ; au-delà de ×8, matières de surface
  en bosses molles mouchetées ; plantes peu changées ; ancien sol sans détail aux grands paliers. Aucun ancien
  rendu cassé. Piège : la bascule du sol reconstruit le monde et efface les carpophores ajoutés → reposés.
- Sert de base de jugement à la `/conception` D145.

## Reste
F5 au retour du PC : C et Maj+C (coller les deux textes), paliers visités listés, « somme des familles = total »,
message HUD « chronique des espèces copiée ».
