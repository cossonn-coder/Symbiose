# 04 — Les cartes du sol (EX-35 ; D45)
Lire `00_etat.md` et D45 dans `DETTE.md`. Vue C#, moteur intouché.

1. **Voir dessous** : `Alpha` vaut 0,7 (`FieldOverlay.cs`, `SoilTempOverlay.cs`) ; Nico ne voit pas les plantes. Chercher d'abord pourquoi, captures à l'appui : trop opaque, ou dessinée par-dessus les plantes ? Puis régler.
2. **Revenir en arrière** : Maj+F6 avance ; Ctrl+F6 recule. Vérifier que le raccourci est libre. La légende le dit.
3. **Température du sol dans le même cycle** : une entrée de plus parmi les champs, rangée à côté de `temperature`. Ses données viennent du snapshot (`temperature[tuile].t_sol`), pas de la commande `fields` : patron de l'entrée « racines », déjà ajoutée par la vue. F7 y mène directement.
4. **Info-bulle technique** (Maj+F3) : un fond, des marges, et qu'elle s'écarte du curseur ; le carré de couleur passe de 4 à 10 pixels au moins.
5. **Deux cartes pour un réseau** (`mycelium`, `reseau_bois`) : n'en montrer qu'une dans le cycle, après avoir vérifié au code qu'elles lisent la même chose. Le champ reste au pont.
6. **Cartes presque unies** (phosphore du milieu, bois, humus, parasite) : borne haute au plus près de ce que le jardin atteint vraiment, mesurée sur trois graines à un an, écrite en commentaire. Les trois étages d'un même minéral gardent la même échelle : on les compare.

## Critères
Build vert, golden non concerné. Captures regardées : une carte avec des plantes visibles dessous, la température du sol dans le cycle, l'info-bulle sur la terre claire. `FieldOverlay.cs` et `WorldView.Hud.cs` sous 400 lignes de code.
