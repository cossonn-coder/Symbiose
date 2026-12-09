# 2026-12-09 — sprint RETOURS F5 DES SPLATS (D146 + D148) CLOS côté code

`/sprint-auto sprint_retours_f5_splats`, ①→⑦ enchaînés (interruption au ③ : limite d'usage, sous-agent repris
avec son contexte). Golden **`bce813af…` intact** à chaque tronçon ; `data/code/` et pont jamais touchés ; build
C# vert partout. D146 et D148 closes côté code, F5 attendu au nouveau PC.

- ① `602242bb` — rapport C ventilé par famille à chaque palier (+ détail plantes, mesure d'« arrivée ») ; banc
  `capture_vm.sh -y` ; `SYMBIOSE_DENSITE_MAX=8`. Diagnostic (t) : à ×16 une plante est cuite entière (95 % de
  ses pixels hors écran) [VM, n=1]. **Porte densité 8 OUVERTE** : ~4,3 h [extrapolé, n=1], ~+20 Mo,
  ~548 Mo à ×16 [extrapolé, VM] pour 600.
- ② `8a9cc5c5` — ×2 en densité 2 (net, pixel 2 px écran) ; réserve de pages rendue au changement de palier
  (remède partiel : ×16 −16 Mo au lieu de −32 [VM, n=1]) ; latence ×1 consignée (file plafonnée par image,
  voulue).
- ③ `9645b7d1` — sol nu en terre fine brun sombre, allées en gravier, ombres 0,45, liseré du vivant à
  l'affichage dès ×2 (`visuals/Lisere.cs`, Maj+O). Liseré ×8 +12 % de temps d'image [VM logiciel, n=1].
- ④ `7e7f8e8f` — fruits sous ×2 ramenés à leur taille (plancher sur le diamètre) ; pollen = pièce des butineurs ;
  cheminée après le faîtage ; porte sud existante, masquée par les godets.
- ⑤ `3d4bcd2c` — **densité 8 cuite** (1 028 PNG, +33,8 Mo, 4 h 32 murales P14 [n=1]), `DensiteMax` 4 → 8,
  ×0,5 en aplats ; toute recette ×4 l'est aussi ×8. Lisière haute non recuite (~27 h CPU [extrapolé]) : repli
  ×4 agrandi. Précuisson ×16 349 Mo [VM, n=1].
- ⑥ `b46beb7c` — **D148** : godets retirés de la façade, onglet « Semis intérieur » (repiquer, semer), encart
  météo en pixel-art, navigation entre fiches, 192 portraits recuits soleil sud. « Prêt à repiquer » = plant
  vivant (pas de signal de maturité moteur) ; déplacer un godet intérieur n'est plus possible.
- ⑦ `850b5e0b` — planche jeu ↔ maquette 7 paliers ; checklist F5 27 points ; reliquats en D146 (r t u v w) et
  D148 ; `serrage` = 1,0 des godets 2 L → D143 ; sprints stylisation/passe pixel-art rangés sous `_clos/`.

Refactor de fin de sprint : aucun fichier touché au-dessus de 400 LDC (max `cuire.js` 285) → rien à scinder.

État et checklist F5 : `sprints/rendu/splatting/sprint_retours_f5_splats/00_etat.md` §F5.
