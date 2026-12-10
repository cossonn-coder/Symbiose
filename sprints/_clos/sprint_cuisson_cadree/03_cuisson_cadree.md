# ③ Cuisson recadrée des grandes plantes — kickoff (SOUS PORTE ③)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (verdict de la porte ③ écrit par ①, résultat de ②),
`docs/rendu/splatting/conception_cuisson_cadree.md` §5. Code : `visuals/PlantBaker.cs`,
`visuals/PlantRenderer.Bake.cs` (`EmpriseCanvas`, `StraightBounds`, `Invalidate`), `world/MargeVue.cs`
(`Cadre`, `Version`), le culling des plantes (`CullPlants`, à localiser), `visuals/BakeQueue.cs`,
`visuals/PlantShadow.cs`, `visuals/AtlasPages.cs`.
Golden attendu : **`bce813af…` INTACT**. Filet : `dotnet build`.

**Si la porte ③ est FERMÉE** (cause = pinceau CPU, ou hors cadre < seuil) : ne rien coder, marquer le
tronçon « sauté (porte fermée) » et finir.

## Objectif (critère C1 = fluidité)
Les très grandes plantes ne cuisent plus que la partie de leur image qui tombe dans `MargeVue.Cadre`, pour
réduire le raster et les pages créées à ×16/×32 — **sans rendre le pan plus saccadé**.

## Modèle (intention ; placer au code)
- Interrupteur statique `Active` (classe ou champ à nommer en français, ex. `CuissonCadree`), lu par
  `PlantBaker`. Le code reste même si le garde-fou échoue : OFF, jamais supprimé.
- **Éligible** : rectangle cuit entier > k × aire du Cadre en px cuits (k = 1 [non calibré]).
- **Recadrage par pose** : cellule k = boîte de la pose k ∩ Cadre (ramené en coordonnées locales de la
  plante, au zoom de cuisson), bornes au pixel entier. L'ancrage du collet est conservé : `Region` renvoie un
  rectangle LOCAL décalé du recadrage, la plante ne saute pas d'une pose à l'autre ni d'une recuisson à
  l'autre. Le pinceau reste positionné pour que le même pixel monde tombe au même pixel de page.
- `Matches` (recuisson sur place) inclut le recadrage.
- **Re-salissure** : quand `MargeVue.Version` change, une plante recadrée dont le recadrage ne couvre plus
  (son emprise ∩ nouveau Cadre) est salie (passe par la file, budget inchangé). Pas de balayage par image :
  au changement de version seulement, sur les plantes recadrées (garder leur liste).
- Ancienne image affichée jusqu'au Commit : petit trou au bord toléré (C3).
- Ombre : `PlantShadow` lit l'image pose 0 → ombre rognée au bord du recadrage. Ne pas compenser en v1 ;
  point F5.
- Liseré : le bord du recadrage dessine un faux contour, hors écran tant que le Cadre tient. Ne pas
  compenser en v1 ; vérifier sur capture qu'il n'est pas visible à l'arrêt.
- Vérifier que le clic sur une plante (`PlantRenderer.Clic.cs`) ne lit pas l'image cuite.

## Garde-fou (obligatoire)
Banc pan (①C) à ×16 et ×32, vent 0,6, avant/après à charge VM comparable : p95 et images > 33 ms **pas
pires** ; immobile et rapport Z ×8→×16 / ×16→×32 **meilleurs** (Mpx cuits, pages créées, pire image).
Sinon `Active = false`, verdict chiffré dans `00_etat.md`.

## Ne PAS faire
- Cuisson par tuiles fixes (chaque tuile rejoue le dessin entier : CPU × tuiles).
- Changer densité, budget, éviction, `data/code/`. Lancer `test_epaisseur_500ans`.

## Fin de tronçon
`00_etat.md` : ligne du tableau, mesures avant/après, état de l'interrupteur. Captures ×16 immobile + après
pan dans `planche/`. Golden intact, build vert.
