# ④ Objets : fruits, pollen, cheminée, porte — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retours_f5_splats.md` (§3),
`DETTE.md` D146 (a)(e)(l)(p). Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

## Objectif
1. **Fruits (p)** — « trop pixelisés et trop gros, ils mangent l'image de l'arbre, toutes espèces ». Code :
   `visuals/PlantRenderer.FruitsArbre.cs` (`RayonFruitArbre` : fiche `RayonCm` × maturité, plancher
   `PixelInterne`), `PlantRenderer.FruitMur.cs`. Mesurer d'abord (taille en px écran d'une pomme mûre à ×2/×4/×8
   vs son diamètre nature ~7 cm) : chercher où le fruit est grossi (plancher d'un pixel interne à petit zoom ?
   rayon de fiche ? double échelle ?) et ramener à la taille nature, avec un rendu au style (ton par élément,
   soleil sud), lisible mais secondaire au feuillage. Toutes les espèces à fruit (cf. fiches).
2. **Pollen en attente (e)** — le pollen dans les fleurs est un gros losange, celui porté par les butineurs un
   splat détaillé. Localiser le dessin du premier (`ForagerLayer*.cs`, `PollenLot.cs`, `LotTriangles.cs`) et lui
   donner le même traitement que le second (même pièce/planche, échelle nature).
3. **Cheminée (l)** — le toit dépasse sur la souche de cheminée. `visuals/HouseNode.Splats.cs` (tri des pièces
   « du fond vers l'avant », souche de cheminée) + `MaisonSplats.cs` : corriger l'ordre de dessin ou la découpe
   du pan de toit derrière la souche. Vérifier dans les 4 orientations de vue.
4. **Porte (a)** — la pièce `maison_porte` a été recuite à la stylisation ④ : vérifier par capture qu'une porte
   est visible dans les 4 vues ; si oui, (a) est fermé ; sinon la poser (pièce existante).

Toute recette touchée est recuite aux densités ≤ ×4 ici (la ×8 viendra au ⑤).

## Vérification
Planche `planche/04_objets.png` : pommier mûr ×2/×4/×8 avant/après, fleur avec pollen ×8, cheminée et porte en
vues 0-3 (`-v N`) ; Read + constats dans `planche/README.md`.

## Ne PAS faire
- Réduire les butineurs (décision Nico : « très bien comme ça »). Toucher `data/code/` (la masse/maturité des
  fruits est une donnée moteur : on change le DESSIN, pas la donnée). Lancer `test_epaisseur_500ans`.
