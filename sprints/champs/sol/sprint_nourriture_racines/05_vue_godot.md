# 05 — La vue Godot (golden INCHANGÉ)
**But** : les feuilles pourpres se voient, et disent leur cause une fois apprises.
## À faire (C#) — trois parties qui ne partagent aucun fichier
1. **Teinte `pourpre`** dans la palette 16 bits (`visuals/Palette16.cs` l. 52) et dans les tables des signes de `visuals/PlantRenderer.cs`, à côté de `chlorose` : `ColorantTints` (l. 79) et `SeuilTeinte` (l. 131, écrire NON MESURÉ si le banc de seuil n'est pas joué).
   Vert sombre à reflets pourpres, d'abord sur les vieilles feuilles. Ne pas la confondre avec l'automne ni avec le gel : comparer les trois sur la même plante. Ce fichier est à 310 lignes de code : deux lignes, pas plus.
   Les plantes en splats reçoivent une couleur déjà teintée par `SymptomTint` (`PlantRenderer.cs` l. 369), puis la palette la ramène à sa case la plus proche : l'entrée dans la table devrait suffire. Le vérifier à l'écran, sur les chemins de `chlorose`.
   **Un violet existe déjà** : `ThViolace` (`7a5a86`, `PlantRenderer.Thermique.cs` l. 89), feuilles PENDANTES après des nuits froides, posé par-dessus la teinte du symptôme. Le pourpre du phosphore doit s'en distinguer : plus rouge, plus sombre, feuilles dressées. Comparer les deux.
   **Une seule couleur gagne**, la plus forte (`SetSymptoms`, l. 311) : l'hiver, où presque tout ce qui garde ses feuilles sera pourpre (prévision du 02), le pourpre cacherait l'acclimatation, l'ombre et la chlorose. Le regarder en `full`, semaine 45, à ×4 et ×8.
   Trop : le dire en tête de `00_etat.md` avec les captures. Ne pas retirer de signe ni changer un seuil du moteur.
2. **Info-bulle** (`world/WorldView.InfoBulle.cs`) : table des renvois `ChampDuSigne` (l. 273), `pourpre` renvoie au phosphore, `"p"`. Deux niveaux, comme les autres signes. La cause suit le chemin de la soif profonde : `VoixSoifFond` (l. 259),
   `core/PlanteLue.cs` (l. 36 et 93), `visuals/PlantRenderer.Bilan.cs` (l. 54). Le texte vient de Python : la vue n'en écrit aucun.
3. **Mode technique F6** (`visuals/FieldOverlay.cs`) : minéraux des trois étages. `n`, `p` et `k` y ont déjà leur palette (l. 76 à 78, de 0 à 3) ; ajouter les six champs neufs, et les ranger du haut vers le bas dans `OrdreCycle` comme le tableau `Eaux` (l. 192).
   **Fiche de plante** (mode technique, touche F2) : `world/DossierPlantePanel.cs`, une ligne avec ses trois parts de racines (`racines_etages`), absente en pot.
## Preuve
`dotnet build Symbiose.csproj` propre. Captures `tools/capture_vm.sh` (il veut `dotnet` dans le PATH : `~/.dotnet`), banc `phosphore`, paliers ×8 et ×4 : regarder si le pourpre se distingue sans qu'on le montre. Première capture la semaine où le 04 a relevé le plus de pourpre en terre riche, sans
doute la 2 ou la 3 : dès la 4, la terre du banc est vers 14 °C et les feuilles reverdissent. Seconde capture en semaine 20. Puis `full`, semaine 45 et semaine 5 de l'an 2 : c'est là que Nico le verra.
## Pour la recette
Ce que le joueur perd : la nuance d'un vert ou d'un autre signe sous le pourpre, l'hiver surtout.
UC-6, première moitié : pourpre au printemps, puis reverdi. UC-9 avec deux lignées. Combien de plantes sont pourpres l'hiver en `full` (relevé du 02) : est-ce trop ?

## Ajout du 2026-12-25 : ce que le pourpre ne doit pas cacher (DEC-45)
La vue ne montre qu'une couleur, la plus forte. Le pourpre y cède la place : toute l'année à un signe de DÉGÂT présent (soif, étouffement, chlorose, pied rongé, maladie, brûlure), et en automne et en hiver à l'endurcissement (`acclimatation`). Au printemps et l'été, face à l'endurcissement seul, le plus fort gagne.
La règle tient dans la vue, à un seul endroit ; le pont envoie toujours tous les signes, l'info-bulle les dit tous. Preuve : compter, sur les snapshots des trois graines (deux ans), les plantes dont la couleur montrée change par rapport à avant ce sprint : pied rongé et soif, aucune ; hiver, aucune endurcie qui vire au pourpre.
