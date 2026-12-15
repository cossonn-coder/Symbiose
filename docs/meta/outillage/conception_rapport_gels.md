# Conception — rapport C : attribuer les gels (D154)

Figée le 2026-12-15 avec Nico (`/conception D154`). Sprint :
`sprints/meta/outillage/sprint_rapport_gels/`. Pur outillage (vue + pont) :
**golden intact** (rien n'entre dans `tick_semaine`).

## 1. Pourquoi

Rapport C du PC (HD 4600, 2026-12-11, pont 0.6.33, monde full seed 42 an 3). Le moteur est sain
(tick médian 1 409 ms, p95 1 889 ms [52 ticks, 0 contaminé]) mais trois trous empêchent de conclure :

1. **Fenêtre ×2 de 16 030 ms pour 2 images**, « reste » 15 991 ms. Nico avait quitté la fenêtre
   (copie du rapport) : la mesure ne sait pas que le jeu n'était plus au premier plan.
2. **À-coup ×2→×4 de 4 191 ms** pour ~10 ms de postes mesurés ; ×4 : « reste » 955 ms sur une
   fenêtre de 1 591 ms [n=1].
3. **Tick client 3 226 ms contre 2 062 ms serveur** [n=1] : ~1,2 s hors moteur, non ventilées.

Règles Nico : « l'outillage prime » ; « si le rapport ne suffit pas à conclure, enrichir le rapport ».

## 2. Constats au code (2026-12-15)

- « reste » = image − postes C# − GC − rendu CPU, **mais le rendu Godot n'est mesuré qu'au banc**
  (`ViewportSetMeasureRenderTime`, `world/WorldView.PerfMesure.cs`) : en F5 normal, le rendu CPU est
  DANS le « reste ».
- Aucune trace de perte de focus ni de fenêtre réduite.
- `core/SimBridge.cs` chronomètre déjà le step (`StepPipeMs`, `StepParseMs`, `StepOctets`) ; seul le
  banc accéléré les lit. `SimBridge.cs` est à 354 LDC (zone de vigilance) : tout ajout va en partial.
- Le tick serveur (`tools/simserver/commands.py` `cmd_step_week`) chronomètre `engine` seul : la
  **sérialisation du snapshot n'est mesurée nulle part**.
- **Appels synchrones au pont depuis le fil principal** (Observer, Palette, SaisirOutil, PrendreColis…)
  partagent le verrou d'I/O avec le step en vol : le fil principal peut attendre jusqu'à un tick entier.
  Hypothèse forte pour le trou 2, non prouvée — c'est ce que l'outillage doit trancher.

## 3. Décisions

| # | Décision | Raison |
|---|---|---|
| D1 | **Fenêtres « hors jeu »** (focus perdu, fenêtre réduite) marquées, **exclues** des médianes/percentiles/pires fenêtres/à-coups, **listées à part** (nombre, durée cumulée) — comme les ticks contaminés. | Une mesure faite quand le jeu n'est pas affiché ne dit rien du jeu. (Nico : OK) |
| D2 | **Mesure du rendu Godot allumée en permanence**, avec garde : le banc mesure son coût ; si > 1 ms/image au PC [à lire au rapport], repli sur « allumée 1 s après un changement de palier + fenêtres déjà lentes ». | Sans elle, le « reste » mélange rendu et inconnu. (Nico : OK) |
| D3 | **Attente du pont sur le fil principal** = nouveau poste mesuré (temps passé bloqué dans un appel synchrone, verrou compris). | Tranche l'hypothèse des appels synchrones. |
| D4 | **« reste » ventilé** : (a) attente du pont, (b) temps hors `_Process` de WorldView (moteur Godot : rendu, entrées, attente pilote/vsync), (c) **CPU du processus Godot** pendant la pire image (calcul ↔ attente). | Distinguer « ça calcule » de « ça attend ». |
| D5 | **Tick client ventilé** : moteur (serveur) / sérialisation (serveur) / transport (pipe − moteur − sérialisation) / parse (client) / octets. | L'écart de 1,2 s devient lisible. |
| D6 | **Banc VM de validation** : gel simulé (attente synchrone forcée) et perte de focus simulée → le rapport doit attribuer chacun au bon poste. | Un outil de mesure se vérifie avant d'être cru. |

Hors périmètre : **corriger** les gels (ce sera un sprint perf après lecture du nouveau rapport) ;
la croissance des plantes / le bambou traçant (dette séparée).

## 4. Tronçons

① pont — chrono sérialisation + octets ; ② vue — fenêtres hors jeu ; ③ vue — ventilation du reste +
tick client + rendu permanent ; ④ banc VM + §F5 + clôture. Golden intact partout.
