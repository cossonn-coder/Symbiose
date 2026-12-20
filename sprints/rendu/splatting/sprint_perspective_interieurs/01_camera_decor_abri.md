# ① Cuisson — caméra en perspective commune + décor de l'abri (sprint PERSPECTIVE DES INTÉRIEURS, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/outils/conception_abri_etabli.md` §2-§3,
`sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md` §② (échelle, repère, leçons de coût).
Pure cuisson (Node, `tools/splat/`). Golden **INCHANGÉ**.

## Objectif
Remplacer la photo ORTHOGRAPHIQUE des intérieurs par une **caméra en perspective unique**, puis cuire le décor de l'abri.

## À faire
1. **Caméra** dans `tools/splat/recettes/interieur.js` (repère commun, ne se cuit pas seul) : œil à **170 cm** du sol,
   point de fuite au **tiers DROIT** du cadre (œil décalé vers la droite, regard droit devant, frontal), recul tel que
   le **mur du fond ≈ 75 %** de la largeur de l'ouverture. Le moteur ink (`vendor/ink/cli/render.js`) : `ortho` faux,
   FOV 38° fixe, `lensScale` (focale), yaw/pitch/target/dist ; **pas de décentrement optique repéré** → vérifier au
   code, sinon toile plus large recadrée (coût photo ∝ pixels : le chiffrer). Garder cadre 480×270 px d'art, grain
   1 px d'art = 4 px écran, échelle au mur du fond ≈ celle de D166 (1,467 px/cm) — à ajuster si le cadre l'exige.
   Toute pièce photographiée par cette caméra garde son **ancre écran** dans le manifeste (`notes.ancre_px`) : la vue
   empile les pièces sans calcul.
2. **Décor de l'abri** `interieur_abri` (famille `interieur`) en panneaux (mur du fond, murs latéraux, sol, plafond /
   pan, porte ouverte vue de l'intérieur ou encadrement, mur à outils avec crochets, râtelier, étagère) ; **table des
   places** dans le manifeste (`notes.places_px` + position 3D `notes.places_cm`), source unique (patron D166 ②).
   Places : sécateur, greffoir, coupe-branches, serpe, scie (crochets) ; bêche, grelinette, pioche (râtelier) ;
   arrosoir (sol) ; pots, paniers, voile, tuteurs, **pierre** (étagère). Silhouettes peintes derrière les crochets
   et encoches : la vue les dérive des pièces d'outils (②), rien à cuire ici.
3. **Planche** de contrôle (étendre `tools/splat/controle_interieur.js` ou un pair) → `planche/abri_decor.png`.
   LIRE l'image : la pièce doit avoir de la profondeur (murs latéraux visibles, gauche plus que droite ; sol et
   poutres qui fuient).
4. Temps CPU [VM, n=1, charge notée] + poids → `00_etat.md` §①. Porte 30 min CPU par pièce (scinder au-delà).

## Ne PAS faire
Pas de C#, pas de moteur ; ne pas supprimer les cuissons D166 (l'appentis ortho sert jusqu'à ③-④ ; conserver le code).

## Vérifier
Golden `bce813af…` (aucun Python moteur touché) ; planche lue.
