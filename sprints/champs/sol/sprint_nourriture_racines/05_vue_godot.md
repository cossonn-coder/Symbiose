# 05 — La vue Godot (golden INCHANGÉ)
**But** : les feuilles pourpres se voient, et disent leur cause une fois apprises.
## À faire (C#) — trois parties qui ne partagent aucun fichier
1. **Teinte `pourpre`** dans la palette 16 bits (`visuals/Palette16.cs` l. 52) et dans les tables des signes de `visuals/PlantRenderer.cs`, à côté de `chlorose` : `ColorantTints` (l. 79) et `SeuilTeinte` (l. 131, écrire NON MESURÉ si le banc de seuil n'est pas joué).
   Vert sombre à reflets pourpres, d'abord sur les vieilles feuilles. Ne pas la confondre avec l'automne ni avec le gel : comparer les trois sur la même plante. Ce fichier est à 310 lignes de code : deux lignes, pas plus.
   Les plantes en splats reçoivent une couleur déjà teintée par `SymptomTint` (`PlantRenderer.cs` l. 369), puis la palette la ramène à sa case la plus proche : l'entrée dans la table devrait suffire. Le vérifier à l'écran, sur les chemins de `chlorose`.
   **Un violet existe déjà** : `ThViolace` (`7a5a86`, `PlantRenderer.Thermique.cs` l. 89), feuilles PENDANTES après des nuits froides, posé par-dessus la teinte du symptôme. Le pourpre du phosphore doit s'en distinguer : plus rouge, plus sombre, feuilles dressées. Comparer les deux.
2. **Info-bulle** (`world/WorldView.InfoBulle.cs`) : table des renvois `ChampDuSigne` (l. 271), `pourpre` renvoie au phosphore, `"p"`. Deux niveaux, comme les autres signes. La cause suit le chemin de la soif profonde : `VoixSoifFond` (l. 259),
   `core/PlanteLue.cs` (l. 36 et 93), `visuals/PlantRenderer.Bilan.cs` (l. 52). Le texte vient de Python : la vue n'en écrit aucun.
3. **Mode technique F6** (`visuals/FieldOverlay.cs`) : minéraux des trois étages. `n`, `p` et `k` y ont déjà leur palette (l. 63 à 78) ; ajouter les six champs neufs, et les ranger du haut vers le bas dans `OrdreCycle` comme le tableau `Eaux` (l. 192).
   **Fiche de plante** (mode technique, touche F2) : `world/DossierPlantePanel.cs`, une ligne avec ses trois parts de racines (`racines_etages`), absente en pot.
## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh` (il veut `dotnet` dans le PATH : `~/.dotnet`), banc `phosphore`, paliers ×8 et ×4, semaines 3 et 20 : regarder si le pourpre se distingue sans qu'on le montre. La première semaine de capture est
celle où le 04 a relevé le plus de pourpre en terre riche ; en semaine 6, la terre du banc est déjà vers 11 à 13 °C et les feuilles peuvent avoir reverdi.
## Pour la recette
UC-6, première moitié : pourpre au printemps, puis reverdi. UC-9 avec deux lignées. Combien de plantes sont pourpres l'hiver en `full` (relevé du 02) : est-ce trop ?
