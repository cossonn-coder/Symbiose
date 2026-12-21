# Sprint MINI-JEUX DE L'ATELIER (D185, 4ᵉ et dernier sprint) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§5). **Préalable :
`sprints/rendu/splatting/sprint_interieur_atelier/` CLOS** (actions avec paramètre `q`, pièce de l'atelier, point
d'entrée « action → mini-jeu → q »). Golden `bce813af…` **intact à tous les tronçons**. Pas de DeepSeek.
Jamais `test_epaisseur_500ans`.

## Décisions clés (Nico, 2026-12-20)
- Chaque action d'entretien / construction = un **mini-jeu** ; la vue en tire **`q ∈ [0,1]`**, le moteur applique
  (déterministe : le geste est un paramètre). Retour VISUEL, aucune jauge ni chiffre.
- **L'adresse compte** : angle, force, régularité, couverture, juste emploi. Résultat continu, **jamais de dégât**.
- **La main apprend** : tolérance par action qui s'élargit à la répétition ; maîtrise haute → **geste sûr** en 1 clic.
- Affûter : médaillon EN COUPE, **x = glisser, y = angle, vitesse = force** ; **angle cible par outil** (≈15° lames
  fines, 20-25° serpe/coupe-branches, 25-35° hache/bêche/pioche). Tuteur : branche droite de bonne grosseur,
  **ébrancher au ras**, **appointer la base**.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_main.md` — main qui apprend, geste sûr, pont | **FAIT** (2026-12-21, golden intact, non commité) |
| ② | `02_affuter.md` — médaillon pierre + meule (abri et atelier) | **FAIT côté code** (2026-12-21, golden intact, build vert, F5 attendu, non commité) |
| ③ | `03_emmancher.md` — étau, plane, maillet, cheville | à faire |
| ④ | `04_gratter_huiler.md` — brosse + pinceau | à faire |
| ⑤ | `05_panier_tuteur.md` — tresser ; choisir, ébrancher, appointer ; clôture §F5 de la série D185 | à faire |

## §① — fait (2026-12-21)
**Clés de pont réelles (0.6.46)** :
- `player.mains` = `{action: {tolerance, sur_possible}}`, les sept actions toujours présentes : `affuter_pierre`, `affuter_meule`, `emmancher`,
  `derouiller`, `huiler`, `panier`, `tuteurs`. Main neuve = `{1.0, false}` ; `tolerance` monte jusqu'à 2,5 (jamais affichée).
- `affuter`, `construire`, `derouiller`, `huiler` acceptent `sur?` (booléen, défaut `false`). Acquis → `q` ignorée, vaut 1. Pas acquis →
  `applied: false`, « ta main n'est pas encore assez sûre pour ce geste », sans dépense. Non booléen → `ok: false`.
- Recettes de `construire` → actions : `manche` → `emmancher`, `panier` → `panier`, `tuteurs` → `tuteurs`.

**Moteur** : `sim/mains.py` (neuf) ; `sur` dans `outils_usure.affuter`, `etabli.derouiller` / `huiler`, `atelier_construire.construire`. État
`game_state["mains"][player][action]` = entier, écrit seulement par une action réussie. Pont : `etabli_pont.bloc_mains`, `lire_geste`.

**Objets de maîtrise** : affûter, emmancher, dérouiller, huiler → technique NEUVE `entretien-des-outils` (fiche en 3 niveaux ; `pierre-à-aiguiser` et
`meule` sont des objets, pas un savoir-faire) ; panier → `vannerie` ; tuteurs → `taille` (ébrancher et appointer, déjà apprise au jardin).
Chaque réussite crédite cet objet du poids d'un geste au jardin (0,34).
**Placeholders F5** : tolérance 1 + 1,5 × (1 − e^(−n/8)) ; geste sûr au palier 3 = 18 gestes du savoir-faire, toutes actions d'entretien confondues.

**Vérifié** : golden `bce813af…` INCHANGÉ ; `tests/test_mains.py` (neuf) 40/40 ; `test_sim_server` 414/414 ; 26 autres suites voisines vertes ; `dotnet build` vert.
LDC : `mains.py` 29 ; `serialize.py` 363 (🟡, +1, pré-existant) ; le reste ≤ 236. Pas vérifié : rien en vue (aucun C#), calibrages non sentis.

### Écarts au kickoff
- **« Main très exercée, n ≥ 40 » NON codé** : règle sans effet. Chaque geste crédite aussi la maîtrise, donc le palier 3 arrive toujours avant
  (18 gestes). Elle ne servirait que si le palier passait à 4 (42 gestes) ou si le poids baissait.
- **Les tuteurs ne se taillent qu'UNE fois** par avatar (marqueur `posseder_tuteurs`, d'avant) : leur tolérance restera à 1 et la répétition n'y
  apprend rien. Un bon tailleur a le geste sûr dès cette unique botte.
- Le savoir-faire d'entretien est partagé : qui n'a fait qu'huiler 18 fois a aussi le geste sûr à l'affûtage. À juger au F5.
- Une action inutile (huiler un manche déjà huilé) exerce la main ; elle coûte sa Vigueur, donc laissé ainsi.

### À savoir pour ②
- Aucun C# touché : `SimBridge.Affuter` / `Construire` / `Derouiller` / `Huiler` n'envoient pas encore `sur`.
- `sur_possible` vrai → proposer le geste sûr À CÔTÉ du mini-jeu ; faux → ne pas le montrer (le moteur refuse de toute façon).
- `tolerance` multiplie la LARGEUR de la fenêtre (angle, force, rythme), pas `q`. Relire `player.mains` à chaque jeu : elle bouge à chaque réussite.
- Le geste sûr ne sauve pas le mauvais emploi : bêche à la pierre = lame à 0,7, même sûr.
- Angles cibles : `player.etabli.angles_deg` ; emploi : `player.etabli.emploi`.

## §② — fait côté code (2026-12-21)
**Fichiers neufs** : `world/MiniJeu.cs` (cadre commun), `world/MiniJeux.cs` (action → lignes de menu), `visuals/ToileMiniJeu.cs` (toile en
pixels d'art : `Rect`, `Disque`, `Trait`, `Polygone`), `world/MiniJeuAffuter.cs` (dessin, souris), `world/AffutageGeste.cs` (mesure pure, sans Godot),
`world/WorldView.BancAffuter.cs` (banc). `PieceInterieure.Choix` a un champ `Jeu` ; `SimBridge.Affuter` a `sur`.

### Cadre commun — mode d'emploi pour ③ à ⑤
1. Classe `MiniJeuX : MiniJeu` (publique, `partial`, avec un constructeur sans paramètre) : `Taille` (pixels d'art), `Aide` (une ligne), `Avancer(dt)`
   (vrai = fini), `Dessiner(toile)`, `Q`. Lire `Souris` (pixels d'art du médaillon), `Appui` (clic gauche tenu), `Fini` (résultat montré 0,9 s).
2. Mettre la mesure dans une classe à part, sans Godot : on l'essaie en une seconde dans un petit projet console, sans lancer le jeu.
3. Au menu : `MiniJeux.Lignes(joueur, action, verbe, (q, sur) => …pont…, tolerance => new MiniJeuX(…))`. Rend la ligne jouée et, si `sur_possible`,
   « … — geste sûr » en un clic. Marche aussi dans un sous-menu (`Suite`, choix du fagot).
4. Dans `world/GestesEtabli.cs`, remplacer `Geste(…)` (encore à `q` = 1) par ces lignes ; `Etabli(appentis)` devra alors recevoir le bloc joueur,
   comme `Entretien`. Ajouter `sur` à `SimBridge.Construire` / `Derouiller` / `Huiler`.
- La commande ne part qu'à la FIN (`SurFin` → `Repondre`). Échap ou clic droit = abandon, rien d'envoyé, pièce toujours ouverte et en pause.
- `PlacesPiece.Cle` suit maintenant `player.mains` : tolérance et geste sûr sont frais à chaque jeu.

### Affûter
- **x** = place le long du fil, **y** = angle (0 à 45°, position absolue), **clic tenu** = lame posée ; à la meule il lance d'abord la roue.
- **`q` = éclat moyen du fil × régularité**. Fil = 50 cases ; un passage qui MORD (angle et vitesse dans leur fenêtre) ajoute à chaque case franchie
  j/3 (pierre) ou j/2 (meule), plafonné à j ; j = 1 jusqu'à mi-fenêtre d'angle, 0,5 au bord, 0 dehors. L'éclat moyen réunit donc couverture et justesse.
  Régularité = part du chemin faite à la bonne vitesse, 80 % suffisant à avoir 1.
- **Fin** : tout le fil brille (≥ 0,9), ou course épuisée (8 longueurs de fil à la pierre, 6 à la meule). Bon geste : 6 à 10 s [simulé, pas joué à la main].
- **Placeholders F5** : fenêtre d'angle ± 5° × tolérance ; vitesse 0,9 longueur/s, × ou ÷ 2^tolérance ; lissage 60 ms ; roue lancée en 0,8 s, mord
  à mi-régime, freinée par un coup trop vif ; fin montrée 0,9 s.
- **Retours** : biseau taillé à l'angle de l'outil, à plat sur la pierre au bon angle, jour visible sinon ; fil qui s'éclaire ; eau qui sèche ; étincelles
  ou limaille ; lame qui sursaute si elle dérape ; manivelle. Lame dessinée en C#, aucune cuisson.

### Vérifié
- Bancs `tools/capture_vm.sh -b full --interieur abri` et `atelier` : sortie 0, aucun ÉCHEC, clics et outils d'avant intacts ; affûtage joué par de vrais
  événements souris, « scie affûté » (abri, atelier) et « hache affûté » (meule) rendus par le vrai moteur.
- **`q` simulé** (60 images/s) : bon geste 1,00 (pierre, meule) · bord de fenêtre 0,60 · angle qui tremble 0,50 · irrégulier 0,15 · trop vif 0,01 · mauvais
  angle ou trop lent 0. Tolérance 2,5 : à 9° de la cible 0,78 (main neuve : 0) ; irrégulier 1,00.
- **Échap et clic droit** en plein geste : 0 commande envoyée, pièce ouverte et en pause.
- **Geste sûr** : ligne absente si non acquis ; `sur` arrive au moteur, qui le REFUSE en mots. Son succès n'est pas vu (il faut 18 gestes).
- Images lues : `planche/affuter_*.png`. Corrigé en route : médaillon sans clic (taille nulle), étincelles qui clignotaient puis se groupaient.
- Golden `bce813af…` INCHANGÉ (aucun Python) ; build vert, 0 avertissement ; LDC : `PieceInterieure` 259, `BancAffuter` ~157, le reste ≤ 125.
- **Pas vérifié** : la main humaine (souris réelle, 60 images/s), Alt+Tab, fenêtre redimensionnée en plein jeu.

### Écarts au kickoff
- **« Couverture × justesse × régularité » mesuré par passages** : un seul bon passage suffisait d'abord à finir en ~1 s.
- **Rythme de la meule** : tenir le clic suffit à tourner ; l'irrégularité vient du GLISSÉ (un coup trop vif freine la roue jusqu'à la caler), pas d'une
  manivelle à cadencer en plus de l'angle et du glissé.
- **Clic droit = abandon** aussi (comme les menus de la pièce).
- **Page en texte de l'Atelier** (avant qu'il soit bâti) : son bouton « Affûter » donnait `q` = 1 sans jouer ; remplacé par « cela se fait dans l'abri ».
- `world/PlacesAppentisFace.cs` (ancienne vue de face, débranchée) garde son affûtage direct : code mort, non touché.
- Une ligne d'aide en mots sous le médaillon : sans elle, rien ne dit qu'il faut tenir le clic. À juger (philo #6).

### À savoir pour ③
- **Le moteur dit « scie affûté » quel que soit `q`**, et `q` = 0 donne une lame à 0,6, qui n'est plus « émoussée » : la maladresse ne se lit que dans le
  médaillon. À trancher par Nico (mots du moteur selon `q` ?) ; pas touché ici (pas de moteur dans ce tronçon).
- Un Control ajouté à un arbre vivant doit passer par `SetAnchorsAndOffsetsPreset` : `SetAnchorsPreset` lui laisse une taille nulle et il ne reçoit aucun clic.
- Au banc la VM peint ~5 images/s [VM, charge 8-12] : bouger la souris à vitesse constante en suivant l'horloge, et la bouger encore juste avant la photo.
- Deux `capture_vm.sh` de front : donner un `CAPTURE_DISPLAY` à chacun, sinon le premier fini coupe l'autre.

### §F5 — affûter (Nico, en fin de série)
1. Abri : outil émoussé → « Affûter » → médaillon. Atelier : « à la pierre » et « à la meule ». Comprend-on quoi faire sans lire l'aide ?
2. L'angle se trouve-t-il à l'œil (biseau à plat, plus de jour dessous) ? Écart sensible entre greffoir (couché) et hache (dressée) ?
3. Allure : trop facile, trop dur ? La lame sursaute quand on va trop vite ; trop lent, rien ne s'éclaire.
4. Meule : tenir le clic, la roue se lance, étincelles ; un coup trop vif la cale, elle repart seule.
5. Durée d'une séance (viser 6 à 10 s) ; envie de recommencer ou corvée ?
6. Échap et clic droit : la lame est reposée, la Vigueur intacte, la pièce encore ouverte ; un second Échap ferme la pièce.
7. Après plusieurs affûtages, la fenêtre s'élargit-elle de façon sensible ? À 18 gestes d'entretien, « — geste sûr » apparaît.
8. Alt+Tab en plein geste : la lame se relève, on reprend.

## REPRISE
①② faits. Lancer ③ (`03_emmancher.md`) : lire « Cadre commun — mode d'emploi » et « À savoir pour ③ » du §②, et les clés de pont du §①.
