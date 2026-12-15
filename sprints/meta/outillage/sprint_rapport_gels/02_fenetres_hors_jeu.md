# ② Vue — fenêtres « hors jeu » (focus perdu / fenêtre réduite) (D154 D1)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/meta/outillage/conception_rapport_gels.md`.

## Objectif
Quand la fenêtre du jeu perd le focus ou est réduite, les mesures d'image ne disent rien du jeu (cas réel :
fenêtre ×2 de 16 030 ms / 2 images pendant que Nico copiait le rapport). Les **marquer, les exclure** et
les **lister à part**, comme le serveur le fait pour les ticks contaminés.

## Intention
- Détecter : notifications Godot de focus de la fenêtre (`NotificationApplicationFocusOut/In`,
  `NotificationWMWindowFocusOut/In`) et mode de fenêtre réduite (`DisplayServer.WindowGetMode`). Vérifie
  lesquelles arrivent bien avec ANGLE/Windows d'après la doc Godot 4.6 ; garde les deux si doute.
- Une fenêtre de mesure (~1 s) touchée, même en partie, par un état hors jeu est « hors jeu ». Idem pour
  une fenêtre d'à-coup de zoom.
- Exclusion : moyennes, médianes, p95, « pire fenêtre » par palier (`WorldView.PerfPaliers.cs`,
  `WorldView.PerfPalierCause.cs`), à-coups (`WorldView.PerfAcoups.cs`), distribution du banc
  (`WorldView.PerfMesure.cs`). Lis ces 4 partials pour trouver les accumulateurs.
- Rapport C (`WorldView.PerfReport.cs`) : une ligne « hors jeu : N fenêtres, X s cumulées (focus perdu
  ×a, réduite ×b) » par palier ou globale, au choix le plus lisible.
- Nouvelle responsabilité → nouveau partial (ex. `WorldView.PerfHorsJeu.cs`), commentaires pédagogiques
  (Nico débute en Godot/C#).

## NE PAS
- Pas de Python, pas de pont. **Golden inchangé.** Ne pas mettre le jeu en pause sur perte de focus
  (hors périmètre).

## Vérif : `dotnet build Symbiose.csproj` vert. F5 : quitter la fenêtre pendant une partie → la fenêtre
apparaît en « hors jeu » et plus dans les pires fenêtres.
