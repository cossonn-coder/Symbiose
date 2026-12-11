# ⑦ Vue Godot : outils au jardin, palette, Appentis / Atelier / catalogue, boîte + chemin, clôture

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (tout : clés de pont réelles §①-④, pièces cuites §⑥),
`docs/joueur/outils/conception_outils_incarnes.md` §2.3, §4.4, §5, §7. Patron vue récent :
§⑥ de `sprints/joueur/interface/sprint_fenetre_meteo_rose/00_etat.md` (nœuds d'instruments, `SurInstruments`,
report des réponses de commande dans `_lastSnap["player"]` pour survivre à une rotation de vue, banc sans Movie
Maker). Pas de DeepSeek. F5 visuel = Nico ; filet = `dotnet build Symbiose.csproj`.

## À faire
1. **Outils au jardin** : nœud par outil au lieu `jardin` (tri Y dans `Objects`, pièces composées : tête +
   manche / moignon / rien, teinte rouille selon l'état lisible), position monde du pont. Clic dessus =
   `saisir_outil`. Outil en main : le curseur porte l'icône à variantes (`ObjetsEnMain.cs`, `IconeGeste.cs`).
2. **Palette** : un geste dont l'outil est rangé → saisi en un clic ; outil **au jardin** → grisé « au jardin » ;
   outil non possédé → comportement des pressentis existant. Changer de geste → `reposer_outil` (le moteur
   décide où). Refus « pas l'outil en main » / « manche cassé » → animation de refus existante.
3. **Onglets** du `ConsultationPanel` : **Appentis** (neuf, lots en mots, pas de chiffres) ; **Atelier** devient
   « construire » (recettes, matière choisie, affûter, remplacer le manche, ranger) ; **catalogue** d'objets dans
   l'onglet du magazine. Relire l'onglet à l'affichage (`VisibilityChanged`, comme l'Atelier au ⑥ fenêtre météo).
4. **Boîte aux lettres + chemin** : boîte posée au point monde du pont, drapeau levé/bas ; clic = `prendre_colis`
   + ouverture du Courrier. Colis visible dans/à côté de la boîte. **Chemin de terre** peint à travers la
   lisière selon la polyligne du pont (`world/WorldView.Peripherie.cs` / couche de décor : vérifier où la
   lisière se dessine et y creuser une bande de terre sans arbres ; pure vue).
5. **Réglage « garder le bois »** dans les réglages cliquables des gestes qui coupent (palette tiroir).
6. **Banc** `tools/capture_vm.sh` (option neuve, sans Movie Maker) : outils au sol aux 4 vues ×4/×8, états
   (neuf, émoussé, rouillé, manche cassé, sans manche), boîte drapeau bas/levé + colis, chemin ; planche PNG lue.
7. **Clôture** : §F5 exhaustif dans `00_etat.md` (départ : 3 outils trouvables près de la maison ; mains nues ;
   saisir/reposer/ranger ; palette grisée ; usure visible et coût ressenti ; affûter ; fagot gardé, séchage,
   manche remplacé ; panier après la lettre de vannerie ; commande → colis S+1 → drapeau → prise ; girouette par
   le catalogue ; frêne au monde full ; chemin et boîte aux 4 orientations ; ⚠ Vigueur infinie à repasser OFF
   avant packaging) ; DETTE (D149 → close côté code, F5 attendu), BACKLOG, entrée `journal/` + pointeur
   `journal.md`. LDC (`tools/compte_ldc.py`) : signaler tout fichier > 300, `/refactor` si > 400.

## Golden
**Inchangé** (hash consigné au ⑤). `dotnet build` vert.

## NE PAS
Pas de chiffres en HUD (philo #5), pas de logique moteur en C# (Godot = vue).

## Fin
`00_etat.md` : tableau + §⑦ + §F5 + §REPRISE « sprint clos côté code ».
