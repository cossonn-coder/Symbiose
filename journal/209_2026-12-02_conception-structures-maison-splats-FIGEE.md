## 2026-12-02 — Conception STRUCTURES + MAISON en splats (famille (d)) FIGÉE

`/conception` avec Nico. Doc : `docs/rendu/splatting/conception_structures_maison_splats.md` ; sprint :
`sprints/rendu/splatting/sprint_structures_maison_splats/` (6 tronçons, golden `bce813af…` intact partout).

**Décisions de Nico (lot 1)** :
- **S1** `CoverLayer` (voile/cloche/ombrière) entre dans (d) — il n'était couvert ni par (d) ni par (e) ;
- **S2** maison **modulaire** : matériaux de mur et de toit pavés (moellons, chaînages, essentage, ardoise) + pièces
  (fenêtres, porte, lucarne, cheminée), en palette indexée → elle suit enfin le soleil réel (≈ 10 000 px à ×32 :
  une maison cuite d'un bloc ne tient pas dans un atlas, et ses dimensions viennent du moteur) ;
- **S3** ruche : **1 → 3 hausses selon le miel** au lieu du miel vu à travers les parois (indice réel d'apiculteur).

**Décisions de Claude (validées avec la conception)** : habitat = bûche percée + osmie de (c) ; bois d'œuvre = ruban
de S2 + matériau « bois scié » ; remplissages = matériaux de (e) ; voile fongique = hyphes de `mycelium.js` +
bouton de (c) ; pot intérieur sur la fenêtre de la maison ; Maj+F11 conservé ; paliers ×0,5→×32.

Coût estimé [non mesuré] : 2-4 h de cuisson, +15 à 30 Mo git ; ① et ③ sont des portes de décision.
