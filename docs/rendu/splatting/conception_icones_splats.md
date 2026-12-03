# Conception — icônes de gestes en splats (famille (f) du programme « tout en splats »)

> Figée le 2026-12-03 (`/conception`, Nico : « c'est bon pour moi »). Sprint :
> `sprints/rendu/splatting/sprint_icones_splats/` (5 tronçons). Conception mère :
> `conception_precuisson_splats.md` (D7 programme, D8 « icônes = petits objets en splats, trois quarts »).
> **Golden `bce813af…` intact partout** (vue + outillage ; `data/code/` et pont jamais touchés).
> F5 en pause jusqu'au nouveau PC : ce sprint livre une liste F5 (f) et la liste F5 EXHAUSTIVE (a)→(f).

## 1. Intention

Dernière famille du programme. Les icônes de gestes (barre, tiroir, curseur, objet en main, témoin de
l'automate, animations d'exécution, pastilles de réglage) passent du dessin à la main au **rendu de vrais
objets en splats**, réduits à la grille pixel-art du HUD. La ruche de l'icône devient la ruche du jardin
(recette (d)) : l'icône et le monde parlent enfin le même vocabulaire (Nico, F5 2026-11-16 : « ruche à
dessiner comme son icône »).

« Icônes de faune » du backlog = `visuals/FauneIcones.cs` (bêtes au monde) : **déjà remplacées par (c)**
(`MacroLife.Splats.cs`), hors périmètre.

## 2. Décisions (Nico, 2026-12-03)

| # | Décision | Raison |
|---|---|---|
| I1 | **Pas de porte de lisibilité** : on cuit tout ; la planche finale (capture VM, lue au Read) vérifie. Un outil mal lu est SIGNALÉ en liste F5, pas renvoyé à Nico en cours de sprint | F5 impossible avant le nouveau PC ; Nico préfère avancer |
| I2 | **Lumière cuite fixe (haut-gauche) + couleurs de l'alphabet `Palette16.Maitre` + contour K 1 px** ; PAS de palette indexée au soleil | Une icône d'interface ne doit changer ni la nuit ni selon l'heure |
| I3 | **Tout recuit en 3D** : 47 icônes + chaque image des suites d'animation + main gantée + objets en main + silhouettes + pastilles | HUD des gestes homogène |
| I4 | **16 px de dessin affichés ×2** (32 px écran), comme aujourd'hui | Grain SNES du HUD, cohérent avec le reste |
| I5 | **Pastille « graine » = organe emblématique** de l'espèce (fruit, fleur ou feuille, recettes de (a)) | Reconnaissable d'un coup d'œil à 32 px ; une plante entière y serait une touffe |
| I6 | **Outils en diagonale SNES** (manche bas-gauche → tête haut-droite, vus de trois quarts) ; objets posés (bac, ruche, pot…) vus comme au jardin | Convention des objets d'inventaire 16 bits, la plus lisible |

## 3. Le modèle : les splats fabriquent les MÊMES grilles de lettres

Aujourd'hui une icône est une grille 16×16 de lettres (`visuals/IconeGeste.cs`, alphabet de 16 couleurs
de `Palette16.Maitre`, grilles par famille dans `visuals/icones/Icones*.cs`). **Le format ne change pas,
seule la fabrication change** :

1. la recette (JS, `tools/splat/recettes/`) est rendue par ink-studio, sans soleil (comme toutes les
   familles) ; la lib `tools/splat/lib/codes.js` donne par pixel le **ton** (volume : creux/ombre/base),
   l'**orientation** (normale quantifiée à 45°) et la **couche** (matériau) ;
2. un **soleil fixe haut-gauche** monte ou descend le ton selon l'orientation (même logique que
   `PaletteIndexee.MajSoleil`, appliquée une fois hors ligne) ;
3. la **lettre** = la rampe du matériau indexée par ce ton (métal M/S/W, bois B/C/L, vert G/V, eau E/A,
   terre T/B/C, terre cuite O, accents R/Y…) — jamais une couleur au plus proche pixel par pixel (bruit) ;
4. réduction à **16 px** (pixel posé si la couverture dépasse un seuil) puis **contour K** extérieur
   (pixel transparent voisin 4-connexe d'un pixel posé) ;
5. le **point chaud** = la pointe 3D déclarée par la recette, projetée dans la grille, forcée sur un
   pixel peint.

Sortie : un manifeste JSON versionné sous `assets/splats/icones/` (grilles, points chauds, images
d'animation). Côté C#, `IconeGeste.Grille`, le point chaud et `AnimationGeste.Suite` lisent le manifeste
s'il est présent et que les splats sont actifs ; sinon les grilles C# actuelles (**repli conservé**,
interrupteur commun Maj+F11 / `SYMBIOSE_SPLATS=0`). Tout le reste (GesteIcon, curseur, silhouettes,
objets en main, témoin de l'automate, `GesteMonde`, vérification `Defauts`) **ne change pas**.

Proportions : une recette d'icône peut exagérer (tête d'outil grossie) — c'est une convention d'icône,
pas un écart à la vérité du moteur (la philo #5 vise le jardin, pas le HUD).

Alphabet : étendu (nouvelles lettres → rangs existants de `Palette16.Maitre`, ex. rose, violet) seulement
si une pastille de graine l'exige. Aucune couleur hors `Palette16.Maitre`.

## 4. Animations

Chaque image d'une suite (4-6 images par geste, `visuals/icones/Anims*.cs`) devient une **pose clé de la
recette** : l'arrosoir se penche en 3D, l'eau sort en splats, la botte monte puis écrase, la main se ferme
sur la touffe. Les effets (gouttes, mottes, copeaux, éclats) sont des splats de la même cuisson. La
**secousse de refus** et le **tap** restent des translations d'image (aucune perte en pixel-art). Les mêmes
images servent au monde (`AnimationGeste.TexturesMonde` → `GesteMonde`).

## 5. Réutilisation

| Source | Sert à |
|---|---|
| (d) bac compost, pile/rondin, pot, bac de culture, ruche, perchoir/tuteur/treillis/pergola, voile, cloche, ombrière | icônes `poser_*`, `deplacer_pot`, `recolter_miel`, `composter`… |
| (c) coccinelle, abeille | `favoriser_auxiliaire`, `recolter_miel` |
| (a) feuilles, têtes, fruits, bourgeons | pastilles graine (organe emblématique), `planter`, `bouturer`, `greffer`, `repiquer`, `pincer` |
| (e) tapis paille, BRF, aiguilles, feuilles mortes, terres, eau | pastilles paillis/substrat, `pailler`, `epandre`, effets d'animation |
| À créer | arrosoir, sécateur, scie, bêche, grelinette, fourche, pelle, hache, greffoir, broyeur… ; main gantée (poses : pointer, ouverte, pince, poing) ; botte |

## 6. Tronçons

| # | Tronçon | Golden |
|---|---|---|
| ① | Atelier de cuisson d'icônes + chargeur C# + repli + planche comparative ; 4 témoins (arrosoir, sécateur, bac, main gantée) | intact |
| ② | Outils, mains, botte : familles eau, taille, sol, main, paysage, semis | intact |
| ③ | Objets posés (structures, compost), objets en main, pastilles graine / substrat / paillis | intact |
| ④ | Animations : suites recuites en poses 3D, effets en splats | intact |
| ⑤ | Vue Godot complète, planche finale, liste F5 (f) + liste F5 exhaustive (a)→(f), clôture | intact |

## 7. Coût et risques

- Hors ligne : ~50 recettes, quelques centaines de cuissons de 16 px ; manifeste ~100 Ko. En jeu : nul
  (une grille lue au lieu d'une grille compilée, cuite une fois en texture comme aujourd'hui).
- **Lisibilité à 16 px sans porte (I1)** : risque principal ; les exagérations de proportions et le
  contour sont les leviers ; un échec résiduel va en liste F5.
- Le traitement pixel-art du §3 (rampe par matériau + lumière fixe + contour) est le **prototype** de la
  question plus large ouverte en D145 (passe pixel-art de toutes les familles) : le documenter proprement.
