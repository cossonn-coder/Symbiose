# ④ Champignons — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (compte rendu ①), `docs/rendu/splatting/conception_faune_champignons_splats.md`
(§2 C1, C2, C6, C7 ; §3.2), `visuals/CarpophoreStyles.cs` (forme, couleurs, touffe, taille, points par espèce),
`visuals/CarpophoreLayer.cs` (`DrawChampignon` : gabarit hauteur/rayon ∝ densité), `tools/splat/cuire.js`
(classes de taille `lib/classes.js`, couches, variantes), `tools/splat/recettes/faune.js` (patron du ①).
Golden attendu : **`bce813af…` INTACT**. Aucun fichier C# touché.

## Objectif
13 recettes sculptées à la main (`recettes/carpo_<espece>.js`, fabrique `carpo.js`) — pleurote, hypholome,
collybie, coprin, rosé des prés, clitocybe, psilocybe, morille, cèpe, amanite phalloïde, amanite tue-mouches,
armillaire, polypore du bouleau — chacune en **4 stades = variantes** : `bouton`, `mi`, `ouvert`, `putride`.
Couches : `chapeau`, `pied`, `detail` (lames, pores, points, mèches, anneau/volve).
- Lacets : 1 (symétriques) ; **4** pour pleurote et polypore (consoles posées de côté).
- **3 classes de taille** couvrant le gabarit de `DrawChampignon` (hauteur (5..12 cm)×0,8..1,2×`Taille`,
  rayon de chapeau) ; vérifier au code l'unité du rayon (px ou cm) avant de fixer les classes.
- Putréfaction par espèce : chapeau affaissé, bord déchiré, pied mou ; **coprin liquéfié en encre** ; consoles
  desséchées et fendues (pas d'affaissement) ; morille ratatinée.
- Les sosies restent des sosies (rosé des prés / clitocybe : la couleur des lames et le chapeau creusé).
- Touffes : NON cuites (la vue pose plusieurs pièces).
Paliers : ceux où un chapeau fait ≥ 3 px (affichage actuel dès ×4 ; cuire aussi ×2 si le chapeau y tient, ⑥ décidera).

## À faire
Recettes, cuisson parallèle, planches de contrôle (`mesures/04_planches/`, 4 stades côte à côte, à côté des
chapeaux actuels : `--capture-vivant=planche`, cf. en-tête de `world/WorldView.BancVivant.cs`), une ligne au README.

## Ne PAS faire
C#, `data/code/`, `test_epaisseur_500ans`, DeepSeek, `tools/splat/vendor/`.

## Fin
`00_etat.md` (compte rendu ④), commit `feat(carpo④) : …`.
