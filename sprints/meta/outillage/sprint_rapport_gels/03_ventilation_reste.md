# ③ Vue — ventiler le « reste » et le tick client, rendu mesuré en permanence (D154 D2-D5)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/meta/outillage/conception_rapport_gels.md`.
Prérequis : ① (clés de sérialisation au pont 0.6.34) et ② (fenêtres hors jeu) commités.

## Objectif
Le « reste » (image − postes − GC − rendu CPU, `WorldView.PerfPalierCause.cs`) atteint 955 ms à 4 s sur
les pires images, et le tick client dépasse le serveur de ~1,2 s. Rendre ces deux trous lisibles.

## Intention
1. **Rendu Godot mesuré en permanence** (D2) : aujourd'hui `ViewportSetMeasureRenderTime` n'est allumé
   qu'au banc (`WorldView.PerfMesure.cs`, `RenduMesureActif` dans `PerfPalierCause.cs`). L'allumer pour
   toute la partie. Garde : le ④ en mesure le coût ; prévoir dès maintenant le repli (constante nommée)
   « allumé 1 s après un changement de palier + fenêtres lentes ».
2. **Attente du pont sur le fil principal** (D3) : chronométrer, dans `SimBridge`, le temps qu'un appel
   **synchrone fait depuis le fil principal** passe bloqué (attente du verrou d'I/O + aller-retour).
   Distinguer « attente du verrou » (step en vol) de « aller-retour ». Exposer un cumul par image lu par
   les postes (`PerfPostes`). `core/SimBridge.cs` est à 354 LDC : **mettre le code neuf en partial**
   (ex. `core/SimBridge.Chronos.cs`). Vérifie comment le fil principal est reconnu (ex. id du thread
   capturé à `_Ready`).
3. **Hors `_Process`** (D4b) : temps mural entre la fin du `_Process` de WorldView et le début du
   suivant, par image ; c'est ce que fait Godot hors de notre code (rendu, entrées, attente pilote/vsync).
4. **CPU du processus Godot** pendant la pire image / pire fenêtre (D4c) : delta de
   `System.Diagnostics.Process.GetCurrentProcess().TotalProcessorTime` (coût à vérifier : ne pas
   l'appeler à chaque image si c'est cher ; à la fenêtre ~1 s suffit, + à la pire image si bon marché).
   Afficher « CPU x ms / mur y ms » → calcul vs attente.
5. **Ligne « pire fenêtre » et « pire image » des à-coups** : le « reste » devient
   « attente pont a · hors _Process b · inexpliqué c · CPU d/mur e ».
6. **Tick client ventilé** (D5) : ligne `[client]` du rapport (`WorldView.PerfReport.cs`) =
   « tick 3 226 ms = moteur m + sérialisation s + transport t + parse p (octets o) », avec `StepPipeMs`,
   `StepParseMs`, `StepOctets` (SimBridge) et les clés du ① ; transport = pipe − moteur − sérialisation.

## NE PAS
- Ne rien corriger (pas de passage en async des appels synchrones) : ce sprint MESURE.
- Pas de Python. **Golden inchangé.** Respecter la bande de taille (partials par responsabilité).

## Vérif : `dotnet build` vert. F5 : rapport C avec la ventilation ; survoler/observer une plante pendant
un tick → l'attente du pont apparaît.
