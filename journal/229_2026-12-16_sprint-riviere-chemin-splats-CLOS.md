# 2026-12-16 — Sprint RIVIÈRE & CHEMIN EN SPLATS (D155) CLOS côté code (①→⑥)

Sprint : `sprints/rendu/splatting/sprint_riviere_chemin_splats/` · conception
`docs/rendu/splatting/conception_riviere_chemin_splats.md`. Exécuté par `/sprint-auto`. Golden **`bce813af…` intact**
aux 6 tronçons, build C# vert. Pont **0.6.35** (seul ① touche le moteur).

## Tronçons
- ① `ee277632` — moteur : mémoire de rupture (`ouvrage_rompu` + `annees_depuis_rupture`, effacés à 3 ans ou à la
  repose), exposée au bloc `ceinture`.
- ② `c38b56e3` + `6eec932a` — recettes splats seuil, fascine, restes, passerelle (segments 100 cm), marches ;
  rampes `gravier_riviere`, `terre_battue`, `orniere`. **Incident** : la cuisson des marches commitée en `c38b56e3`
  précédait la correction de recette (joues en ellipsoïdes = « roues ») ; la bonne cuisson (1 h 46 [VM]) a fini
  après le commit → recommitée en `6eec932a` après contrôle visuel.
- ③ `bca44b91` — eau de rivière au shader `eau_riviere.gdshader` (courant, glace de bord lue de `weather.t_air`,
  pluie, vent) + lit en matériaux de tapis ; code mare extrait sans changement (`eau_commun.gdshaderinc`,
  `tapis_tore.gdshaderinc`) ; `capture_vm.sh --tair`.
- ④ `6da7639d` — ouvrages visibles (seuil + fascines, rigole, restes, mare de lisière enfin dessinée), berges
  densifiées ; banc `ouvrages_lisiere`.
- ⑤ `7f65d5c6` — chemin en terre battue, passerelle, marches en lacets, flaques/neige ; plus de vert uni au bord du
  jardin (16 140 → 0 px [graines 42 et 7]).
- ⑥ `9567816c` — bancs `chemin_riviere` / `chemin_falaise`, planche ×0,5→×16, §F5 18 points, D155 close côté code.

## Mesures
- Perf ×4 : splats 10,0 FPS / 58 draw calls vs aplats 10,3 / 50 [VM llvmpipe, n=8 relevés] ; reconstruction du
  décor 413 vs 409 ms [VM, n=1].

## Décisions en route (agent, à juger au F5)
- Ouvrages sur un calque à part (pas de reconstruction du décor à chaque vieillissement des restes).
- Largeur d'eau uniforme de part et d'autre du seuil (aucune donnée moteur de marche d'eau).
- Endiguer/dériver sur une mare de lisière ne change que sa taille (pas de seuil ni de rigole).
- Marches en lacets (une volée trop courte pour des falaises de 1,9 à 6,5 m) ; neige du chemin = celle de la
  lisière, pas `SnowRaw` ; arbres du secteur du chemin dans la couche des berges.
- Bancs : lisent le bord du chemin au moteur plutôt que de forcer une graine (la vue envoie sa graine).

## Reste
Refactor auto-léger no-op (aucun fichier > 400 LDC ; `test_peripherie_eau_roche.py` 367 🟡). F5 : 18 points au §F5
de `00_etat.md`. Reliquats : rose des vents (D146 (x)), arbres voisins sous l'eau, marches « tour de blocs » sur
grande falaise.
