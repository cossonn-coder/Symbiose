# 06 — Des captures fiables (EX-8, EX-9, EX-32 ; D199 g, h, i, j ; D219 g)
Lire `00_etat.md`, « Interfaces des outils » dans `epic_outils/02_exigences.md`, et l'en-tête de `tools/capture_vm.sh`.

## Constats vérifiés
- `vm_xvfb` (`tools/lib_vm_godot.sh`) reçoit un écran fixe, :97 pour `capture_vm.sh`, :96 pour `perf_vm.sh` ; la première finie éteint celui de l'autre.
- `Xvfb-patched` accepte `-displayfd` : il choisit un écran libre et l'écrit. Essayé : trois serveurs ensemble, écrans 0, 1, 2.
- `|| true` après Godot avale l'erreur, et la fin n'exige qu'une image. En film, `-n 8` donne exactement 8 images.
- `vm_build` a déjà `~/.dotnet` dans son chemin : D199 (g) semble réglée. La rejouer avec `env -i HOME=$HOME PATH=/usr/bin:/bin`, puis le dire.

## À faire
1. **Écran libre.** `vm_xvfb` sans argument prend `-displayfd`, attend l'écran, et sort en erreur s'il ne vient pas. `CAPTURE_DISPLAY` et `PERF_DISPLAY` restent acceptés. Le `trap` de `perf_vm.sh` tue déjà Godot et l'écran : le garder.
   Deux captures ensemble sans `-o` vident le même dossier : la seconde refuse et le dit (verrou `flock` sur un fichier À CÔTÉ du dossier de sortie : le script efface ce dossier, un verrou posé dedans partirait avec). `perf_vm.sh` a un dossier fixe, `/tmp/perf_symbiose` : même verrou.
2. **Échec bruyant.** Garder le code de sortie de Godot. En film : moins de `-n` images → erreur, avec le nombre qui manque. Sans film, les bancs ont déjà leur marqueur `FIN` ; vérifier que chacun sort bien en erreur sans lui. Une ligne au départ donne l'écran et le numéro de processus de Xvfb, pour qu'un test puisse le couper.
   Attention : Godot pourrait finir avec un code non nul sans qu'il manque rien. Mesurer sur une capture saine avant d'en faire une erreur.
3. **16 prises.** Option `--seize`. Compiler `tools/seize_prises.c` à la demande, dans un dossier de cache, et le précharger pour Godot SEUL (`LD_PRELOAD` sur sa ligne, pas sur tout le script). `seize_prises.c` lit le plafond dans une variable : 16 avec l'option, sans plafond sinon, et dit toujours combien le jeu en voit. Si précharger sans l'option gêne une capture, chercher un autre moyen de lire ce nombre, et le dire.
   **Rappel** : empreinte de tous les `*.gdshader` ET `*.gdshaderinc` (les inclus portent une partie du sol et de l'eau : `tapis_tore`, `tapis_eau`, `eau_commun`, `chemin_lisiere`), plus les `.cs` qui écrivent un shader en texte (chercher `shader_type` : `SolMateriau`, `BakeQueue`, `AtlasPages` au 2027-01-01). Une capture `--seize` réussie enregistre l'empreinte dans `$CAPTURE_CACHE/shaders.sha256` (défaut `~/.cache/symbiose`) ; une capture sans l'option, quand elle a changé, écrit l'avertissement et réussit quand même. L'obligation se met dans `/sprint-auto` §2a : un shader touché → une capture `--seize`, regardée.
4. **Banc de la pièce** (D219 g) : « réel broyeur » rouge (`world/WorldView.BancPieceReel.cs`, `--interieur`). Il dure plus de deux minutes par pièce : lancer les trois (`abri`, `appentis`, `atelier`) en parallèle, grâce au point 1. Corriger le banc, ou consigner le défaut du jeu.
5. **Fiche F2** (D199 h) : une option de capture qui ouvre la fiche (`ToggleInspectMode`, touche F2) sur la plante visée par `-c`, pour voir enfin la ligne « racines ». F2 n'ouvre rien seule, elle arme le mode ; c'est le clic (`InspecterAuClic`, `world/WorldView.Dossier.cs`) qui ouvre la fiche : faire les deux. Patron : les autres options `--capture-*`, lues dans `world/WorldView.Capture.cs`. Regarder l'image.

## Critères
EX-8, EX-9, EX-32. Deux `perf_vm.sh` et une capture ensemble finissent tous. Banc de la pièce vert dans les trois pièces, ou défaut consigné. Build C# vert, golden inchangé. L'en-tête de `capture_vm.sh` décrit les options neuves ; `-h` lit un nombre fixe de lignes (`sed -n '2,134p'`) et coupe déjà l'aide, l'en-tête va jusqu'à la ligne 172 : lire jusqu'à `set -euo`, sans nombre fixe.
Pas de coupure pour ces trois exigences : elles portent leur dispense, le script a besoin du projet Godot entier.

## Ne pas faire
Aucun changement visible en jeu. Ne pas toucher aux shaders.
