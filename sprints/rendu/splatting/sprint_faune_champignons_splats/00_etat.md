# sprint_faune_champignons_splats — état (famille (c) du programme splats)

**Conception FIGÉE le 2026-12-02** (`/conception`, Nico : lot 1 arbitré, découpage « ok ») →
`docs/rendu/splatting/conception_faune_champignons_splats.md` (LIRE §2 décisions C1-C9, §3 modèle).
Golden attendu : **`bce813af…` INTACT à chaque tronçon** (vue + outillage ; `data/code/` et pont jamais modifiés).

## Contexte et contraintes (Nico, 2026-12-02)
- Famille (c) de D7 (`docs/rendu/splatting/conception_precuisson_splats.md`) ; liste des familles dans
  `docs/rendu/splatting/backlog_splatting.md` ; modèle le plus proche = famille (e)
  `conception_sol_meteo_splats.md` (son ⑤ « objets épars » → `visuals/PiecesSol.cs`, patron d'atlas par couche et par palier).
- **Golden `bce813af…` intact** : vue + outillage seuls, `data/code/` (pont compris) jamais modifié → aucune donnée neuve.
- **F5 complet différé** jusqu'à ce que (c), (d), (f) soient faites → ce sprint produit une liste F5 (c), pas de F5.
- **Animation = signal d'état** (DA SNES mignon) ; ×64 classé hors jeu au ⑧ de (e) → paliers ×0,5→×32.

## Constat lu au code (2026-12-02)
- `visuals/MacroLife.cs` (315 LDC, bande 🟡) : 18 espèces (table couleur + taille réelle cm), bêtes FIXES au repos,
  fondus in/out 0,6/0,9 s, **sursaut** 1,2 s sur geste (`Signal`), un lot ; icônes via `FauneIcones` (palette indexée,
  8 caps au hash, < 3 px = point de couleur, > 128 px = blocs k×k, écrasement 0,7 « trois-quarts »).
  `MacroLife.Mare.cs` : plancher de taille libellule, `NueeMoustiques` (4 px dansants par moustique, ≥ ×4).
- `visuals/FauneSilhouettes.cs` : 23 silhouettes (18 + 5 butineurs) + pollen, en ellipses de dessus, couleurs par
  partie (rampes RampesDa), tons, détails « Fin », motifs (bandes, segments, piquants, écailles), serpent ondulant.
- `visuals/ForagerLayer.cs` (+ `.Bord`) : butineurs qui sautent de fleur en fleur (mouvement = signal), pollen porté.
- `visuals/CarpophoreLayer.cs` + `CarpophoreStyles.cs` : 13 espèces, 7 formes (`FormeCarpo`), touffes, taille ∝ densité
  du réseau ±20 % au hash, **≥ ×4 seulement**, **couleurs LITTÉRALES (hors palette indexée → ne suivent pas le soleil)**.
- Snapshot : faune `[r, c, x, y, activite]` ; carpophore `[r, c, x, y, densite, role, espece, slot]`. Aucun état
  « mange / fuit / âge du chapeau » → toute pose doit se déduire de ce qui existe (geste, mouvement, fondu, densité).
- Encyclopédie : fiches animal/champignon MONO-niveau, sans portrait (portraits D6 = plantes seules, `visuals/Portraits.cs`).

## Décisions arrêtées
- **C1 (Nico, lot 1)** : **une recette sculptée à la main PAR ESPÈCE** (fidélité maximale à la DA), pas de grammaire
  de plans de corps. Étendu aux champignons par cohérence (13 recettes, Claude). Teintes = palette, une couche cuite
  par couleur de partie (patron souche `mousse`/`coeur` de (e)) ; table de couleurs de `FauneSilhouettes` = source des teintes.
- **C2 (Nico, lot 1)** : poses = **repos** (toutes) + **alerte** (remplace le sursaut sur geste) + **2 poses d'ailes en
  vol + posé** (butineurs, libellule) + champignons **4 stades : bouton → mi-ouvert → ouvert (pousse jouée à
  l'apparition) → putréfaction (jouée à la disparition, avant le fondu)**. Tout se déduit des signaux existants.
- **C3 (Nico, lot 1)** : **portraits encyclopédie inclus** : 1 par fiche mono-niveau = 23 faune (`FAUNE_ENCYCLO`, lombric
  compris — portrait seul, jamais en jeu) + 13 champignons (`FICHES_CHAMPIGNON`) = 36.
- Infra : réutiliser `PiecesSol` (atlas par couche et par palier) ; adaptateurs en partials (MacroLife 315 LDC).

## Tronçons (golden `bce813af…` intact partout)
| # | Kickoff | État |
|---|---|---|
| ① | `01_atelier_faune.md` — outil + 3 témoins (coccinelle, merle, abeille), **porte de décision** | à faire |
| ② | `02_invertebres_butineurs.md` — 13 espèces + pollen (lombric : portrait seul) | à faire |
| ③ | `03_vertebres.md` — 7 espèces | à faire |
| ④ | `04_champignons.md` — 13 × 4 stades × 3 classes | à faire |
| ⑤ | `05_vue_faune.md` — MacroLife, ForagerLayer, PlancheFaune, nuée ; alerte, vol | à faire |
| ⑥ | `06_vue_champignons.md` — palette indexée, pousse, putréfaction | à faire |
| ⑦ | `07_portraits.md` — 36 portraits + fiche mono de l'encyclopédie | à faire |
| ⑧ | `08_revue_f5.md` — revue ×0,5→×32, liste F5 (c), clôture | à faire |
Ordre : ① → (②, ③, ④) ; ⑤ après ②③ ; ⑥ après ④ ; ⑦ après ②③④ ; ⑧ en dernier.
Piège vérifié au code : `PiecesSol.Construire` ne garde que la variante 0 dès ×16 (`PalierUneVariante`) — ici
les variantes sont des POSES (⑤⑥ doivent lever cette réduction, jamais retirer une pose).

## Comptes rendus
(à remplir par chaque tronçon : fait, écarts au kickoff, mesures avec leurs limites entre crochets, points F5)

## REPRISE
Lire `CLAUDE.md`, ce fichier, la conception, puis le kickoff du premier tronçon « à faire ». Lancer :
`/sprint-auto sprint_faune_champignons_splats`.
