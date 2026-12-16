# Conception — Retouches rivière & chemin (D157)

Figée le 2026-12-16 (`/conception`, OK Nico). Retours F5 du sprint RIVIÈRE & CHEMIN EN SPLATS (D155,
`sprints/rendu/splatting/sprint_riviere_chemin_splats/00_etat.md` §F5). Sprint :
`sprints/rendu/splatting/sprint_retouches_riviere_chemin/`. Golden `bce813af…` **intact** partout.

Le relief (géologie, érosion, vallée creusée, falaise calcaire) est **hors sujet** : c'est D158, qui
reposera rivière, chemin et ouvrages sur un terrain en relief. Ce sprint corrige ce qui gêne au F5
**sans** anticiper D158 : la falaise « en briques » n'est pas retouchée.

## 1. Passerelle — deux garde-corps et des lampions
- Le garde-corps de `tools/splat/recettes/lisiere_passerelle.js` (aujourd'hui côté −z seul, 90 cm au-dessus
  du tablier, un poteau par segment milieu) est **doublé côté +z**, symétrique.
- **Lampions** : nouvelle recette `lisiere_lampion` (poteau de bois ~120 cm + lanterne de papier chaud
  suspendue), posée **aux deux bouts** de la passerelle, sur la sole de berge, de chaque côté du tablier
  ou d'un seul (choix de l'agent au rendu, annoncé). **Éteints et fixes** : la vue n'a pas de cycle
  jour/nuit, et dans la DA l'animation est un signal d'état (rien à signaler ici).
- Largeur de la passerelle **inchangée** (validée au F5).

## 2. Chemin — piste forestière de montagne, très peu utilisée
Toujours le « petit chemin carrossable » de la boîte aux lettres (le colis arrive par là), mais **effacé** :
- **deux traces de roues à peine lisibles et intermittentes** (contraste faible avec la terre, interrompues
  par l'herbe au hash/bruit MONDE), herbe rase **presque partout** (la terre n'affleure que dans les traces) ;
- largeur nominale **~180 cm** (220 avant) ; **évasement au bord du jardin ~30 cm/côté** (90 avant) ;
- bords encore plus flous (l'herbe haute déborde), flaques et neige inchangées (elles restent lues du
  moteur, dans les creux des traces).
Valeurs = placeholders F5.

## 3. Le chemin ne passe jamais côté falaise
- Le bord du chemin (et donc la boîte aux lettres) est tiré dans `data/code/sim/boite_aux_lettres.py`
  `geometrie()` par un hash de la graine, sans regarder la ceinture.
- **Règle** : on garde le tirage ; si le côté tiré porte une **falaise** dans `game_state["ceinture"]`, le
  chemin **glisse au prochain côté non-falaise en sens horaire** (nord → est → sud → ouest). Il en existe
  toujours un : une falaise n'apparaît qu'à côté d'une rivière (`fields/peripherie.generer_ceinture`,
  passage 2). Sans ceinture : comportement actuel.
- **Pourquoi glisser plutôt que re-tirer parmi les côtés restants** : les graines sans falaise gardent leur
  boîte au même endroit, et un banc qui tourne la ceinture vers le chemin reste stable.
- **Marches abandonnées** (« empilement de morceaux d'escalier impraticables ») : la vue ne les pose plus
  jamais. Recette `lisiere_marches` et code des volées (`PosesMarches`) **conservés en dormance** (règle
  projet : on ne jette pas de code), commentés comme tels.
- Banc `chemin_falaise` → **banc témoin** : une falaise est sur le côté tiré, le chemin doit partir ailleurs.

## 4. La rivière va d'un bord de la carte à l'autre
- Aujourd'hui chaque secteur de ceinture ne couvre que la longueur du jardin (`u ∈ [0, W]`) ; la rivière
  s'arrête net aux **carrés de coin** (aplats de fond, fin de `DrawAssise`). Elle est désormais prolongée
  **dans les deux coins jusqu'à `FondCm`** (bord du cadre au dézoom maximal) : lit, eau au shader, berges.
  Toujours **hors du jardin** par construction (elle reste parallèle au bord, à sa distance d'axe).
- **Confluence** : deux rivières sur des bords voisins (~18 % des graines, 2 000 graines) se rencontrent
  dans un coin. La **mieux classée** (rang déterministe au hash du secteur) est complète ; l'autre est un
  **affluent** qui finit **sur l'axe** de la principale, et son courant coule **vers** la confluence.
  Rivières opposées = deux rivières complètes parallèles. Cas rare (3-4 rivières, ~2 %) d'une rivière moins
  bien classée que ses deux voisines : bras entre deux rivières, accepté.
- **Vue seule** : les coins ne sont pas simulés, le moteur ne change pas (le pont non plus). Ouvrages
  (seuil, rigole, restes) et mare de lisière restent dans `[0, W]`. Rendu en aplats (`SYMBIOSE_SPLATS=0`)
  inchangé.

## 5. Coût
Zéro au tick (vue seule + une lecture de la ceinture dans une fonction pure appelée à la sérialisation).
La maille du décor grossit de deux prolongements de ruban par rivière ; elle n'est reconstruite qu'au
changement de palier. À mesurer au banc (×4, FPS et draw calls avant/après).

## 6. Tronçons
① bord du chemin (Python) · ② recettes passerelle + lampion (cuisson) · ③ vue chemin + passerelle +
dormance des marches · ④ vue rivière bord à bord + confluence · ⑤ bancs, planche, perf, §F5, clôture.
