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
| ③ | `03_emmancher.md` — étau, plane, maillet, cheville | **FAIT côté code** (2026-12-21, golden intact, build vert, F5 attendu, non commité) |
| ④ | `04_gratter_huiler.md` — brosse + pinceau | **FAIT côté code** (2026-12-21, golden intact, build vert, F5 attendu, non commité) |
| ⑤ | `05_panier_tuteur.md` — tresser ; choisir, ébrancher, appointer ; clôture §F5 de la série D185 | **FAIT côté code** (2026-12-21, golden intact, build vert, F5 attendu, non commité) |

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
- **Mots du moteur après l'affûtage — TRANCHÉ par Nico (2026-12-21)** : ils suivent la lame OBTENUE (`outils_usure.mots_fil`) : ≥ 0,92 « affûté » ·
  ≥ 0,76 « affûté, le fil accroche encore un peu » · en dessous « repassé, mais le fil accroche encore » [seuils placeholders F5]. Effet inchangé.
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

## §③ — fait côté code (2026-12-21)
**Fichiers neufs** (dans `world/`) : `EmmanchageGeste.cs` (enchaîne les temps, pèse `q`), une mesure pure par temps `SerrageGeste.cs`, `PlaneGeste.cs`,
`MailletGeste.cs`, `ChevilleGeste.cs` ; `MiniJeuEmmancher.cs` (souris) et `.Dessin.cs` (quatre scènes) ; `WorldView.BancEmmancher.cs` (banc).
`MiniJeux.Emmancher` : une ligne par fagot du sous-menu « Emmancher avec… », et son geste sûr. `SimBridge.Construire` a `sur`.
**Cadre commun touché** : `Aide` est relue à chaque image (elle change à chaque temps) ; après Alt+Tab le geste ATTEND que la souris revienne (sinon
lâcher vaudrait frapper) ; le fond du médaillon est `ToileMiniJeu.Medaillon` (sorti de l'affûtage, dessin inchangé).

### Emmancher
**`q` = 0,20 × étau + 0,35 × plane + 0,30 × maillet + 0,15 × cheville.** Justesse commune : 1 jusqu'à mi-fenêtre, 0,5 au bord, 0 à une fenêtre et demie.
| Temps | Main | Mesure | Se lit |
|---|---|---|---|
| étau | clic tenu, tourner la poignée ; lâcher 0,6 s = fini | tours : contact 1,5, cible 2,0 ± 0,25 | manche qui ballotte / droit / aplati et fendu |
| plane | clic tenu, glisser vers la pointe ; revenir relâché | façonnage moyen × régularité (à rebours ou hors allure = mauvais chemin, 80 % suffit) | bout qui s'affine, copeau, éclats |
| maillet | tenir lève, relâcher frappe | enfoncement × min(1, valeur moyenne des coups / 0,8) ; coup = force × (0,4 + 0,6 × rythme) | manche qui descend jusqu'au trait de crayon, ou ressaute |
| cheville | un clic | écart au trou ± 4 px d'art | cheville dans le trou ou à côté |

**Placeholders F5** (fenêtres × tolérance) : les poids et les fenêtres ci-dessus ; allure de plane 1,2 longueur/s × ou ÷ 2^tolérance, 3 passages par case,
fin forcée à 8 longueurs ; levée pleine en 0,8 s, cible 0,5 ± 0,22 ; rythme = rapport de deux intervalles, ± 35 % ; 6 coups justes, 12 au plus,
rebond 0,05 ; clic de cheville ignoré au-delà de 20 px ; pause de 0,7 s entre deux temps, clic à relâcher puis reprendre.

### Vérifié
- Bancs `--interieur atelier` et `abri` : sortie 0, aucun ÉCHEC ; affûtage inchangé (mêmes `q` simulés, « scie affûté », « hache affûté »).
- **`q` simulé** (60 images/s), un seul temps raté à la fois : bon 1,00 · étau lâche ou écrasé 0,80 · plane trop lente ou trop vive 0,65 · plane tenue au
  retour 0,86 · maillet trop fort ou trop mou 0,70 · à contretemps 0,89 · cheville à côté 0,85. Maladroit partout 0,25. Même main gauche : neuve 0,02, exercée
  (tolérance 2,5) 0,96.
- **À la souris** (vrais événements) : bonne partie 1,00, maladroite 0,25, une commande chacune.
- **Échap et clic droit** à chacun des quatre temps : 0 commande, pièce ouverte et en pause.
- **Vrai moteur** : deux fagots coupés au saule du jardin, le SECOND choisi au menu ; « pioche emmanché à neuf », `q` = 0,888 → pièce 0,955 ; c'est bien
  ce fagot qui se vide, l'autre reste. Seul forçage : l'état « manche fatigué » lu par la vue, pour que le menu propose. Geste sûr refusé en mots.
- Images lues : `planche/emmancher_*.png`. Corrigé en route : manche lâche qui flottait, fil du bois dessiné hors de la pointe, vide sous l'établi.
- Golden `bce813af…` INCHANGÉ (aucun Python touché ici) ; build vert, 0 avertissement ; LDC : `BancEmmancher` 261, `.Dessin` 168, le reste ≤ 86.
- **Pas vérifié** : la main humaine, Alt+Tab, le geste sûr acquis (18 gestes).

### Écarts au kickoff
- **« Trop fort » = levée trop haute** : un clic seul ne porte pas de force ; tenir lève le maillet, donc la force se voit avant le coup.
- **Sans étau ou sans fagot qui convienne, pas de mini-jeu** : l'appel part tout de suite et le moteur dit ce qui manque.
- **Moyenne pondérée** (kickoff) : rater un seul temps coûte peu (étau raté : `q` = 0,80 au plus). À sentir au F5.

### À savoir pour ④
- Deux fagots de même bois ont la MÊME phrase au pont (« fagot de saule, droit… ») : lignes de menu identiques, le bon `id` part mais Nico ne peut pas les
  distinguer. Non corrigé (mots du pont, hors tronçon).
- « Trop las » n'est dit qu'APRÈS le mini-jeu (affûter aussi) : le geste est joué pour rien. Non corrigé.
- `emmanché à neuf` est dit quel que soit `q` ; décision de Nico (2026-12-21) pour `affuter` : les mots suivent le résultat ; emmancher inchangé.
- `ToileMiniJeu.Medaillon(lampe, bas)` donne le fond. `SimBridge.Derouiller` / `Huiler` n'ont pas encore `sur`.
- `AvecMains` (banc) : y ajouter les actions neuves. `JouerSiJeu` : y ajouter le mini-jeu neuf, sinon `VerbesAtelierReels` reste devant un médaillon ouvert.
- Le banc de l'atelier dure ~10 min [VM, charge 8-10] : le lancer en arrière-plan.

### §F5 — emmancher (Nico, en fin de série)
1. Atelier, outil au manche fatigué ou cassé → « Emmancher avec… » → un fagot → médaillon. Chaque temps se comprend-il sans lire l'aide ?
2. Étau : sent-on quand lâcher ? Trop serré, voit-on le bois s'écraser ? Tourner à l'envers rattrape.
3. Plane : allure, et réflexe de relâcher pour revenir (sinon éclats). Le bout s'affine-t-il de façon plaisante ?
4. Maillet : trouve-t-on la bonne levée en deux ou trois coups ? Le rebond est-il clair ? La cadence se tient-elle ?
5. Cheville : trop facile ? Un coup de maillet de trop ne doit pas la planter.
6. Durée : ~14 s pour un bon geste [simulé, pas joué à la main] ; trop long pour un geste répété ?
7. Échap et clic droit à chaque temps : rien de dépensé, pièce ouverte. Alt+Tab maillet levé : il attend la souris (il frappera au retour).

## §④ — fait côté code (2026-12-21)
**Fichiers neufs** : mesures pures `world/BrossageGeste.cs`, `world/HuilageGeste.cs`, `world/PlaquesRouille.cs` (où est la rouille) ; dessin et souris
`world/MiniJeuDerouiller.cs`, `world/MiniJeuHuiler.cs` ; `visuals/FormesOutils.cs` (silhouette à plat des 11 outils à métal) ; `world/WorldView.BancEntretien.cs`.
`ToileMiniJeu.Etabli(lampe)` = second fond, l'établi vu de dessus. `SimBridge.Derouiller` / `Huiler` ont `sur`. `MiniJeux.Derouiller` / `Huiler` au menu.

### Dérouiller — `q` = min(1, part effacée / 0,95) × min(1, part du chemin à bonne allure / 0,8)
- Plaques semées par le hash du NOM de l'outil (FNV-1a), sur la part `1 − metal` de sa surface (bornée à 0,2-0,9) ; `metal` = `pieces.metal` du pont.
- La brosse n'use que dans sa fenêtre d'allure, et d'autant plus que le trait est long depuis le dernier demi-tour. Le chemin fait hors du métal ne compte pas.
- **Fin** : 95 % effacés (les miettes tombent), ou 3 fois le chemin utile. Se lit : plaques qui pâlissent, grains qui volent, brosse qui saute, poussière au bord.
### Huiler — `q` = min(1, couverture / 0,96) × (1 − excès), excès ≤ 0,5
- Le pinceau rend de l'huile au TEMPS passé : trop vif = pâle, trop lent, arrêté ou repassé = trop. Aucune fenêtre de vitesse à part.
- Couverture = moyenne de min(1, dose / plein) ; excès = moyenne de (dose − limite) / limite, bornée à 0-1.
- **Fin** : 96 % couverts (le bois finit de boire), ou godet vide. Se lit : bois qui fonce, puis luit, coulures, godet qui baisse. Trois traits suffisent.

**Placeholders F5** : brosse de rayon 9 px d'art, 4 passages par plaque, allure 240 px/s × ou ÷ 2^tolérance, trait plein 26 px ÷ tolérance ; pinceau 10 × 10 px,
90 px/s pour une dose de 1, plein 0,6^tolérance, limite 1 / plein, godet = 2,5 doses par pixel de manche.

### Vérifié
- Bancs `--interieur atelier` et `abri` : sortie 0, aucun ÉCHEC ; affûter et emmancher donnent les mêmes `q` qu'au ③, « scie affûté », « hache affûté », « pioche
  emmanché à neuf ».
- **`q` simulé** (60 images/s) : brosse, bon geste 1,00 (six outils) · moitié gauche 0,72 · sur place 0,07 · trop vive ou trop lente 0 · trop vive, main exercée
  (tolérance 2,5) 1,00. Huile, bon geste 0,97 · traits qui se recouvrent 0,73 · trop lent 0,39 (main exercée 0,73) · milieu seulement 0,25 · sur place 0,06.
- **À la souris** (vrais événements) : bonne partie 1,00 et 1,00 ; moitié brossée 0,61, huile en trop 0,67 ; une commande chacune.
- **Échap et clic droit** en plein geste, dans les deux jeux : 0 commande, pièce ouverte et en pause.
- **Vrai moteur** : arrosoir brossé à `q` = 0,816 → métal 0,698 à 0,821, la valeur attendue ; pioche huilée à 0,25 → « l'huile s'en va », à 1,00 → « huilé ». Geste
  sûr refusé en mots.
- Images lues : `planche/derouiller_*.png`, `planche/huiler_*.png`, plus les 11 outils en aperçu hors Godot. Corrigé en route : bois huilé trop proche du
  bois sec en haut et en bas ; tache de rouille ou coin pâle encore visible à la fin d'un geste parfait.
- Golden `bce813af…` INCHANGÉ (aucun Python) ; build vert, 0 avertissement ; LDC : `BancEntretien` 184, le reste ≤ 92.
- **Pas vérifié** : la main humaine, Alt+Tab, le geste sûr acquis (18 gestes). Vu, non corrigé : avant le premier mouvement de souris, la brosse est dessinée
  dans le coin haut gauche (cadre commun).

### Écarts au kickoff
- **`pieces.metal` est noté « DEBUG seulement, jamais en HUD » au pont** : lu ici pour la DENSITÉ de la rouille dessinée, jamais montré en chiffre. À valider ;
  sinon, un mot de plus dans `etat` (moteur).
- **Couverture et excès par pixel**, et pas « le long » seulement : sur une seule ligne, un trait d'une seconde finissait le jeu.
- Les pièces cuites de l'atelier ne font que quelques pixels : les outils à plat sont redessinés en formes simples.
- Kickoff suffisant : rien d'autre à signaler.

### À savoir pour ⑤
- « Trop rongé » (métal sous 0,25, seuil du moteur) n'est dit qu'APRÈS le brossage, comme « trop las » : joué pour rien. La vue ne connaît pas le seuil. Non corrigé.
- « arrosoir dérouillé » et « manche huilé » sont dits quel que soit `q` (décision de Nico du ② : les mots suivent le résultat, pour affûter seulement).
- Un manche déjà huilé est dessiné sec, et le menu propose toujours de l'huiler.
- Banc : `OuvrirJeu<T>` ouvre n'importe quel mini-jeu ; `JouerEntretien` joue un balayage de zone ; ajouter `panier` et `tuteurs` à `AvecMains`, le jeu neuf à
  `JouerSiJeu`. Dans une zone surtout hors du métal, la séance de brosse ne finit pas : choisir la zone en conséquence.
- Aperçu rapide sans Godot : les classes `*Geste`, `PlaquesRouille` et `FormesOutils` compilent dans un petit projet console qui référence `GodotSharp.dll`.
- `GestesEtabli.Etabli(appentis)` ne reçoit toujours pas le bloc joueur : le lui passer (tolérance, geste sûr). `Geste(…)` ne sert plus qu'au panier et aux tuteurs.

### §F5 — dérouiller et huiler (Nico, en fin de série)
1. Atelier, outil rouillé et brosse présente → « Dérouiller » : reconnaît-on l'outil ? La rouille semble-t-elle suivre son état ?
2. Allure de la brosse : trouve-t-on le long va-et-vient sans lire l'aide ? Petits coups sur place : voit-on qu'ils n'usent presque rien ?
3. Le manche de la brosse cache-t-il le travail ? La poussière au bord se remarque-t-elle ?
4. Durée : 4 à 12 s selon l'outil [simulé, pas joué à la main] ; l'arrosoir est le plus long.
5. « Huiler le manche » : trois traits se tiennent-ils à la souris ? Coulures et reflet assez clairs ? Un trait vif puis un second marche aussi : voulu ?
6. Fin automatique (métal net, manche couvert) : trop brusque ?
7. Échap, clic droit, Alt+Tab en plein geste : rien de dépensé, pièce ouverte.

## §⑤ — fait côté code (2026-12-21)
**Fichiers neufs** (dans `world/`) : mesures pures `TressageGeste.cs`, `EbranchageGeste.cs`, `PointeGeste.cs`, `TuteurGeste.cs` (enchaîne et pèse) ; dessin et
souris `MiniJeuPanier.cs`, `MiniJeuTuteurs.cs` et `.Dessin.cs` ; bancs `WorldView.BancConstruire.cs`, `WorldView.BancConstruireReel.cs`.
`MiniJeux.Panier` / `Tuteurs` au menu ; `GestesEtabli.Etabli` reçoit le bloc joueur ; `PlacesAbri` dit le soin du panier et des tuteurs (clés
`paniers_qualite`, `tuteurs_qualite` du pont, jusque-là lues par personne).

### Tresser — `q` = mailles justes / 18
- Neuf montants (impair : l'alternance s'inverse seule à chaque tour), deux tours à faire, trois déjà faits qui montrent le motif. La main prend le bout du brin
  et tourne ; clic tenu = dessus, relâché = dessous.
- Une maille est juste si le brin est du bon côté en croisant le montant, à la fenêtre près. Plus d'un changement dans la fenêtre = fausse (sinon cliquer en
  rafale ferait un panier parfait). Fausse, elle bâille hors du rang.
### Tailler des tuteurs — `q` = 0,60 × ébranchage + 0,40 × pointe
| Temps | Main | Mesure | Se lit |
|---|---|---|---|
| ébrancher | un clic par ramille (5 à 7, du hash de l'id du fagot) | hauteur de coupe : cible 1 px au-dessus de l'écorce, ± 4 px ; moyenne | rond clair au ras, chicot, ou écorce entamée |
| appointer | 6 coups : clic tenu, glisser vers le bout, relâcher | angle avec la branche : 25° ± 12° ; à rebours = 0 ; moyenne | pointe fine, camuse ou en éclisse ; entailles |

Justesse commune du §③ (1 jusqu'à mi-fenêtre, 0,5 au bord, 0 à une fenêtre et demie). **Placeholders F5** (fenêtres × tolérance) : poids et fenêtres
ci-dessus ; panier ± 0,14 pas de montant (plafond 0,45) ; coup de serpe d'au moins 22 px d'art ; pause de 0,7 s entre les deux temps.

### Vérifié
- Bancs `--interieur atelier` et `abri` : sortie 0, aucun ÉCHEC. Affûter, emmancher, dérouiller et huiler rejoués : verdicts tous verts, « scie affûté »,
  « hache affûté », « pioche emmanché à neuf » (`q` = 0,888), métal de l'arrosoir rendu à la valeur attendue.
- **`q` simulé** (60 images/s), panier : bon 1,00 · une maille fausse sur trois 0,67 · jamais levé 0,50 · clic en rafale 0 · un peu en retard 1,00 · franchement en
  retard 0 (main exercée, tolérance 2,5 : 1,00). Tuteur : bon 1,00 · chicots 0,40 · écorce blessée 0,40 · coupe au bord 0,70 · pointe camuse, en éclisse ou à rebours
  0,60 · raté partout 0. Même main gauche : tolérance 1 → 0,15, tolérance 2,5 → 0,93.
- **À la souris** (vrais événements) : bonnes parties 1,00 et 1,00 ; mailles fausses 0,67 ; chicots et pointe camuse 0 ; une commande chacune.
- **Échap et clic droit** en plein geste (panier, et chacun des deux temps du tuteur) : 0 commande, pièce ouverte et en pause.
- **Vrai moteur, bloc joueur vrai** : osier coupé au saule, lettre de Gaston venue avec les semaines ; panier à 0,67 → « un peu lâche », à 1,00 → « serré ». Deux
  fagots coupés (charme, noisetier), le second choisi : « une botte de tuteurs appointés », 0,70 → « à peu près droits », c'est bien lui qui se vide. Ensuite « tu as
  déjà des tuteurs » sans mini-jeu. Bulles de l'abri justes. Geste sûr refusé en mots.
- Images lues : `planche/panier_*.png`, `planche/tuteur_*.png`. Corrigé en route : montants trop proches de l'osier, le dessus-dessous ne se lisait pas.
- Golden `bce813af…` INCHANGÉ (aucun Python) ; build vert, 0 avertissement ; LDC : `BancConstruire` 181, `MiniJeuTuteurs.Dessin` 160, le reste ≤ 110. Aucun
  fichier de la série au-dessus de 300. Seul fichier du dépôt au-dessus de 400 : `data/code/tests/test_croissance.py` (424, dette D97, d'avant la série).
- **Pas vérifié** : la main humaine, Alt+Tab, le geste sûr acquis, un fagot « fin comme un brin » dans Godot (vu en aperçu seulement).

### Écarts au kickoff
- **Pas de plafond de `q` pour une branche tordue ou trop fine** : le moteur écarte déjà les tordues ; il n'a pas de minimum de grosseur, et le pont ne la dit
  qu'en mots. La vue la dessine plus fine, sans la juger ([D190](../../../../DETTE.md) i).
- **Refus déjà connus dits sans jouer** (pas d'osier, pas de fagot, tuteurs déjà taillés). Le savoir de vannerie, lui, n'est pas au bloc joueur : sans la lettre,
  on tresse puis le moteur refuse (D190 c).
- **« Au bon moment » = au croisement du montant**, à l'allure de la main : lentement, c'est facile. Ne jamais lever le brin donne 0,5.
- La branche tourne seule entre deux coups de serpe : on taille toujours du même côté (l'autre marche aussi).

## §F5 de la SÉRIE D185 (Nico) — les quatre sprints, numérotation continue
Remplace les §F5 séparés de `sprint_abri_jardin`, `sprint_perspective_interieurs`, `sprint_interieur_atelier` et des §②-④ ci-dessus (gardés comme détail).
Raccourci : Maj+F10 deux fois (lettre de Gaston, puis perches), poser l'atelier, laisser passer 3 semaines, commander au Magazine, une semaine, prendre le colis.

### A. L'abri au jardin
1. Au pignon opposé à l'appentis, distinct au premier regard (fermé, porte, toit noir à liteaux) ; teintes.
2. Corps de la maison raccourci des deux côtés : pignon, faîte, fenêtres cohérents aux 4 vues.
3. Ombres des plantes sur l'abri (plan à l'égout : décalage sur le pan ?).
4. Dehors, plus aucun outil devant l'abri ni sous l'avant-toit de l'atelier ; sous l'appentis, seulement la hache et le bois. Un outil posé au jardin se voit et
   se prend d'un clic.

### B. Accès, pause, sortie (les trois pièces)
5. Abri, appentis, atelier bâti : clic sur le bâtiment, puis onglet du hub → la même pièce. Aussi avec un outil en main.
6. Atelier en chantier : clic → page en texte, avec « Démonter ». Bâti : le survol l'allume ; son losange de survol, large, gêne-t-il ?
7. Jeu figé pièce ouverte, pause d'avant rendue (en planification ET en saison).
8. Fermer : Échap (le menu d'abord), clic droit hors objet, « ✕ ».
9. Grandes résolutions, fenêtre redimensionnée : grain entier, image centrée, clic juste (banc : 1920 × 1080 seul).

### C. Regard et dessin
10. Perspective : fuite au tiers droit, assez douce ? mur gauche bien visible ? outils assez grands ?
11. Toit « de théâtre » qui monte vers l'œil ; deux poteaux devant ; plancher à l'abri, terre battue à l'appentis.
12. Aucune ombre portée des objets sur murs, sol ou voisins (cuits à part) : gênant ?
13. Abri : bêche au manche cassé suspendue en l'air ; crochet du coupe-branches entre les deux bras ; voile roulé petit ; voile et tuteurs qui se touchent.
14. Appentis : hache plantée au billot, entaille visible une fois prise ; roue à rayons lisible ; gros bois mêlé qui mord le pied de la pile.
15. Atelier : l'établi à gauche est-il le premier objet qu'on voit ? « Un seul établi complet » (étau, pierre, huile dessus ; lime et brosse au mur ; meule et
    enclumette au sol) ? Tache de soleil sur le plateau, vitre sans dehors (voulu).
16. Atelier : lime et brosse lisibles dans l'ombre ; meule basse sous le fer de la hache ; enclumette qui mord un peu la meule ; manivelle lisible ?

### D. Outils et ressources
17. Chaque outil à sa place ; survol = nom + état ; chaque clic ouvre SON menu, y compris les minces (greffoir, sécateur, scie, lime, pierre). Tolérance de 6 px
    d'art : trop large, trop juste ?
18. Prendre → pièce fermée, outil en main, geste armé ; « les mains pleines » si l'inventaire est plein.
19. Silhouettes : outil ailleurs → ombre + « où » ; sur soi → « Ranger ici » ; jamais possédé → rien. Objets d'établi absents : place vide, sans silhouette.
20. Arrosoir ou pierre sur soi → établi → « Ranger ici : … ». Outil rangé à l'atelier : geste grisé « rangé » dans la palette, armer le geste le prend.
21. Abri, manche cassé : « Emmancher — cela se fait à l'atelier », grisé.
22. Étagère : pots, 1 à 3 paniers (décalés de 6 px), voile, tuteurs, pierre.
23. Appentis : pile de fagots (jusqu'à 1 m, le reste dit par la botte du haut), vert / sec ; osier ; bois mêlé ; feuilles ; bulles en mots. Hache : Prendre /
    Ranger ici ; broyeur : Prendre.
24. Marteau, maillet, vilebrequin, équerre, rabot, enclumette, lime : bulle seule.

### E. Magazine et objets d'établi
25. Avant l'atelier bâti : meule, étau, brosse, huile, enclumette, lime non proposés ; après : proposés, noms français.
26. Commander, une semaine, prendre le colis : l'objet est à sa place dans la pièce sans qu'on le range.

### F. Tous les mini-jeux
27. Comprend-on chaque geste SANS lire la ligne d'aide ? Faut-il la garder (philo #6) ?
28. Échap, puis clic droit, en plein geste : rien de dépensé, pièce ouverte ; un second Échap ferme la pièce.
29. Alt+Tab en plein geste : il attend la souris, on reprend (maillet levé : il frappe au retour).
30. Fenêtre redimensionnée pendant un jeu : médaillon centré, geste toujours juste.
31. Durées, bon geste [simulé, pas joué à la main] : affûter 6 à 10 s, emmancher ~14 s, dérouiller 4 à 12 s, tresser ~10 s, tuteur ~15 s. Plaisir ou corvée ?
32. **La main apprend** : après plusieurs affûtages, la fenêtre s'élargit-elle de façon sensible ? Un seul savoir pour les quatre entretiens : juste ?
33. **Geste sûr** : « … — geste sûr » apparaît après 18 gestes du savoir-faire (entretien ; vannerie ; taille, exercée aussi au jardin) et réussit en un clic.
    **Succès jamais vu au banc, seulement le refus.**

### G. Affûter
34. Abri : outil émoussé → « Affûter ». Atelier : « à la pierre » si la pierre y est, « à la meule » si elle y est.
35. L'angle se trouve-t-il à l'œil (biseau à plat, plus de jour dessous) ? Écart sensible entre greffoir (couché) et hache (dressée) ?
36. Allure : la lame sursaute quand on va trop vite ; trop lent, rien ne s'éclaire. Trop facile, trop dur ?
37. Meule : tenir le clic, la roue se lance, étincelles ; un coup trop vif la cale, elle repart seule. Elle coûte moitié moins de Vigueur.
38. Juste emploi : serpe, sécateur, scie, greffoir, coupe-branches → pierre ; hache, bêche → meule. Mauvais choix : le message le dit, lame seulement correcte.
39. Mots selon le fil obtenu (« affûté », « le fil accroche encore un peu », « repassé, mais le fil accroche encore ») : bons seuils ?

### H. Emmancher
40. Manche fatigué ou cassé → « Emmancher avec… » → un fagot. Sans étau ou sans fagot droit : refus en mots, sans jeu, Vigueur intacte.
41. Étau : sent-on quand lâcher ? Trop serré, voit-on le bois s'écraser ? Tourner à l'envers rattrape.
42. Plane : allure, réflexe de relâcher pour revenir (sinon éclats) ; le bout s'affine-t-il de façon plaisante ?
43. Maillet : bonne levée trouvée en deux ou trois coups ? rebond clair ? cadence tenable ?
44. Cheville : trop facile ? Un coup de maillet de trop ne doit pas la planter.

### I. Dérouiller, huiler
45. Reconnaît-on l'outil ? La rouille semble-t-elle suivre son état ? (Sa densité lit `pieces.metal`, noté « debug » au pont : d'accord ?)
46. Brosse : trouve-t-on le long va-et-vient ? Petits coups sur place : voit-on qu'ils n'usent presque rien ? Le manche de la brosse cache-t-il le travail ?
47. Arrosoir trop rongé → refus en mots, mais après le jeu ([D190](../../../../DETTE.md)).
48. Huile : trois traits tenables à la souris ? coulures et reflet assez clairs ? Un trait vif puis un second marche aussi : voulu ?
49. Fin automatique (métal net, manche couvert) : trop brusque ?
50. Outil huilé laissé dehors : « l'huile s'en va », puis sans mention ; son manche pourrit moins vite.

### J. Tresser un panier
51. Sans osier : refus en mots, sans jeu. Avec osier mais avant la lettre de vannerie : on tresse, PUIS le moteur refuse ([D190](../../../../DETTE.md)).
52. Comprend-on qu'il faut prendre le bout du brin qui luit, puis tourner ? Dans le sens des aiguilles d'une montre seulement : gênant pour un gaucher ?
53. Tenir = dessus, relâcher = dessous : l'alternance se lit-elle sur les trois tours déjà faits ? La cadence devient-elle agréable ?
54. Clic un peu en retard accepté : trop indulgent, trop sévère ? Aller lentement rend le jeu facile : à corriger ?
55. Une maille lâche se voit-elle tout de suite ? Ne jamais lever le brin donne la moitié des mailles justes (« un peu lâche ») : acceptable ?
56. À l'abri, la bulle du panier dit son soin (« serré », « un peu lâche », « lâche »).

### K. Tailler des tuteurs (une seule botte par avatar)
57. « Tailler des tuteurs avec… » → le fagot. Une seconde fois : « tu as déjà des tuteurs », sans jeu.
58. Ébrancher : la lame montre-t-elle assez où elle coupera ? Au ras, chicot, écorce blessée : les trois se distinguent-ils ?
59. Appointer : trouve-t-on le geste en biais ? L'angle qui convient se devine-t-il à la forme de la pointe ?
60. Une seule branche jouée pour toute la botte, et une seule fois : la main n'y apprend rien. Voulu ?
61. À l'abri, la bulle des tuteurs dit leur soin (« nets et bien appointés », « à peu près droits », « mal ébranchés »).

### L. Démonter
62. « Démonter l'atelier… » → confirmation ; « Non, le garder » referme ; « Oui » ferme la pièce, le message passe au bandeau, les outils retournent à l'abri
    (hache : appentis).

**Calibrages à sentir (placeholders)** : coûts en Vigueur, part de rouille rendue, tenue de l'huile, prix au Magazine, toutes les fenêtres des mini-jeux.

## REPRISE
Sprint CLOS côté code (①→⑤), golden intact, build vert. **Série D185 finie côté code** : reste le F5 de Nico (§F5 ci-dessus, 62 points). Reliquats :
[D190](../../../../DETTE.md).
