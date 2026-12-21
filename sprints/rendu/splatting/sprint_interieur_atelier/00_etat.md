# Sprint INTÉRIEUR ATELIER (D185, 3ᵉ des 4 sprints — réécrit) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§3, §4, §5 effets de `q`).
Les kickoffs D166 (vue de face) sont gardés sous `supplante/`, sauf `01_cuisson_atelier.md` (racine, bandeau ⛔ : à ignorer). **Préalable : `sprint_perspective_interieurs` CLOS**
(caméra en perspective, ancres, tables de places). Suite : `sprints/joueur/gestes/sprint_minijeux_atelier/`.
Golden `bce813af…` **intact à tous les tronçons**. Absorbe D178 (b). Pas de DeepSeek. Jamais `test_epaisseur_500ans`.

## Décisions clés
- Atelier = construire / entretenir / réparer. **Un seul établi complet, à GAUCHE** (mur le plus visible),
  une place par objet, vide tant qu'il n'est pas possédé (pas de silhouette : on ne révèle pas le catalogue).
- Objets d'établi : pierre (kit de départ, à l'abri — se range aussi à l'atelier), **meule, étau, brosse, huile de
  lin** (petite mécanique), enclumette, lime (bulle) — commandés au catalogue du Magazine.
- Les actions reçoivent une **qualité `q ∈ [0,1]`** (défaut 1.0 = comportement d'avant) ; les mini-jeux qui la
  produisent sont le sprint suivant. Ici la vue envoie `q = 1`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_etabli.md` — objets d'établi, meule/étau/brosse/huile, paramètre `q`, pont | **FAIT** (2026-12-21, non commité) |
| ② | `02_cuisson_decor_atelier.md` — décor de l'atelier + établi à gauche, places | **FAIT** (2026-12-21, golden intact, pas de C#, non commité) |
| ③ | `03_cuisson_objets_etabli.md` — objets d'établi et outils à leur place | **FAIT** (2026-12-21, golden intact, pas de C#, non commité) |
| ④ | `04_vue_atelier.md` — pièce de l'atelier, menus, banc, §F5 | **FAIT côté code** (2026-12-21, golden intact, build vert, F5 attendu, non commité) |

## §① — fait (2026-12-21)
**Pour ④, clés de pont réelles (0.6.45)** ; toutes les commandes répondent comme `saisir_outil` (`result.applied/message/vigueur`, `snapshot`) :
- `affuter {outil, avec?: "pierre"|"meule", q?}` · `construire {recette, lot?, outil?, q?}` · `derouiller {outil, q?}` ·
  `huiler {outil, q?}`. `q` absente = 1 ; hors [0, 1] = bornée ; non numérique ou `null` = `ok: false`.
- `player.etabli` = `{objets: {id: lieu}, angles_deg: {outil: degrés}, emploi: {outil: "fin"|"gros"}}`. Ids possibles d'`objets` :
  `pierre, meule, etau, brosse, huile_lin, enclumette, lime` (seuls les possédés ; dessiner ceux dont le lieu est `atelier`).
- `player.outils` les liste AUSSI (sans geste, `pieces` {}) ; `player.outils[*].huile` = « huilé » | « l'huile s'en va » | null,
  séparé de `etat` (dont les mots n'ont pas changé).
- `player.appentis.paniers_qualite` = [« serré » | « un peu lâche » | « lâche »] (paniers tressés, dans l'ordre) ;
  `tuteurs_qualite` = « nets et bien appointés » | « à peu près droits » | « mal ébranchés » | null.

**Moteur** : `sim/etabli.py` (neuf : `derouiller`, `huiler`, `ANGLES_DEG`) ; `outils_usure.py` (`affuter(avec, q)`, `EMPLOI`, `effet_q`,
huile dans `tick_usure_outils`) ; `atelier_construire.py` (étau, `q`) ; `outils.py` (6 objets, clé neuve `rangement`) ;
`catalogue.py` (offre et livraison à l'Atelier) ; 6 fiches dans `outil_corpus`. Pont : `tools/simserver/etabli_pont.py` (neuf).
**Placeholders F5** : `effet_q` = 0,6 + 0,4 q (lame et manche) ; mauvais emploi × 0,7 ; meule = moitié de la Vigueur ; brossage = moitié du
métal perdu ; huile : pourriture − 60 %, − 0,1 de couche par semaine dehors.

**Vérifié** : golden `bce813af…` INCHANGÉ ; `tests/test_etabli.py` (neuf) 52/52 ; suites outils, atelier, catalogue, encyclopédie, quêtes
vertes ; `test_sim_server` 414/414 ; `dotnet build` vert. Adaptés : `test_atelier_batiment` (étau), `test_acquisition_outils` (`rangement`), versions.

### Décisions / écarts au kickoff
- **« q = 1 ⇒ identique à avant » ne vaut que pour le juste emploi** : hache et bêche à la pierre plafonnent à 0,7 (au-dessus du
  seuil « émoussé » 0,6), le message le dit. Monde sans abri (bancs) : inchangé.
- Serpe, coupe-branches, scie = `fin` (pierre) : fil mince, et la fiche de la pierre nommait déjà la serpe.
- **Pioche absente** des tables d'angle et d'emploi : elle n'a pas de pièce `lame` au registre, rien à affûter.
- Angle = UNE cible par outil, milieu des fourchettes de la conception (15 ; 22,5 ; 30) ; la tolérance est au sprint des mini-jeux.
- **`requiert` ne convenait pas** (sa grammaire lit des marqueurs définitifs, l'Atelier se démonte) → clé `rangement: "atelier"`, qui
  dit à la fois « offert si l'Atelier est bâti » et « livré là ». Démonté pendant le trajet → à l'abri.
- Le kickoff supposait les objets de pose livrés à l'Atelier : pots, voile et composteur vont en fait à l'**abri** (inchangé).
- **Étau exigé en monde de jeu seulement** (même porte que « à l'atelier »). Un manche refait repart sans huile.
- Huiler ne fait jamais baisser la couche (« jamais de dégât ») ; refus sans dépense : métal intact, manche cassé.
- LDC : `serialize.py` 362 (🟡, +2, pré-existant) ; tout le reste ≤ 265.

### À savoir pour ④
- Noms à ajouter à `WorldView.NomObjet` : `etau` → étau, `brosse` → brosse métallique, `huile_lin` → huile de lin. D'ici là le magazine
  affiche « etau » et « huile lin » (pas de C# touché ici).
- L'`AtelierPanel` actuel n'offre Affûter et Emmancher qu'aux outils rangés à l'abri ou à l'appentis : or le moteur n'emmanche qu'à
  l'Atelier (déjà vrai avant ce tronçon). **Emmancher depuis la vue attend donc ④.**
- Toujours non tranchés (D185) : place du broyeur ; hache rangée à l'appentis, où elle ne s'affûte pas (il faut la porter à l'abri).
- `tests/bancs/test_acces_gestes` : 64/65, échec PRÉ-EXISTANT (la pierre est offerte au catalogue dans un monde sans outils-objets).

## §② — fait (2026-12-21)
- **Famille** `interieur_atelier` (`assets/splats/interieur/`), plein cadre, `notes.ancre_px` = [240, 135] pour toutes les poses. Poses dans l'ordre :
  mur → gauche → fenetre → droite → toit → sol → panneau → outils → ratelier → planche_atelier → **marteau, maillet, vilebrequin, equerre,
  rabot** → etabli → (objets) → `cadre`. Les cinq outils d'atelier ont chacun leur pose (`notes.decor_a_bulle`) : bulle seule.
- **Couches** : `bois, plancher, meuble, metal, bout` + trois NEUVES `acier` (#8e969e), `vitre` (#9cc0cc), `jour` (#e8c880), témoins de la planche.
- **Places** (`notes.places_cm` / `places_px`), source unique `PLACES` de `recettes/interieur_atelier.js` ; clés = ids du moteur :
  | Où | Places [x, y, z] cm |
  |---|---|
  | plateau (y 84) | etau (-91, 84, 21) · pierre (-122, 84, 24) · huile_lin (-137, 84, 50) |
  | panneau mural, chevilles | brosse (-138, 152, 30) · lime (-138, 152, 66) |
  | sol, près de l'établi | meule (-48, 0, 40) · enclumette (-6, 0, 112) |
  | crochets (y 122, z 8) | hache -62 · coupe_branches -35 · scie -15 · serpe 2 · secateur 18 · greffoir 31 |
  | râtelier (y 0, z 12) / sol | pioche 50 · beche 84 · grelinette 121 (comme l'abri) / arrosoir (30, 0, 24) |
- **Plan de travail** libre : `notes.plan_de_travail` (x -142 à -84, z 66 à 138, y 84 ; `coins_px` : ~100 × 17 px d'art, très rasant).
- **Lumière** : même soleil que les autres pièces (il vient de la gauche et de l'avant), donc fenêtre à gauche, vers l'avant ; la tache de soleil est
  calculée carreau par carreau et tombe sur le plan de travail. Vitre opaque et claire : pas de dehors (D179).
- **Temps** : 17 prises, **10,3 min CPU** [VM, n=1, charge 2-3], ~4 min réelles à 11 de front [VM, n=1] ; mur 3,8 min, toit 2,8 min, autres < 45 s
  (porte 30 min tenue). **Poids** : PNG 50 298 o + JSON 21 797 o.
- **Vérifié** : golden `bce813af…` ; aucune recette partagée touchée ; `abri_decor.png` refaite = identique à l'octet. LDC ≤ 92.
- **Planche** `planche/atelier_decor.png` (`node tools/splat/controle_perspective.js interieur_atelier SORTIE.png`) : pièce, puis places (croix),
  boîtes des objets d'établi (vert), plan de travail (magenta). Lue ; corrigé : têtes du maillet, de l'équerre et du rabot fondues dans la planche
  (→ `bout`), croisée invisible dans la tache (ombre des bois épaissie à 2,8 cm).

### Écarts et choix à juger
- **Tout ne tient pas SUR l'établi** : le plateau ne fait que ~29 px de haut à l'écran. Meule sur bâti et enclumette (billot) sont au sol à côté,
  lime et brosse au panneau mural. L'œil étant à droite, un objet haut à l'avant cacherait le plan de travail : l'étau est au FOND.
- Outils d'atelier au-dessus du râtelier (de face, lisibles), pas au-dessus de l'établi (mur trop fuyant).
- **Crochet pour la hache** : le moteur accepte de l'y ranger (`RANGES`) et la meule l'affûte. **Broyeur** : le moteur l'accepte aussi à l'atelier,
  aucune place cuite (question déjà ouverte au §①).
- Mur gauche dans l'ombre (soleil de face) : la lime et la brosse s'y détacheront par leur métal seul. À vérifier au ③.
- Aucune ombre d'un panneau sur l'autre (cuits à part) : l'établi n'assombrit ni le sol ni le mur.

### Pour ③
- `notes.encombrements_cm` = boîte maximale de chaque objet d'établi [x0, x1, y0, y1, z0, z1] autour de sa place. Aucune ne se recouvre à l'écran, sauf
  l'enclumette qui mord de ~9 px d'art le bas droit de la meule : l'affiner, ou garder le bâti de la meule plus étroit que sa boîte.
- **Le billot de l'enclumette fait partie de l'objet** (rien au sol tant qu'elle n'est pas possédée).
- Outils : `require('./interieur_outil')(nom, { nom: 'atelier', places: PLACES })`. La **hache** pend ici : la fabrique la forcerait en `fichee`
  (`FACE_EN_PLACE`, vaut pour toute pièce) → rendre ce réglage propre à l'appentis, orientation `pendu`, ancre ≈ [38, 1.9, 0] ; prouver l'appentis
  identique à l'octet. Écarts entre outils pendus et bec de l'arrosoir près de l'enclumette : calculés, pas encore vus.
- Empilement conseillé : brosse, lime, pierre, étau, huile, outils pendus, râtelier, arrosoir, meule, enclumette, puis `cadre`.
### Pour ④
- Ajouter `acier`, `vitre`, `jour` à `PlacesPiece.CDecor`. Poser les cinq outils d'atelier avec un id (bulle) et non par `Decor` (id -1).
- « Établi → Construire » : la pose `etabli` est la surface cliquable ; les objets se posent après elle, donc gagnent le clic.

## §③ — fait (2026-12-21)
- **Objets d'établi** : UNE famille `interieur_atelier_objets` (`assets/splats/interieur/`). `notes.poses_de` = id du moteur → ses poses, dans
  l'ordre où les empiler ; `notes.ancre_px` = dictionnaire **pose** → [x, y] (toutes les poses d'un objet ont la même ancre) :
  | Id | Poses | Ancre px |
  |---|---|---|
  | brosse · lime | `brosse` · `lime` | [97, 57] · [82, 58] |
  | pierre · huile_lin | `pierre` · `huile_lin` (pinceau compris) | [118, 135] · [90, 139] |
  | etau | `etau` (fixe) → `etau_machoire` (mâchoire mobile, coulisse, vis, barre) | [154, 134] |
  | meule | `meule_fond` → `meule_roue` → `meule_avant` → `meule_manivelle` | [199, 236] |
  | enclumette | `enclumette` (billot compris) | [238, 266] |
- **Pièces mobiles** : séparées, `notes.axes_px` donne l'axe de la roue [198, 197] et la vis de l'étau [163, 121]. La meule a quatre calques car la
  roue tourne entre deux flancs. Une SEULE phase cuite : faire tourner la manivelle demandera des poses de plus (sprint des mini-jeux).
- **Couches** des objets : `bois, metal, pierre, acier, bout, ecorce, pot, huile` (huit : le maximum de la cuisson).
- **Outils** : `interieur_atelier_outil_<nom>` (hache, coupe_branches, scie, serpe, secateur, greffoir, pioche, beche, grelinette, arrosoir) ; mêmes
  poses, couches et `notes.ancre_px` [x, y] qu'à l'abri. Comme à l'abri : pas de `manche` au sécateur ni à l'arrosoir, `tete` seule à la pioche, à la grelinette et à l'arrosoir.
- **Empilement** : décor → brosse, lime, pierre, étau, huile → hache, coupe-branches, scie, serpe, sécateur, greffoir → pioche, bêche, grelinette →
  arrosoir → meule → enclumette → `cadre`.
- **Silhouettes** : outils de jardin seulement (hache et pioche lues sur la planche) ; objets d'établi absents = rien.
- **Hache** : `FACE_EN_PLACE` de `recettes/interieur_outil.js` est maintenant PAR PIÈCE (`appentis` : fichée ; `atelier` : pendue, fer en bas, ancre
  [37 ; 1,9 ; 0]). Preuve : les 24 familles qui passent par cette fabrique ou par l'abri (11 abri, 2 appentis, 11 ortho) recuites = **48 fichiers
  sur 48 identiques à l'octet**. Seul fichier partagé touché.
- **Temps** : 11 familles = 2,7 min CPU, 26 s réelles à 12 de front [VM, n=1, charge 3]. **Poids** : PNG 8 456 o + JSON 36 423 o. LDC ≤ 78.
- **Planche** `planche/atelier_objets.png` (`node tools/splat/controle_perspective_etabli.js SORTIE.png`) : plein, mêlé, vide. Lue. Corrigé : manivelle
  illisible (sa poignée, plus près de l'œil, cachait le bras) → tournée à gauche.
- **Vérifié** : golden `bce813af…`. Chevauchements comptés pixel à pixel, tous objets présents : UN seul, enclumette sur meule, 9 px d'art.

### Écarts au §②
- **Meule plus basse que sa boîte** (haut de roue à 49 cm au lieu de 62) : à 62 elle cachait tout le fer de la hache pendue derrière. Deux px d'art
  les séparent. `notes.encombrements_cm` du décor garde l'ancien maximum (non recuit).
- La pierre de l'abri ne se transposait pas (autre place) : recuite, même forme.
- Lime et brosse se détachent bien du mur sombre ; la brosse déborde un peu sur le mur du fond.

### Pour ④
- **Rampes** : ni `CDecor` ni `CStock` ne conviennent telles quelles (`bois` de la meule = teinte `meuble`). Prendre un dictionnaire propre aux
  objets d'établi, valeurs `OBJET` de `controle_perspective_etabli.js` : bois #6a4c30, metal #4a4e54, pierre #8a8c90, acier #8e969e, bout #c8a878,
  ecorce #5a4836, pot #b0603a, huile #c8902c.
- Poser toutes les poses de `poses_de[id]` avec le MÊME numéro d'objet (une bulle, un clic).
- Cibles étroites : greffoir 3 px d'art de large, lime 6, scie 6 : tolérance de clic de l'abri nécessaire.
- **Broyeur** : rien de cuit, sa place à l'atelier reste à trancher par Nico ; d'ici là un broyeur rangé ici passe par `PlacesPiece.Signaler`.

## §④ — fait côté code (2026-12-21)
- **Table** `world/PlacesAtelier.cs` ; **verbes** `world/GestesEtabli.cs`. Point d'entrée unique des mini-jeux : `GestesEtabli.Jouer(q => …)`,
  aujourd'hui `q = 1`. ⚠ `Choix.Appel` est synchrone : un mini-jeu dure, le sprint suivant devra rappeler la pièce à la fin du jeu. « Affûter »
  de l'abri ne passe pas encore par `Jouer` (abri laissé tel quel ; il envoie `q = 1`).
- **Menus** : outil → Prendre · Affûter à la pierre / à la meule (une ligne par objet présent) · Dérouiller · Huiler le manche · Emmancher avec…
  (sous-menu des fagots) ; silhouette → Ranger ici ; établi → panier · tuteurs avec… · Ranger ici : X · Démonter l'atelier… (confirmation).
- **Pièce générique** : `Choix.Suite` = second menu. `ToileInterieure.Fonds` : l'établi ne gagne le clic que si aucun objet n'est à 6 px d'art
  (sinon la pierre, haute de 3 px, serait presque impossible à viser).
- **Accès** : bâti → clic sur le bâtiment et onglet ouvrent la pièce ; chantier ou rien → page en texte (`AtelierPanel` gardé). Le bâtiment s'allume
  au survol, comme l'abri. Plus d'outil couché dehors (`OutilsRangesDehors`). D178 (b) fermée.
- **Pont** (vue) : `SimBridge.Affuter(outil, avec, q)`, `Construire(…, q)`, `Derouiller`, `Huiler`. Aucun changement Python.
- **Trouvé en route, corrigé** : un outil rangé à l'atelier n'était ni grisé « rangé » dans la palette, ni pris en armant son geste.
- **Banc** `tools/capture_vm.sh -b full --interieur atelier` (`WorldView.BancPieceAtelier.cs`), ~3 min [VM, n=1, trois bancs de front] : 23/23 et 20/20
  objets répondent, autant à côté d'eux ; 4 accès ; 10/10 outils pris puis rangés ; affûter, dérouiller, huiler acceptés par le vrai moteur ;
  pierre rangée par l'établi ; démontage. **Emmancher, panier, tuteurs : seul le REFUS en mots est vu au banc** (pas de bois ni de savoir dans ce monde).
- **Non-régression** : bancs abri (14/14, 12/12, 12/12 outils) et appentis (9/9, 5/5, 2/2) verts ; leurs 14 images de pièce sont identiques à l'octet
  à celles du sprint précédent (seules les vues dehors, vivantes, diffèrent ; relues).
- Golden `bce813af…` INCHANGÉ ; build vert, 0 avertissement ; LDC : `PlacesAtelier` 80, `GestesEtabli` 60, `PieceInterieure` 238.
- **Images lues** : `planche/piece_atelier_{vide,plein,plein_bulle,mele,mele_bulle,mele_menu,mele_etabli,demonter,dehors}.png`.

### Écarts au kickoff
- **Emmancher reste au menu sans étau ni fagot** : l'appel part et le moteur refuse en mots, sans dépense (« il te faudrait un étau… »). Masquer la
  ligne aurait laissé un manche cassé sans explication. Proposé aussi pour un manche fatigué (comme `AtelierPanel`).
- **« Ranger ici : X » sur l'établi** pour ce qui n'a pas de silhouette (arrosoir, pierre, objets d'établi) : sans cela l'arrosoir ne pouvait pas
  entrer à l'atelier, donc pas être dérouillé.
- **Objets d'établi = bulle seule**, sauf la pierre (Prendre) : pris puis rangés depuis l'inventaire, ils iraient à l'abri, où rien ne les montre.

### À trancher par Nico
- (a) **Broyeur** : toujours aucune place à l'atelier ; rangé ici, il est invisible (une ligne au journal, `PlacesPiece.Signaler`).
- (b) **Démonter** : le moteur renvoie étau, meule… à l'ABRI, où ils n'ont pas de place. On ne peut les reprendre que par la page en texte, AVANT que le
  nouvel atelier soit bâti ; après, ils sont inaccessibles. Pistes : le moteur les ramène à la fin du chantier, ou l'établi propose de les rapporter.
- (c) Le menu de l'inventaire dit « Ranger à l'Atelier » alors que le moteur range à l'abri (hache : appentis), depuis `sprint_abri_jardin`. Non touché.

## §F5 (Nico, en fin de série)
> Liste unique de la série D185, à jouer à la place de celle-ci : [`sprint_minijeux_atelier`](../../../joueur/gestes/sprint_minijeux_atelier/00_etat.md) §F5.
Raccourci : Maj+F10 deux fois (lettre de Gaston, puis perches), poser l'atelier, laisser passer 3 semaines ; commander ensuite au Magazine.

**Accès**
1. Atelier en chantier : clic sur le chantier → page en texte de l'onglet Atelier, avec « Démonter ».
2. Atelier bâti : le survol allume le bâtiment ; clic → la pièce plein écran. Onglet « Atelier » du hub → la même pièce. Aussi avec un outil en main.
3. Jeu figé pièce ouverte, pause d'avant rendue. Fermer : Échap (le menu d'abord), clic droit hors objet, « ✕ ».
4. Dehors : plus aucun outil couché sous l'avant-toit. Le losange de survol, large, ne gêne-t-il pas ?

**Magazine (①)**
5. Avant l'atelier bâti : meule, étau, brosse, huile, enclumette, lime non proposés. Après : proposés, avec leurs noms français (« étau », « brosse
   métallique », « huile de lin »).
6. Commander, attendre une semaine, prendre le colis : l'objet est à sa place dans la pièce, sans qu'on le range.

**Regard et dessin (②③)**
7. L'établi à gauche est-il le premier objet qu'on voit ? Tache de soleil de la fenêtre sur le plateau ; vitre claire sans dehors (voulu, D179).
8. Rien n'est possédé → crochets et plateau vides, sans silhouette d'objet d'établi.
9. Répartition : étau, pierre, huile SUR l'établi ; lime et brosse au mur ; meule et enclumette au sol. Est-ce assez « un seul établi complet » ?
10. Lime et brosse lisibles dans l'ombre du mur gauche ; la brosse déborde un peu sur le mur du fond.
11. Meule basse sous le fer de la hache ; enclumette qui mord un peu la meule ; manivelle lisible ?
12. Hache PENDUE ici, plantée dans le billot à l'appentis. Marteau, maillet, vilebrequin, équerre, rabot au-dessus du râtelier : bulle seule.
13. Aucune ombre portée d'un objet sur l'autre (cuits à part) : gênant ?

**Outils**
14. Chaque outil : survol = nom + état (+ « huilé » / « l'huile s'en va ») ; clic = SON menu, y compris greffoir, scie, lime et pierre (minces).
15. Prendre → pièce fermée, outil en main, geste armé. Silhouette d'un outil sur soi → « Ranger ici ».
16. Arrosoir ou pierre sur soi → clic sur l'établi → « Ranger ici : … ».
17. Outil rangé à l'atelier : son geste est grisé « rangé » dans la palette ; armer le geste le prend.

**Entretien** (message en bas à gauche, l'outil se redessine)
18. Lame émoussée : « Affûter à la pierre » si la pierre est ici, « à la meule » si elle y est. Serpe, sécateur, scie, greffoir, coupe-branches → pierre ;
    hache, bêche → meule. Mauvais choix : le message le dit, la lame est seulement correcte.
19. La meule coûte moitié moins de Vigueur que la pierre.
20. Outil rouillé + brosse → « Dérouiller » : une part de la rouille part ; arrosoir trop rongé → refus en mots.
21. Huile → « Huiler le manche » ; laissé dehors, l'outil devient « l'huile s'en va » puis sans mention, et son manche pourrit moins vite.
22. Manche cassé (bêche) : « Emmancher avec… » dans SON menu → choix du fagot → manche neuf. **À vérifier surtout : le succès n'a pas été vu au banc.**
    Sans étau, ou sans fagot droit : refus en mots, Vigueur intacte.

**Établi**
23. « Tresser un panier d'osier » : refus avant la lettre de vannerie ; ensuite, avec de l'osier, un panier de plus à l'abri. Succès non vu au banc.
24. « Tailler des tuteurs avec… » : choix du fagot, une botte à l'abri ; une seconde fois → « tu as déjà des tuteurs ». Succès non vu au banc.
25. « Démonter l'atelier… » → confirmation ; « Non, le garder » referme ; « Oui » ferme la pièce, le message passe au bandeau, les outils retournent à
    l'abri (hache : appentis).

**Non-régression**
26. Abri et appentis : comme avant (§F5 de `sprint_perspective_interieurs`).

**Calibrages à sentir (placeholders)** : coûts d'affûtage, de brossage et d'huilage ; part de rouille rendue ; tenue de l'huile ; prix au Magazine.

## REPRISE
Sprint CLOS côté code (①②③④), golden intact, build vert ; F5 en fin de série (§F5). Suivant : `/sprint-auto sprint_minijeux_atelier`
(`sprints/joueur/gestes/`) ; lire §④ (`GestesEtabli.Jouer`, `Choix.Appel` synchrone) et « Pour ④ » des §②-③ (plan de travail, axes de la meule et de l'étau).
