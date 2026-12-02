# sprint_structures_maison_splats — état (famille (d) du programme splats)

**Conception FIGÉE le 2026-12-02** (Nico : lot 1 arbitré, conception consolidée « ok ») →
`docs/rendu/splatting/conception_structures_maison_splats.md` (LIRE §2 décisions S1-S9, §3 modèle). Ouvert le 2026-12-02 (`/conception`).
Golden attendu : **`bce813af…` INTACT partout** (vue + outillage ; `data/code/` et pont jamais modifiés).
F5 en pause jusqu'au nouveau PC → le sprint livre une liste F5 (d), pas de F5.

## Contexte
- Famille (d) de D7 (`docs/rendu/splatting/conception_precuisson_splats.md`), backlog
  `docs/rendu/splatting/backlog_splatting.md`, patron le plus récent = (c)
  `conception_faune_champignons_splats.md` ; matériaux pavables = (e) `conception_sol_meteo_splats.md` §3.1
  (tore iso, variantes à bord commun ; `tapis_flanc.js` = précédent d'un matériau VERTICAL) ; tube de bois
  lissé + écorce cuite = S2 `conception_bois_arbres.md` ; infra pièces = `visuals/PiecesSol.cs`.

## Constat lu au code (2026-12-02)
- `visuals/CompostStructure.cs` (245 l.) : bac (caisse 34 cm, paroi 26 cm, se remplit ∝ masse), pile (rondins +
  assise d'humus), ruche (3 hausses, faces remplies de miel ∝ miel/10, abeilles au trou de vol ∝ essaim), voile
  fongique (9 brins ∝ colonisation + point « jeune carpophore »). Couleurs littérales, hors palette indexée.
- `visuals/ContainerStructure.cs` (294 l.) : pot (tronc-cône, hauteur ∝ √volume), bac N×M (cellules 44 cm, paroi
  28 cm), surface teintée par substrat (6 recettes), racines fond ouvert, racines tassées (nain), pot dans la maison
  posé sur l'appui d'une fenêtre (`interieur`).
- `visuals/SupportRenderer.cs` (140 l.) : tuteur, treillis, pergola (+ ombre), perchoir ; **hauteur variable** (moteur).
- `visuals/HabitatAuxiliaire.cs` (49 l.) : tige + 1-3 rondelles rouges pointées de noir (signe, pas un objet réel).
- `visuals/HouseNode.cs` (361 l.) : maison granite + ardoise en `_Draw` (un lot), dimensions **paramétrables**
  (moteur), 4 orientations D35, éclairage **fixe par mur** (`WallLight` : sud 1,10 … nord 0,72) → ne suit pas
  le soleil réel. Ombre portée animée = `WorldView.Maison.cs` (hors périmètre).
- **Hors liste mais même nature** : `visuals/CoverLayer.cs` (146 l.) voile/cloche (`couvert_pose`) + ombrière
  (`ombre_pose`), aplats translucides par plot ; ni (d) ni (e) ne le couvrent.
- Échelle : 0,39 px/cm à ×1 → maison 8 m ≈ 312 px à ×1, **≈ 10 000 px à ×32** (atlas GPU ≤ 2048 × 16 384).
- `assets/splats/` = 94 Mo (alerte 200).

## Décisions arrêtées
- **S1 (Nico, lot 1)** : `CoverLayer` (voile/cloche + ombrière) ENTRE dans (d). Le moteur ne distingue pas voile et
  cloche (`couvert_pose` = dose seule) → une seule image « voile », translucide, opacité ∝ dose ; ombrière = filet.
- **S2 (Nico, lot 1)** : maison **modulaire** — matériaux pavables verticaux (moellons, chaînages, essentage) +
  toit (ardoise) + pièces (fenêtres, porte, lucarne, cheminée), palette indexée (suit le soleil réel, `WallLight`
  fixe abandonné), dimensions lues au moteur comme aujourd'hui. Ombre portée (`WorldView.Maison.cs`) inchangée.
- **S3 (Nico, lot 1)** : ruche = **1 → 3 hausses selon miel** (geste apicole réel, plus de miel vu à travers les
  parois) ; essaim = abeilles de (c) au trou de vol.
- **S4 (Claude, sans objection)** : habitat d'auxiliaires = **bûche percée** sur sa tige (1-3 rondelles du moteur),
  osmie de (c) posée à un trou comme signal d'habitation ; plus de rondelle rouge symbolique.
- **S5 (Claude)** : bois d'œuvre (piquets, poteaux, planches, tige) = primitive `RubanTexture` de S2 + matériau
  « bois scié » cuit (patron écorces) → hauteurs du moteur servies sans étirer ; remplissages (compost, humus,
  substrats) = matériaux de (e) ; voile fongique = grammaire d'hyphes de `mycelium.js` (la lib, pas la scène) +
  stade `bouton` de (c) ; pot intérieur = fenêtre de la maison (S2).
- **S6 (Claude)** : interrupteur Maj+F11 / `SYMBIOSE_SPLATS=0` conservé (anciens dessins intacts) ; adaptateurs
  en partials `*.Splats.cs` ; paliers ×0,5→×32.

## Tronçons (golden `bce813af…` intact partout)
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_structures.md` — bois scié + bac à compost + tuteur 2 hauteurs, **porte de décision** | à faire |
| ② | `02_petites_structures.md` — pile, ruche, pot, bac, supports, habitat, racines, voile, filet, voile fongique | à faire |
| ③ | `03_maison.md` — matériaux de mur/toit pavés en 2D + pièces, **porte atlas ×32** | à faire |
| ④ | `04_vue_structures.md` — 5 adaptateurs `*.Splats.cs`, signaux, couvertures | à faire |
| ⑤ | `05_vue_maison.md` — `HouseNode.Splats.cs`, soleil réel, pot intérieur | à faire |
| ⑥ | `06_revue_f5.md` — revue ×0,5→×32, liste F5 (d), clôture | à faire |
Ordre : ① → (②, ③) ; ④ après ② ; ⑤ après ③ et ④ ; ⑥ en dernier.

## Comptes rendus
(aucun)

## §REPRISE
Lire `CLAUDE.md` + ce fichier + le kickoff du premier tronçon « à faire » ; exécution par `/sprint-auto
sprint_structures_maison_splats`. Chaque tronçon met à jour sa ligne et ajoute son compte rendu ici.
