# Sprint PERSPECTIVE DES INTÉRIEURS (D185) — carnet de conception

**Phase : A (challenge, dialogue avec Nico).** Rien de figé. Nom de sprint provisoire.
Source : [D185](../../../../DETTE.md) (retour Nico 2026-12-20 sur la planche de `sprint_interieur_appentis`).
Révise D166 I1 + §3/§5 de `docs/rendu/splatting/conception_interieurs_splats.md`. Bloque `sprint_interieur_atelier`.

## Constats vérifiés au code (2026-12-20)
- Cuisson actuelle : `tools/splat/recettes/interieur.js` photographie en ORTHO (lib/iso.js `ortho: true`),
  palier Z 2,66 (1 cm = 1,467 px d'art), cadre 480×270 px d'art = 327×184 cm ; chaque panneau a pour attache
  le centre du cadre ; outils cuits isolément (`interieur_outil.js`) et posés à leur place par la vue.
- Le moteur ink (`vendor/ink/cli/render.js`) sait la PERSPECTIVE : `ortho` faux, FOV 38° fixe, `lensScale`
  (focale réglable), yaw/pitch/target/dist. Pas de décentrement optique natif repéré → point de fuite décalé
  = œil décalé latéralement + toile plus large recadrée (à vérifier au tronçon cuisson).
- Conséquence de la perspective : un objet n'est plus « un sprite qu'on déplace » — il se cuit À SA PLACE avec
  la caméra unique (une place par objet le permet). Hit-test au pixel (`ToileInterieure`) réutilisable tel quel.
- Moteur : affûter = `sim/outils_usure.affuter` (lieu rangé, « une pierre suffit », pierre IMPLICITE, aucun objet).
  Aucun objet meule / étau / enclume / faux au moteur. Rouille : « le métal ne se répare pas ».
- Réutilisables (D166 ④) : `world/PieceInterieure.cs` (contrat `IContenuPiece`), `visuals/InterieurSplats.cs`,
  `visuals/ToileInterieure.cs`, `world/PlacesAppentis.cs` (à refaire), bulles/menus/silhouettes, `ranger(lieu)`.

## Décisions arrêtées (Nico, 2026-12-20)
- P1 **Œil d'un jardinier debout, ~170 cm** (on voit beaucoup de sol, un peu du dessous du toit). Pas d'accroupi.
- P2 **Point de fuite au tiers DROIT** → le mur GAUCHE est le plus visible ; **l'établi est à gauche**.
- P3 **Perspective douce** : le fond ≈ 75 % de la largeur de l'ouverture (lisible au grain 4 px).
- P4 **Un seul établi complet, à l'ATELIER** (construire, entretenir, réparer les outils). Pas d'établi à l'appentis.
- P5 **Trois lieux, trois rôles** (Nico) : APPENTIS = ressources (bois, osier, feuilles… stock) ;
  **ABRI DE JARDIN = NEUF, range les outils de jardin** ; ATELIER = construire / maintenir / réparer.
  → l'abri n'existe pas au moteur (D166 I3 le renvoyait « plus tard ») : il entre dans le périmètre.

- P6 **Abri de jardin sur l'AUTRE pignon**, présent dès le départ, modèle `sim/appentis_lieu.py` (pris sur
  l'emprise de la maison : aucun obstacle neuf lumière/vent). Bois d'un côté, outils de l'autre.
- P7 **Pierre à aiguiser à l'abri** (retouche rapide, comme aujourd'hui → début de partie et déclencheur de
  Gaston inchangés) ; entretien COMPLET à l'atelier (meule, emmancher, rouille). « On ajustera plus tard. »
- P8 **Objets d'établi acquis avec petite mécanique** (meule, étau, brosse, huile de lin ; enclumette/lime =
  bulle ; faux → dette) ET **chaque objet / chaque action d'atelier = un MINI-JEU** (Nico : « pas juste cliquer
  et c'est fini »). Actions concernées aujourd'hui : affûter (pierre, meule), emmancher, construire panier /
  tuteurs (`sim/atelier_construire.RECETTES` = manche, panier, tuteurs), dérouiller, huiler.

- P9 **L'adresse compte** : force, angle, justesse d'emploi des objets → QUALITÉ continue du résultat (le
  moteur la reçoit en paramètre, déterministe). Jamais de dégât par maladresse (reco acceptée).
- P10 **La main apprend** : tolérance qui s'élargit à la répétition, par action ; maîtrise haute « outils » →
  « geste sûr » en 1 clic.
- P11 **Mini-jeux validés** : affûter = faire GLISSER la lame sur la pierre en jouant l'ANGLE d'un geste de
  souris (cible 15°, Nico) ; meule idem ; emmancher (étau, plane, maillet, cheville) ; dérouiller = gratter ;
  huiler = pinceau ; panier = tresser dessus/dessous ; **tuteur = PAS de bûche : prendre une branche de bonne
  taille et ENLEVER LES PETITES BRANCHES** ; enclumette = bulle (faux → dette).

- P12 Commande : médaillon en coupe, x = glisser, y = angle, vitesse = force ; **angle cible PAR OUTIL**
  (≈15° greffoir/sécateur, 20-25° serpe/coupe-branches, 25-35° hache/bêche/pioche), découvert par la pratique.
- P13 **Juste emploi** : pierre fine = lames fines, meule = grosses lames ; mauvais choix = médiocre, sans dégât.
- P14 Tuteur : choisir une branche droite de bonne grosseur, ébrancher AU RAS (chicot / écorce blessée), puis
  **appointer la base** à la serpe. Ramilles tirées du hash de l'id du fagot.
- P15 **Pierre dans le kit de départ** (à l'abri) ; meule, étau, brosse, huile de lin, enclumette, lime
  **commandés au catalogue** (`sim/catalogue.commander`, registre `sim/outils.py`, provenance `catalogue`).

## Vérifié au code (lot 4)
- `sim/atelier_construire.RECETTES` = manche/panier/tuteurs ; panier → `paniers += 1` (capacité +1), tuteurs →
  marqueur `posseder_tuteurs` : AUCUNE usure/qualité aujourd'hui → la qualité y est portée et DITE (bulle) ;
  effet mécanique de la qualité panier/tuteur → dette (on n'invente pas de mécanique ici).
- Emmancher : `obj["pieces"]["manche"] = 1.0` → la qualité règlera ce manche neuf.
- `OUTILS_DEPART` = arrosoir, sécateur, bêche (posés AU JARDIN) ; la pierre sera rangée à l'abri d'office.

## Coût perf
Jeu : ~0 (pièce = jeu en pause, redessin au changement). Cuisson : décor + outils + stock À RECUIRE
(référence D166 : 64 + 17 min CPU [VM, n=1]) ; perspective = toile plus large → coût photo ∝ pixels.

## REPRISE
Lire CLAUDE.md + ce fichier + D185 (DETTE.md) + `docs/rendu/splatting/conception_interieurs_splats.md`.
Prochaine étape : réponses au lot 3, puis découper. Pressenti : ① abri moteur+jardin ; ② perspective appentis+abri ;
③ atelier+établi en perspective ; ④+ mini-jeux (moteur : qualité reçue en paramètre ; vue : un mini-jeu par action).
