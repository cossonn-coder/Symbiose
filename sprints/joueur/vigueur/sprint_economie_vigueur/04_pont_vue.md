# ④ Pont + vue Godot + recette F5

## Objectif
Le joueur sent son corps, en mots (doc §4).

## Existant vérifié (2026-12-22)
- Snapshot joueur : `tools/simserver/serialize.py` bloc `player` ; version `tools/simserver/version.py` (0.6.47) + tests de version.
- Vue : `world/WorldView.Snapshot.cs` (~l. 478) lit `vigueur` ; `world/WorldView.Hud.cs` `UpdateActionHud` écrit la ligne Vigueur + geste.
- « Vigueur infinie » : `_vigueurInfinie = true` dans `world/WorldView.Parametres.cs` → NE PAS CHANGER (décision de Nico).

## À faire
1. Pont : `player.corps` = trois mots choisis par le moteur, dans un module neuf `tools/simserver/corps_pont.py` (pas de règle en C#). Paliers proposés :
   faim « affamé / un creux / rassasié » ; forme « rouillé / en forme / endurci » ; repos « reposé / au travail / fourbu ». Aucun nombre envoyé. Bump de version.
2. Vue : ces mots à la suite de la Vigueur, sur la même ligne du HUD ; vérifier que rien ne déborde.
3. Carnet : une ligne la première fois que la forme passe un palier, et la première fois qu'on la regagne, par le canal `log` déjà lu par `sim/evenements.py`.
   Si cela demande plus qu'une ligne d'événement, ne pas le faire et le noter en reliquat.
4. Snapshot JSON avant / après (monde `full`, seed 42, quelques semaines) : identique hors clés neuves et Vigueur (le golden ne voit pas le pont).
5. `dotnet build Symbiose.csproj` vert, 0 avertissement ; capture `tools/capture_vm.sh` pour vérifier la ligne.
6. Clôture : `DETTE.md` (D192 close côté code, D85 mise à jour, D137 « peut reprendre »), `docs/joueur/vigueur/backlog_vigueur.md` et `journal_vigueur.md`, `journal.md` + entrée.

## Recette F5 (à recopier dans `00_etat.md`)
1. **Dans les Paramètres, couper « Vigueur infinie (test) »** avant de lancer. Sinon rien de ce sprint ne se sent.
2. Travailler beaucoup quelques semaines : le mot de la forme change, la Vigueur revient plus vite.
3. Ne rien faire une semaine : elle revient plus vite encore.
4. Manger plusieurs fruits de suite : le dernier rend beaucoup moins, le ventre est plein ; la semaine suivante, l'appétit revient.
5. Comparer une pomme et une cerise.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/vigueur/conception_economie_vigueur.md`.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` et `python3 -m tests.test_vigueur` ; `golden_hash.txt` ET `vigueur_hash.txt` INCHANGÉS.
  Aucun re-figeage prévu : si un hash bouge, c’est un bug.
- Zéro RNG ; aucun effet sur une plante ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Tests lents : lancer les suites indépendantes en parallèle, sans saturer la machine.
- Taille : `tools/compte_ldc.py` ; code neuf dans des modules neufs, commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas toucher aux dossiers
  `sprint_recolte_gardee` et `sprint_jardin_perenne` (autres conceptions en cours).
