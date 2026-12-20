# Conception — ABRI DE JARDIN, PIÈCES EN PERSPECTIVE, ÉTABLI ET MINI-JEUX (D185)

FIGÉE le 2026-12-20 (`/conception D185`, arbitrages de Nico en quatre lots, P1-P15 au carnet
`sprints/rendu/splatting/sprint_perspective_interieurs/00_etat.md`). Source : [D185](../../../DETTE.md) — retour
de Nico sur la planche de `sprint_interieur_appentis` : la pièce est une élévation orthographique, sans profondeur ;
il manque l'établi de jardin complet.

**Révise** `docs/rendu/splatting/conception_interieurs_splats.md` (D166) : I1 « vue DE FACE » → vue en
**perspective** (§2 ici) ; §3 (contenu de l'appentis) → réparti entre appentis et **abri** (§1) ; §5 (atelier) →
§4-§5 ici ; §7 « pas d'outils d'atelier à mécanique » → **levé** pour six objets (§4). I2, I4, I5, I6 restent.

Golden `bce813af…` **intact partout** (tout est opt-in, mondes de jeu seulement).

## 1. Trois lieux, trois rôles (P4-P7)

| Lieu | Rôle | Contenu de la pièce |
|---|---|---|
| **Appentis** (pignon tiré au hash, existant `sim/appentis_lieu.py`) | **Ressources** | fagots, osier, bois mêlé, feuilles ; **billot + hache** (elle fend le bois) ; **broyeur** (près des branches qu'il broie) |
| **Abri de jardin** (NEUF, **l'autre pignon**, présent dès le départ) | **Outils de jardin** | mur à outils (crochets + silhouettes), râtelier des longs manches, arrosoir au sol, étagère (pots, paniers, voile, tuteurs), **pierre à aiguiser** |
| **Atelier** (bâti, `sim/atelier_batiment.py`) | **Construire, entretenir, réparer** | **un seul établi complet, à GAUCHE**, une place par objet ; outils d'atelier en décor ; râtelier |

- L'abri reprend le patron de l'appentis : rectangle pris **sur l'emprise de la maison** au pignon OPPOSÉ → aucun
  obstacle neuf pour la lumière ni le vent (coût tick nul).
- `ranger` sans lieu range à l'**abri** (nouveau défaut) ; `RANGES` = (abri, atelier) pour les OUTILS. L'appentis ne
  reçoit plus d'outil (sauf la hache, dont la place est le billot : `ranger(lieu="appentis")` reste admis pour elle
  seule — détail laissé au tronçon moteur, intention : la hache vit près du bois). Pas de migration de save < v1.0.
- **Affûter** : à l'abri avec la **pierre** (retouche, comme aujourd'hui → début de partie et déclencheur de la lettre
  de Gaston `premiere_casse` inchangés) ; à l'atelier avec pierre OU meule. « On ajustera plus tard » (Nico).

## 2. Le regard : une caméra en perspective (P1-P3)

- **Œil d'un jardinier debout, ~170 cm** ; on voit beaucoup de sol, un peu du dessous du toit.
- **Point de fuite au tiers DROIT** → le mur GAUCHE est le plus visible (c'est là qu'est l'établi de l'atelier).
- **Perspective douce** : le mur du fond fait ≈ 75 % de la largeur de l'ouverture.
- 📖 En orthographique tous les rayons sont parallèles : un mur perpendiculaire à l'écran se réduit à un trait. En
  perspective, l'œil est un point : ce qui est loin rapetisse, les murs latéraux, le sol et les poutres « fuient ».
- **Une seule caméra par pièce** ; chaque objet est **cuit À SA PLACE** (en perspective un même outil n'a pas la même
  image au crochet de gauche et au râtelier de droite). Une place par objet (I5) le rend faisable.
- Technique (à vérifier au 1ᵉʳ tronçon de cuisson) : le moteur ink fait la perspective (`ortho` faux, FOV 38°,
  `lensScale` = focale) ; pas de décentrement optique repéré → œil décalé latéralement + toile plus large recadrée.
  Recul de l'œil réglé pour le rapport fond/ouverture ≈ 0,75.
- Grain, pause, hit-test au pixel, bulles, menus, silhouettes : inchangés (D166 §4, §6 ; vue `world/PieceInterieure.cs`).
- Piège mesuré au tronçon : la **pile de fagots** (translater une botte dans son plan ≈ 3 px d'erreur [calcul
  approché]) → mesurer ; au-delà de 1 px d'art, cuire par étage.

## 3. L'abri, l'appentis, l'atelier vus de l'œil

Mêmes règles de rangement que D166 §3 (silhouette = outil possédé ailleurs, rien = jamais possédé, gros objets au sol
sans silhouette), réparties selon §1. L'atelier : établi à gauche (étau, meule, pierre, enclumette, lime, brosse, pot
d'huile — **une place chacun**, vide tant que l'objet n'est pas possédé, sans silhouette : on ne révèle pas le
catalogue) ; outils d'atelier en décor au mur (marteau, rabot, vilebrequin, maillet, équerre — bulle seule) ;
râtelier ; fenêtre (lumière fixe cuite).

## 4. Les objets d'établi (P8, P13, P15)

| Objet | Acquis | Mécanique (sur le JARDINIER ou l'OUTIL, jamais une plante — philo #2) |
|---|---|---|
| **Pierre** à aiguiser | **kit de départ**, rangée à l'abri | requise pour affûter ; juste emploi = lames fines |
| **Meule** | catalogue | atelier ; affûte vite et pour moins de Vigueur ; juste emploi = grosses lames |
| **Étau** | catalogue | requis pour emmancher |
| **Brosse** métallique | catalogue | **dérouiller** : rend une PART du métal perdu ; un métal sous le seuil de rachat (arrosoir percé) reste perdu |
| **Huile de lin** | catalogue | **huiler** un manche : il pourrit moins vite dehors ; l'huile s'use en quelques semaines dehors |
| Enclumette, lime | catalogue | bulle seule (battre la faux → dette, la faux n'existe pas) |

Canal : `sim/catalogue.commander` + registre `sim/outils.py` (provenance `catalogue`, objets de pose → atelier).
Coefficients = placeholders F5.

## 5. Les mini-jeux (P8-P14)

Chaque action d'entretien ou de construction passe par un **mini-jeu**. 📖 Le déterminisme (#3) tient : le geste du
joueur est un **paramètre** de l'action (comme les coordonnées d'un clic) ; la vue joue le mini-jeu et envoie une
**qualité** `q ∈ [0, 1]` ; le moteur applique un résultat déterministe. Pas de jauge ni de chiffre (#5) : le retour est
VISUEL (fil qui s'éclaire, étincelles, bois qui fonce sous l'huile, rouille qui s'efface).

- **L'adresse compte** (P9) : angle, force, régularité, couverture, **juste emploi** de l'objet. Résultat continu
  (ex. lame → 0,7 au lieu de 1). **Jamais de dégât** par maladresse.
- **La main apprend** (P10) : par action, la tolérance s'élargit avec la répétition ; à la maîtrise haute, un
  **geste sûr** en un clic (qualité pleine, sans mini-jeu) — la répétition disparaît une fois le geste appris.
- Commandes : gestes de main existants (clic bref / maintenu-glissé, `sprint_gestes_de_main`).

| Action | Lieu | Mini-jeu |
|---|---|---|
| **Affûter à la pierre** | abri, atelier | médaillon : la lame EN COUPE (fil de profil) sur la pierre ; souris **x = glisser** le long du fil, **y = angle**, **vitesse = force** (trop vite dérape, trop lent ne mord pas) ; le fil s'éclaire là où l'on passe dans la bonne fenêtre d'angle |
| **Affûter à la meule** | atelier | idem + maintenir pour tourner la meule à rythme régulier ; plus rapide, plus net |
| **Emmancher** | atelier (étau) | serrer l'étau, appointer le manche à la plane (coups glissés), l'enfoncer au maillet en rythme, cheviller |
| **Dérouiller** | atelier | gratter les plaques de rouille à la brosse (elles s'effacent sous le curseur) |
| **Huiler** | atelier | passer le pinceau le long du manche ; le bois fonce là où il est huilé ; trop épais coule |
| **Panier** | atelier | tresser l'osier dessus / dessous les montants, au bon moment |
| **Tuteur** | atelier | choisir une branche **droite et de bonne grosseur** à l'appentis ; **ébrancher AU RAS** chaque ramille (trop loin = chicot, trop près = écorce blessée) ; **appointer la base** à la serpe. Ramilles tirées du hash de l'id du fagot |
| Enclumette | atelier | bulle seule |

**Angle cible PAR OUTIL** (P12), découvert par la pratique (encyclopédie / Gaston peuvent le souffler) : ≈ 15°
greffoir, sécateur ; 20-25° serpe, coupe-branches, scie (avoyage hors sujet : même fenêtre) ; 25-35° hache, bêche,
pioche. **Juste emploi** (P13) : pierre = lames fines, meule = grosses lames ; mauvais choix = résultat médiocre.

Effets de `q` au moteur :
- affûter : lame → f(q, juste emploi) au lieu de 1 ;
- emmancher : manche neuf → f(q) ;
- dérouiller, huiler : part rendue / couche ∝ q ;
- panier, tuteurs : aucune usure au moteur aujourd'hui → `q` **portée et DITE** (bulle « serré », « lâche »…) ;
  son effet mécanique → **dette** (on n'invente pas de mécanique ici).

## 6. Coûts

- Tick : ~0 (opt-in, pièce ouverte = jeu en pause). Golden `bce813af…` intact partout.
- Cuisson : décor des 3 pièces + outils à leur place + stock + objets d'établi ≈ 1 h 30-2 h CPU au total [VM,
  extrapolé de D166] ; porte 30 min CPU par pièce (scinder au-delà).

## 7. Découpage — 4 sprints, 15 tronçons, dans l'ordre

1. `sprints/joueur/outils/sprint_abri_jardin/` (2) : ① moteur + pont ; ② vue au jardin.
2. `sprints/rendu/splatting/sprint_perspective_interieurs/` (4) : ① caméra + décor de l'abri ; ② outils à leur place ;
   ③ appentis-ressources recuit ; ④ vue des deux pièces + banc.
3. `sprints/rendu/splatting/sprint_interieur_atelier/` (réécrit, 4) : ① moteur des objets d'établi ; ② cuisson décor +
   établi ; ③ cuisson des objets d'établi ; ④ vue de la pièce.
4. `sprints/joueur/gestes/sprint_minijeux_atelier/` (5) : ① moteur (qualité, main qui apprend, geste sûr) ;
   ② affûter pierre + meule ; ③ emmancher ; ④ dérouiller + huiler ; ⑤ panier + tuteur.

## 8. Ce que la conception ne fait PAS

Pas de faux ni de battage ; pas d'effet mécanique de la qualité du panier / des tuteurs (dette) ; pas de dehors par
les ouvertures (D179) ; pas de poulailler ; pas d'encombrement (D164) ; pas de déplacement libre des objets.
