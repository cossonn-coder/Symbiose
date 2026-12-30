# 02 — Maj+C copie une page (vue C#, golden INCHANGÉ)
Point d'entrée : `world/WorldView.PerfReport.cs` (copie à la ligne 166), pont `core/SimBridge.cs`.
- **Maj+C** : le presse-papier reçoit le résumé du 01 ; le détail entier part dans un fichier horodaté, dont le chemin est écrit à la fin du résumé. Rien n'est perdu : si l'écriture échoue, copier le détail comme avant et le dire.
- **C et Z** : même contenu, plus le commit et la date dans l'en-tête ; mémoire du moment et tailles des listes à côté du pic.
- Le fichier ne doit pas entrer dans git.
## Preuve
`dotnet build Symbiose.csproj` sans erreur ni avertissement neuf ; un essai sans écran si possible. F5 de Nico : Maj+C, coller, ouvrir le fichier indiqué.
