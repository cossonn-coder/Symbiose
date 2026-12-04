# Conception — stylisation pixel-art « style tomate » (suite de D145)

> Figée le 2026-12-04 (`/conception`, dialogue avec Nico, carnet :
> `sprints/rendu/splatting/sprint_stylisation_pixelart/00_etat.md`).
> Sprint : `sprints/rendu/splatting/sprint_stylisation_pixelart/` (6 tronçons).
> **Golden `bce813af…` intact partout** : vue + outillage de cuisson ; `data/code/` et le pont ne sont pas touchés.
> **Remplace** la stylisation de `conception_passe_pixelart.md` (§ contour et filtre anti-moucheté du ③) et
> **amende** son plafond P1 (densité max ×8 → ×4, pixel de 4 px écran dès ×2). `sprint_passe_pixelart` est
> clos à ③ ; ses ④⑤ (sol, allées, porte, fenêtres, pollen) retournent en dette D146.

## 1. Le constat

`sprint_passe_pixelart` ③ (filtre majoritaire + liseré 1 px) a laissé l'image quasi identique (verdict Nico,
2026-12-04). Deux maquettes de pixel-art **dessiné par règles** (`maquettes/jardin_x*.png`,
`jardin_v2_x*.png`) ont été rejetées dès ×4 (« dessin d'enfant », champignons « horribles »). En revanche, la
toute première image splats du projet — la tomate prototype du 2026-11-20
(`docs/rendu/splatting/prototype/tomate_final.png`) — est jugée **magnifique**, et la maquette d'un coin de
jardin refait dans ce style (`maquettes/tomate_x*.png`) est retenue : « beaucoup mieux ».

**Pourquoi la tomate est belle et le jeu non** [mesuré sur les PNG et lu au code, n=1 plant] :

| | Tomate prototype / maquette | Jeu aujourd'hui |
|---|---|---|
| Lumière à la cuisson | soleil réel (`sunK 0.6`, `amb 0.4`, `sky 0.22`) : faces éclairées, ombres propres, une feuille ombre l'autre | **sans soleil** (`tools/splat/cuire.js` `sunK = 0`, ambiant seul) ; le shader monte/descend le ton selon 8 orientations écran (`visuals/palette_indexee.gdshader`) |
| Tramage | `dither 0.25` | `dither 0` |
| Taille du pixel | rendu interne 225×155 affiché ×4 (pixel = 4 px écran) | pixel = 2 px écran (SubViewport ×2) jusqu'à ×8 |
| Ombre au sol | silhouette projetée de chaque feuille, tige, pétale | une capsule translucide par plante (`visuals/PlantShadow.cs`) |
| Zoom fort | `tomate_zoom.png` = la même image agrandie (zoom « Paint ») | cuisson ×8 agrandie à ×16/×32 (passe pixel-art ①) |

## 2. Décisions (Nico, 2026-12-04)

| # | Décision | Raison |
|---|---|---|
| S1 | **Style tomate pour toutes les familles splats** (plantes, écorces, sol/tapis, maison, structures, lisière, faune, carpophores) ; icônes de gestes faites main exclues ; portraits d'encyclopédie déjà dans ce style (`cuire_portraits*.js` : soleil + `dither 0.25`) | Homogénéité = condition de l'absence de contour |
| S2 | **Pas de contour noir** tant que le rendu est homogène ; le liseré et le filtre majoritaire du ③ (`tools/splat/lib/style.js`) sont retirés | La tomate n'en a pas ; le volume détache les objets |
| S3 | **Soleil CUIT dans les pièces, FIXE AU MONDE : plein sud**, hauteur ~45° (à caler sur la planche du ①). Vue tournée (D35) = autre éclairage à l'écran → chaque pièce est cuite pour les **4 orientations de vue** ; vue de dos = contre-jour assumé | Choix Nico (« fixe au monde ») ; soleil mobile + ombres recalculées = besoin d'une carte graphique (backlog) |
| S4 | **Ombres au sol FIXES**, du même soleil sud, en **silhouette** (chaque organe projeté), à la place des capsules ; l'ombre de la maison suit la même règle | Cohérence avec le modelé cuit ; le moteur continue de calculer les vraies ombres (LightField, simulation intacte) — l'évolution « ombres mobiles » attend le matériel graphique |
| S5 | **×16 / ×32 = agrandissement pur** de l'image ×8 ; recuisson plus fine **éliminée** | Choix Nico (« quitte à être plus pixelisé et moins lourd ») |
| S6 | **Pixel de dessin = 2 px écran à ×0,5 et ×1, 4 px de ×2 à ×8**, puis 8 / 16 px à ×16 / ×32 | Taille du pixel de la tomate ; validé sur la maquette à tous les paliers |
| S7 | Amanites et petits objets **à taille nature** (fin de l'exagération ×3) | Choix Nico (2026-12-04) ; on les découvre en zoomant |

## 3. Le modèle

### 3.1 Densité de cuisson (amende P1 de la passe pixel-art)

La vue pose un pixel interne = 2 px écran (SubViewport ×2). Pour un pixel de dessin de 4 px écran dès ×2, la
densité de cuisson est la moitié du palier :

| Palier affiché | ×0,5 | ×1 | ×2 | ×4 | ×8 | ×16 | ×32 |
|---|---|---|---|---|---|---|---|
| Densité de cuisson lue | 0,5 | 1 | 1 | 2 | 4 | 4 | 4 |
| Agrandissement Nearest | 1 | 1 | 2 | 2 | 2 | 4 | 8 |
| Pixel de dessin (px écran) | 2 | 2 | 4 | 4 | 4 | 8 | 16 |

Paliers cuits : **×0,5, ×1, ×2, ×4** (plus rien à ×8). Les sur-couches de détail et les trous D5, aujourd'hui
cuits à ×8, passent à la densité max (×4) ; les SEUILS d'information (symptômes ×16, intime ×32, LOD) restent
sur le zoom affiché (règle P4 de la passe pixel-art, inchangée). Point de vérité vue :
`world/WorldView.Camera.cs` (`DensiteMax`, `Densite(z)`, `Agrandissement(z)`) ; outils : `tools/splat/lib/iso.js`
(`DENSITE_MAX`, `PALIERS`, `plafonner`).

### 3.2 Lumière cuite

- Réglages de référence = ceux de la tomate et de la maquette : `sunK 0.6`, `amb 0.4`, `sky 0.22`,
  `dither 0.25`. Direction : **sud, ~45° au-dessus de l'horizon**, exprimée dans le repère MONDE, puis ramenée
  dans le repère de la pièce selon le lacet de l'organe et l'orientation de vue (0..3).
- La pièce cuite porte directement son ton éclairé (creux → éclat) ; le **shader ne module plus le ton par
  l'orientation** (8 directions écran) : il ne lit plus que ton → palette (LUT par espèce, teintes saisonnières
  et physiologiques inchangées). Même simplification pour les autres shaders qui font ce modelé
  (`decor_indexe`, `tapis_sol`, `objets_sol` — à confirmer au code).
- Les 4 jeux d'orientation de vue : un seul jeu chargé à la fois (celui de la vue courante) ; tourner la vue
  recharge. Le coût disque ×4 est compensé en partie par la suppression des cuissons ×8 [non mesuré : c'est
  l'objet de la porte de décision du ①].

### 3.3 Ombres au sol en silhouette

Chaque organe posé connaît sa position 3D (collet + segments) : son ombre est la même pièce, en ton d'ombre
translucide, posée au sol au point `position − hauteur · direction_soleil / tan(élévation)`, aplatie selon
l'élévation. Soleil fixe → la couche d'ombres ne se recalcule que quand une plante change (pas de pas de
soleil). Remplace `PlantShadow` (capsules) et la projection de l'ombre de la maison à l'écran ; la
simulation (LightField, ombre maison dans le moteur) n'est pas touchée. Couleur : l'ombre teintée vert-noir
du brief (jamais noire).

## 4. Coûts et risques

- **Temps de cuisson** : ×4 orientations, ÷4 en surface (densité moitié) → ordre de grandeur inchangé par
  pièce, mais à mesurer au ① sur une famille témoin avant de lancer ③④. Les recuissons globales ont coûté
  ~3 h sur la VM [mesures précédentes, machine chargée].
- **Mémoire** : plus de cuisson ×8 ; à ×8/×16/×32 la vue lit la cuisson ×4 → atlas ~4× plus légers qu'après
  la passe pixel-art [estimation, à mesurer au ②].
- **Contre-jour en vue de dos** : faces vues sombres ; accepté (S3).
- **Écart moteur / image** : la simulation garde un soleil mobile ; l'image a un soleil sud fixe. Accepté
  jusqu'au matériel graphique (backlog).

## 5. Tronçons

| # | Tronçon | Golden |
|---|---|---|
| ① | Cuiseur style tomate (soleil sud ×4 orientations, `dither 0.25`, densités, retrait du ③) sur la famille témoin **feuilles** + planche vs maquette + mesure du temps → **porte de décision** | intact |
| ② | Vue : table densité/agrandissement, jeu d'atlas par orientation de vue, shaders ton → palette, mesures RAM/VRAM | intact |
| ③ | Recuisson de toutes les pièces de plantes (organes, têtes, fruits, épis, détails, trous, écorces) ; purge ×8 | intact |
| ④ | Recuisson maison, structures, lisière, sol/tapis, faune, carpophores ; purge ×8 | intact |
| ⑤ | Ombres au sol en silhouette fixes (plantes + maison) | intact |
| ⑥ | Vue Godot / clôture : planche ×0,5→×32 comparée à la maquette, liste F5, docs, dette, clôture `passe_pixelart` | intact |

## 6. Hors périmètre (renvois)

- D146 a, b, c, d, e (porte, fenêtres à semis, sol nu ≠ paillis, allées, pollen) : à refaire dans le nouveau
  style, **après** ce sprint (dette D146 ; travail partiel du ④ de la passe pixel-art dans `git stash`).
- Soleil mobile + ombres recalculées : backlog (`docs/rendu/splatting/backlog_splatting.md`), attend une carte
  graphique.
