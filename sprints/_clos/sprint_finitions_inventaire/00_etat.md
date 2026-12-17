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
| ② | `02_appentis_automate.md` — vrais outils sous l'abri, pignon, gestes automate ×2, banc, §F5 | **fait côté code** 2026-12-17 (golden `bce813af…` intact, build vert 0 avert., banc `-b full -X` lu) — F5 attendu |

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

## Verdict ② (2026-12-17)
- D8 pignon — **cause établie** (calcul + banc) : HouseNode choisissait le bout de faîte de chaque coin
  « le plus proche À L'ÉCRAN ». Sur le corps rogné (650 × 800 cm, faîte gardé sur l'axe X devenu le
  plus COURT), en iso l'autre bout paraît plus proche → aucun mur reconnu pignon (`Pignon(w)` faux)
  aux 4 vues, maison entière intacte. Correctif : choix en MONDE (`HouseNode.CoteApex`, faîte
  est-ouest → apexA pour nw/sw ; nord-sud → nw/ne), passé par `Setup(…, faiteEstOuest)` ; même règle
  dans `BuildOmbresRecuesMaison`. Ombre portée et hub gardent l'emprise moteur (inchangé). Banc
  `maison_o{0..3}_x{1,2,4}.png` : triangle vertical (essentage) au-dessus du mur rogné aux 4 vues.
- D1 : `AppentisNode` pose de VRAIS `OutilNode` (pièces cuites, état) couchés sous l'abri, axe ∥ X
  monde (⊥ pignon), 2 rangs : longs (hache, pioche, bêche, grelinette) x = +15, z ∈ [−35, 125] ;
  courts x = +60, z ∈ [−5, 135] ; placement MONDE fixe aux 4 vues, rien si l'abri tourne le dos.
  Icônes pendues gardées (`DessinerOutilsPendus`, plus appelé). Clic sur un outil rangé
  (`AppentisNode.OutilSous`, dans `ClicSurAppentis`) → `saisir_outil` puis, accepté,
  `ArmerOutilPris` (hook `ApresPriseOutil` après le snapshot dans `WorldView._Process`, +1 ligne).
  Mesuré : le bardage du bout tourné vers la caméra cache le sol au fond (x < 0) dès |z| > ~40 → les
  têtes des derniers longs peuvent mordre dessus dans UNE des deux vues ouvertes (à juger au F5).
- Banc lu (`appentis_o{1,2}_*`, vues ouvertes) : outils couchés lisibles, états visibles ; le broyeur
  (debout, 80 cm) masque une partie du rang des longs en vue 2 ; en vue 1 un manche long passe
  par-dessus le tas (les outils sont dessinés après le tas). Planche-montage non faite (pas de PIL sur
  la VM) : images une à une. Les arbres/lianes ne sont pas dans `_plantNodes` → encore devant l'abri.
- D9 : `GesteMonde.Scale = 1/palier` → 16 px internes = 32 px écran à ×4, ×8, ×16 (banc `geste_auto_x*`).
- Banc `WorldView.BancAppentis.cs` : maison ×1/×2/×4, abri outils neufs puis usés (plantes masquées),
  geste d'automate à 3 paliers (vue 0). Taille : `WorldView.cs` 323 LDC (🟡 préexistant, +1).

## §F5 ① (Nico)
1. Tenir le sécateur : le curseur EST le sécateur ; émoussé, le curseur le montre.
2. Une seule surbrillance (le geste) ; les cases d'inventaire ne ressemblent plus aux gestes.
3. Clic droit sur le jardin : retour à la main gantée, l'outil reste dans sa case.
4. Poser l'outil près d'une plante puis tailler la plante : l'outil reste au sol.
5. Onglet Atelier → « Prendre » un outil rangé : il arrive en main, son geste est armé.
6. Paramètres → « Panier offert (test) » → nouveau jardin : 3 cases.

## §F5 ② (Nico)
1. Ranger un outil : il apparaît **couché sous l'abri, comme au jardin** ; émoussé/rouillé/manche cassé se voient.
2. Cliquer un outil rangé : il arrive en main, geste armé.
3. Maison raccourcie : le triangle du pignon est là, aux 4 vues.
4. Automate branché (A) : ses gestes ont la même taille à ×4, ×8, ×16 — celle du curseur.
5. (placeholders) disposition des outils sous l'abri : lisible ? un manche mord-il sur le bardage du bout ?

## Verdict F5 (Nico, 2026-12-17)
- ① validés : b (une seule surbrillance), c (clic droit désarme), e (« Prendre » arme — mais la hache
  abat toute la forêt d'un coup), f (panier offert). **Non** : a (curseur ≠ outil), d (outil posé
  encore ramassé automatiquement).
- ② validés : b, c (pignon), d (gestes automate). a : pas assez de place sous l'abri, arbres opaques →
  onglets plein écran montrant la pièce (D166). e : le broyeur est mis d'office dans le panier en osier.
- Reliquats → **D172** ; D163 et D167 fermées (`DETTE_ARCHIVE.md`). Sprint archivé ici, avec
  `sprint_appentis_visible`.

## §REPRISE
Sprint **archivé** après F5 partiel. Suite : `/conception D172` (bugs du F5), puis
`/sprint-auto sprint_atelier_batiment`.
