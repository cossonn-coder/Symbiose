# 03 — Maj+C copie une page (vue C#, golden INCHANGÉ)
Point d'entrée : `world/WorldView.PerfReport.cs` (copie à la ligne 166), pont `core/SimBridge.cs`.
- **Maj+C** : le presse-papier reçoit le résumé du 01 ; le détail entier part dans un fichier horodaté, dont le chemin est écrit à la fin du résumé. Rien n'est perdu : si l'écriture échoue, copier le détail comme avant et le dire.
- **Maj+C, page « sous-sol » du 02** : copiée à la suite du résumé, une ligne vide entre les deux. Le brut (JSON) part dans un second fichier, même nom, à côté du détail : c'est lui que lit `tools/comparer_parties.py`.
- **C et Z** : même contenu, plus le commit et la date dans l'en-tête ; mémoire du moment et tailles des listes à côté du pic.
- Le fichier ne doit pas entrer dans git.
- **Le témoin en haut à droite de l'écran** (`WorldView.Hud.cs:151`) affiche `WorldView.Build`, un texte écrit à la main et figé au 2026-10-26 : le 30/12, Nico l'a pris pour la version qui tourne. Y mettre le commit et la date de lancement du point 3, à la place de ce texte ; pareil pour la ligne de console (`WorldView.cs:205`).
## Preuve
`dotnet build Symbiose.csproj` sans erreur ni avertissement neuf ; un essai sans écran si possible. F5 de Nico : Maj+C, coller, ouvrir le fichier indiqué.
