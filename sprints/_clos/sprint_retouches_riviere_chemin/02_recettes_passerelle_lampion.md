# ② Recettes : passerelle à deux garde-corps + lampion (cuisson)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retouches_riviere_chemin.md` §1,
`tools/splat/README.md`.

## Objectif
1. `tools/splat/recettes/lisiere_passerelle.js` : **doubler le garde-corps côté +z**, symétrique de
   l'actuel (côté −z, 90 cm au-dessus du tablier, un poteau par segment milieu). Garder les poses
   (`milieu_a`, `milieu_b`, `bout`), le segment de 100 cm, la largeur et l'attache inchangés : le
   ③ compose toujours bout + n × milieu + bout. Mettre à jour `dims.garde_corps`.
   ⚠️ L'en-tête de la recette dit que le garde-corps est « au fond au lacet 0 : il ne cache pas le tablier ».
   Avec deux garde-corps, celui côté caméra passe devant le tablier : le garder **ajouré** (main courante
   + poteaux, pas de planche pleine) pour que les planches restent lisibles. Juger sur la planche.
2. Nouvelle recette `tools/splat/recettes/lisiere_lampion.js` (briques de `recettes/ouvrage.js`) : poteau
   de bois ~120 cm, petite potence, **lanterne de papier** (ton chaud, éteinte, sans halo) ; 1-2 poses
   (`a`/`b`) ; attache = pied du poteau au sol ; 4 lacets comme les autres pièces de lisière.
3. Cuire ×0,5→×8, 4 vues, sous `assets/splats/lisiere/` (même chaîne que les pièces de D155 ②, cf. son
   kickoff `sprints/rendu/splatting/sprint_riviere_chemin_splats/02_recettes_splats.md`). Cuisson longue
   possible (les marches de D155 : ~2 h [VM, n=1]) → lancer en arrière-plan.
4. Ajouter le lampion à la planche `tools/splat/controle_lisiere_ouvrages.js` (ou planche voisine), la
   produire et **l'ouvrir avec Read** : deux garde-corps lisibles à ×4 et ×8, tablier visible, lampion
   lisible (ni bougie, ni réverbère), pas de contour, ombre cohérente avec le kit de lisière.

## Golden / build
Golden INCHANGÉ (outillage). Pas de C# dans ce tronçon (l'intégration est au ③).

## Ne PAS faire
Ne pas supprimer `lisiere_marches.js` ni ses pièces cuites (dormance, règle « conserver le code »).
Pas de lumière animée.
