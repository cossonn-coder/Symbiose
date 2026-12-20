# Conception — INTÉRIEURS EN SPLATS (D166)

> ⚠️ **Révisée le 2026-12-20 par D185** : `docs/joueur/outils/conception_abri_etabli.md` (vue en perspective au
> lieu de I1 « de face », abri de jardin neuf, établi complet + mini-jeux ; §3, §5 et §7 supplantés).

FIGÉE le 2026-12-20 (`/conception`, arbitrages de Nico en deux lots). Source : [D166](../../../DETTE.md)
(retour F5 du 2026-12-17 : « sous l'abri il n'y a pas assez de place pour lire les outils, et les arbres devant ne sont
pas transparents → les onglets prennent tout l'écran et montrent la pièce, où l'on clique directement les objets »).
Absorbe [D178](../../../DETTE.md) (b) (outils rangés à l'Atelier non cliquables). Touche [D169](../../../DETTE.md)
(icônes en onglet) pour les onglets Appentis et Atelier seulement.

Deux sprints minuscules, golden `bce813af…` intact partout :
`sprints/rendu/splatting/sprint_interieur_appentis/` (4 tronçons), puis `sprints/rendu/splatting/sprint_interieur_atelier/` (2 tronçons).

## 1. Le principe

Ouvrir l'Appentis (ou l'Atelier) n'affiche plus une liste : c'est **la pièce elle-même**, en plein écran, peinte en
gaussian splats cuits (même chaîne que le jardin, `tools/splat/cuire.js`). Chaque objet a sa place, on le **survole**
pour lire son état en mots, on le **clique** pour agir. La pièce est un **miroir du moteur** : outils rouillés par
l'humidité, tas de bois qui grossit à chaque taille gardée, feuilles glanées — tout vient du pont, la vue ne décide rien.

## 2. Décisions (Nico, 2026-12-20)

| # | Décision | Pourquoi |
|---|---|---|
| I1 | **Vue DE FACE** (scène frontale : mur du fond, mur à outils, établi/billot) | Lisible, chaque objet a sa place. Coût : outils à recuire DEBOUT vus de face (les `outil_*` existants sont couchés, en iso). |
| I2 | **La pièce REMPLACE le texte** de l'onglet : plein écran, bulle au survol, menu au clic | Philo #5 (indices visuels, pas de liste) ; on agit sur l'objet, pas sur un bouton. |
| I3 | **Périmètre** : Appentis, puis Atelier. Abri de jardin et poulailler plus tard | Ils n'existent pas au moteur ; les concevoir serait un autre sujet. Pas d'outils d'atelier neufs à mécanique. |
| I4 | **Accès** : clic sur le bâtiment au jardin OU onglet → la même pièce | Deux portes, un seul écran. |
| I5 | **Rangement de bon sens** : petits outils à main AU MUR ; gros objets AU SOL à gauche/droite, rangés logiquement et de façon ergonomique ; étagères, établi, billot pour poser | Consigne de Nico. Un broyeur ne va pas au mur. |
| I6 | **Lumière fixe cuite, pas de dehors** | Sprint minuscule ; l'ouverture sur la saison et la météo → dette D179. |

## 3. L'appentis vu de face

L'appentis est un abri bas (300 × 150 cm, 220 cm sous le pan, `sim/appentis_lieu.py`) : on le regarde depuis sa face
ouverte, le mur du fond = le pignon de la maison. Plan (gauche → droite) :

- **Gauche — le bois** : les **fagots** en bottes empilées (une botte par fagot du pont), le **bois mêlé** en vrac au
  pied, l'**osier** debout contre le mur. Un **billot** avec la **hache plantée** (à côté du bois qu'elle fend).
- **Centre — la planche à outils** : petits outils à main pendus, chacun à sa place, **silhouette peinte** derrière :
  sécateur, greffoir, coupe-branches, serpe, scie. Au-dessus, une **étagère** : **pierre à aiguiser**, pots empilés,
  paniers, voile roulé, botte de tuteurs (seulement ce que le joueur possède).
- **Droite — le lourd** : un **râtelier** pour les longs manches debout (bêche, grelinette, pioche) ; au sol le
  **broyeur**, l'**arrosoir**, le **tas de feuilles**.

**Silhouettes** (I5) : seuls les outils **qui vont au mur ou au râtelier** en ont une. Outil possédé mais ailleurs →
silhouette vide, la bulle dit où (« au jardin », « en main », « à l'atelier », « dans son colis »). Outil jamais
possédé → rien (on ne révèle pas le catalogue). Les gros objets au sol n'ont pas de silhouette : absents, leur place est
simplement vide.

Une place **par objet, fixe** (table de places dans la vue) : un outil retrouve toujours son crochet — c'est
l'ergonomie d'un vrai mur à outils, et le joueur apprend la pièce par cœur.

## 4. Agir dans la pièce

- **Survol** → bulle en MOTS (fabriqués par le pont, jamais de chiffre) : état de l'outil (`etat_lisible` : lame
  émoussée, rouillé, manche usé…), texte du fagot (« noisetier, fin, droit, sec — une brassée »), tas en mots…
- **Clic** → petit menu contextuel :
  - outil rangé ICI : **Prendre** (comme le « Prendre » de l'Atelier : en main, geste principal armé), **Affûter**
    (si émoussé ; l'appentis affûte déjà, une pierre suffit) ;
  - silhouette d'un outil SUR SOI (en main / porté) : **Ranger ici** ;
  - outil au jardin, ailleurs, ou objet de stock : bulle seule (pas d'action à l'appentis : on n'y construit rien, AP3).
- **Moteur** : `ranger` choisit aujourd'hui le lieu tout seul (l'Atelier s'il est bâti, sinon l'appentis —
  `sim/outils_objets.ranger`). Il reçoit un **`lieu` optionnel** (validé dans `RANGES`) ; absent = comportement actuel.
  Seul changement moteur de la conception.
- **Pause** : pièce ouverte = sim en pause, pause d'avant restaurée à la fermeture (même règle que les onglets de
  `ConsultationPanel`). Fermer : Échap, clic droit hors objet, ou un bouton discret.

## 5. L'atelier vu de face (sprint 2)

Même cadre (même nœud de pièce, autre table de places, autre décor). Un **établi** avec **étau** au centre ; au mur,
les outils de jardin rangés à l'atelier (mêmes crochets, mêmes silhouettes) et des **outils d'atelier en décor** (marteau,
rabot, vilebrequin, maillet, équerre) — **sans mécanique** (bulle seule, saveur « entretenir la maison ») ; râtelier
des longs manches ; une fenêtre qui donne la lumière fixe.
- **Établi** → menu : construire (panier, tuteurs — un choix par fagot qui convient, recettes lues au pont),
  **Emmancher** (remplacer le manche d'un outil rangé ici, choix du fagot), **Démonter l'atelier**.
- Les fagots restent à l'appentis (le pont dit lesquels conviennent) : l'établi les propose par leurs mots.
- **Avant que l'Atelier soit bâti**, l'onglet Atelier garde sa page texte actuelle (lettre de Gaston, « Bâtir
  l'atelier au jardin… ») ; une fois bâti, onglet et clic sur le bâtiment ouvrent la pièce. Absorbe D178 (b).

## 6. Grain, cuisson, coûts

- **Grain** : 1 px d'art = 4 px écran, Nearest (comme l'encart du ciel, `world/SkyVignette.cs`) → pièce ≈ 480 × 270 px
  d'art. Échelle unique fixée au tronçon de cuisson (largeur intérieure 300 cm ≈ 440 px d'art). Pièces cuites au palier
  ×8 lues à 1 texel = 1 px d'art (patron `visuals/CielSplats.cs`).
- **Soleil fixe** (`recette.soleilFixe`, une seule vue, déjà dans `cuire.js`) : lumière venue de la face ouverte
  (appentis) ou de la fenêtre (atelier), cuite une fois.
- **États sans recuisson** : rouille = teinte de la couche `metal` ; vert/sec d'un fagot = teinte du bois ; manche
  cassé / tête émoussée = poses (comme `visuals/OutilNode.cs`). Silhouette = masque de la pièce de l'outil re-teinté
  en ton sombre par la vue.
- **Porte de cuisson** : toute pièce > 30 min CPU [VM] se **scinde** (leçon D178 (f) : pièce `atelier` > 2 h, chaîne
  V8 > 512 Mo). Le décor se cuit en panneaux (mur, sol, planche, étagère, râtelier, billot…), jamais d'un bloc.
- **Perf** : jeu en pause pièce ouverte ; ~40 objets dessinés, redessin au changement seulement → ~0 sur le tick et la
  vue du jardin. Poids des assets : mesuré au tronçon de cuisson [à mesurer].

## 7. Ce que la conception ne fait PAS
- Pas d'abri de jardin ni de poulailler (bâtiments à concevoir d'abord).
- Pas d'ouverture sur le dehors (D179).
- Pas d'encombrement / volume (D164), pas d'inventaire = palette (D168).
- Pas d'outils d'atelier à mécanique (décor seul).
- Pas de déplacement libre des objets dans la pièce (places fixes).
