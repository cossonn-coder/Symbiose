# Sprint FINITIONS INVENTAIRE — état partagé (D163 + D167)

Correctif inséré dans la série ATELIER & EAU entre ② `sprint_appentis_visible` et ③
`sprint_atelier_batiment`. Conception FIGÉE le 2026-12-17 :
`docs/joueur/outils/conception_finitions_inventaire.md`. Golden **intact** attendu (`bce813af…`).
Pas de DeepSeek. Petit sprint (vue + une option d'init de test).

## Décisions (Nico, 2026-12-17)
- D1 outils rangés = les vrais outils (pièces cuites + usure) couchés sous l'abri, plus d'icônes.
- D2 curseur = icône de l'OUTIL armé, avec son usure. D3 un seul surlignage, cases d'inventaire
  distinctes des gestes. D4 clic droit jardin = désarmer. D5 prendre à l'onglet / à l'appentis =
  en main + geste armé. D6 un outil posé ne se reprend que cliqué dessus.
- D7 option « Panier offert (test) ». D8 pignon rétabli. D9 gestes de l'automate à ×2 écran.
- D10 manche : Gaston conseille (lettre du ③). D11 icônes des onglets → règle générale D169.
- Hors sprint (dettes neuves) : D168 inventaire = palette, D169 icônes dans les onglets, D170 automate
  complet, D171 graines au magazine ; D164 enrichie (contenants ↔ Vigueur).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_inventaire.md` — bug ramassage, curseur outil, surlignage, clic droit, prendre, panier test (pont 0.6.38) | **fait côté code** 2026-12-17 (golden `bce813af…` intact, build vert 0 avert., test_sim_server 380/380, outils_objets/appentis/appentis_lieu verts) — F5 attendu |
| ② | `02_appentis_automate.md` — vrais outils sous l'abri, pignon, gestes automate ×2, banc, §F5 | à faire |

## Verdict ① (2026-12-17)
- D6 : `ClicSurOutil` cède la main si un geste est armé et qu'une plante/pot est sous le curseur ;
  rayon 35 → 15 cm, centré sur la silhouette (`OutilNode.CentreClic`, milieu de hauteur des outils
  debout). Banc : sécateur posé à 20 cm d'une tomate, `tailler` armé, vrai clic → outil resté au sol.
  `ramasser_pour` n'est appelé que par `tools/jardinier_auto` : hors cause automate débranché.
- D2 : curseur = `IconeOutil` de l'outil porté du geste, point chaud PAR OUTIL (`IconeOutil.PointChaud`,
  aligné sur celui du geste dessiné) ; clé verbe+outil+état. Le sprite « outil à côté du curseur » ne
  sert plus qu'au glisser/poser (un seul signe) → `OutilArme`/`OutilEnMain` retirés (orphelins).
- D3 : case = poche de cuir arrondie + couture pointillée, plus de surlignage (`Poser(outil, etat)`).
- D4 : `DesarmerGeste()` (Actions.cs) au clic droit jardin, après pose/objet en main.
- D5 : bouton « Prendre le … » (rangé ou porté) → `SurPris` → `ArmerOutilPris` : 1ᵉʳ geste de l'outil
  présent ET **débloqué** (écart : `EstDebloque` ajouté), puis fermeture de la consultation.
- D7 : `panier_offert` (init, full/propre) + CheckButton ; pont **0.6.38** ; `tests/simserver/panier.py`.
- Banc : `world/WorldView.BancFinitions.cs` (finitions_*.png), joué en fin de `BancInventaire`.
- Taille : `SimBridge.cs` 359 LDC et `WorldView.cs` 322 (🟡 préexistants, +1 ligne chacun).

## §F5 ① (Nico)
1. Tenir le sécateur : le curseur EST le sécateur ; émoussé, le curseur le montre.
2. Une seule surbrillance (le geste) ; les cases d'inventaire ne ressemblent plus aux gestes.
3. Clic droit sur le jardin : retour à la main gantée, l'outil reste dans sa case.
4. Poser l'outil près d'une plante puis tailler la plante : l'outil reste au sol.
5. Onglet Atelier → « Prendre » un outil rangé : il arrive en main, son geste est armé.
6. Paramètres → « Panier offert (test) » → nouveau jardin : 3 cases.

## §REPRISE
`/sprint-auto sprint_finitions_inventaire` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff
« à faire » (① fait côté code → **②** `02_appentis_automate.md`). Ensuite : F5 de Nico (§F5 des deux kickoffs), archiver aussi `sprint_appentis_visible`,
puis `/sprint-auto sprint_atelier_batiment`.
