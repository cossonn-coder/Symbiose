# ③ Stylisation anti-moucheté + contour (essai) — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_passe_pixelart.md` (§2 P5, §3.2),
`docs/rendu/splatting/conception_icones_splats.md` §3 (chaîne ton → rampe → contour des icônes, réutilisable),
`tools/splat/lib/codes.js`, `tools/splat/lib/planche.js`, la planche D147
(`sprints/meta/outillage/sprint_rapport_perf/planche/maison_x16.png`, `sol_x16.png`, `structures_x8.png`).
Golden attendu : **`bce813af…` INTACT**.

## Objectif
Tuer le moucheté et les bosses molles À LA CUISSON, sans toucher au format (canal palette indexée : ton 0-4 +
orientation 0-8, cf. conception précuisson §3 — la vue ne change pas).
1. **Ton par élément** : une recette peut déclarer des ÉLÉMENTS (une pierre de moellon, un galet, une planche,
   un rondin) ; le ton de volume y est constant (sa valeur médiane), l'orientation seule le module. Opt-in par
   recette ; recettes à équiper : `maison_mur_moellons`, `maison_mur_chainage`, `maison_mur_essentage`,
   `maison_toit_ardoise`, `structure_*`, galets (`lisiere_galet`, `sol_*`), rondins de pile.
2. **Filtre majoritaire** 3×3 sur (ton, orientation) en sortie de cuisson, toutes recettes : un pixel isolé
   prend la valeur majoritaire de ses voisins de même couche. Bords de silhouette préservés.
3. **Rampe par matériau** : 3-4 tons utilisés au plus par matériau (pas de ton « éclat » parasite dans la
   pierre). Définir au plus près de `codes.js`.
4. **Contour (P5, ESSAI)** : option par recette, pixel transparent voisin 4-connexe d'un pixel posé → ton
   « creux » (0) orientation plate, au grain de la planche (donc ×8 max). Objets seulement (maison,
   structures, faune, carpophores), **jamais** sol ni tapis ni feuilles. Cuire DEUX jeux pour la planche :
   avec / sans contour.
5. **Recuire** toutes les familles concernées (≤ ×8) et produire une **planche avant/après** (banc
   `tools/capture_vm.sh`, mêmes cadrages que D147) : `planche/avant_apres_<famille>_x<N>.png` dans ce dossier
   de sprint, + `planche/README.md` avec, pour chaque famille, une phrase de constat après lecture (Read).
6. **Décision contour** : Nico juge sur la planche ; sans retour, garder le contour là où il aide à lire
   (silhouette détachée du fond) et l'écrire dans `00_etat.md` + la liste F5. Les deux jeux NE restent PAS
   versionnés : on garde le retenu.

## Vérification
- Moucheté : compter les pixels isolés (ton différent de ses 8 voisins) avant/après sur `maison_mur_moellons`
  ×8 et un galet — chiffre dans `00_etat.md` [n=1 recette].
- Poids `assets/splats/` après recuisson (ne doit pas remonter de plus de 10 %).
- `dotnet build` vert si C# touché (normalement non) ; golden `bce813af…`.

## Ne PAS faire
- Retoucher le sol au fond (tapis, galets rares) : c'est le ④ — ici on applique seulement la passe générique.
- Changer le format des codes ou le shader.
- Lancer `test_epaisseur_500ans`.
