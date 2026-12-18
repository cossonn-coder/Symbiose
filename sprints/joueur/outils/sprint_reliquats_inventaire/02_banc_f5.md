# ② Banc + §F5 — voir les règles R1 à R4 avant le F5 de Nico

Conception : `docs/joueur/outils/conception_reliquats_inventaire.md`. Golden **intact**
(`bce813af…`). Pas de DeepSeek. Ne JAMAIS lancer `test_epaisseur_500ans`.

## À faire
1. Étendre le banc d'inventaire (`world/WorldView.BancInventaire.cs`, joué par
   `tools/capture_vm.sh -b full -X DIR`) avec des plans qui montrent :
   - mains libres, souris sur un outil posé → l'outil surligné (et lui seul) ;
   - outil ramassé → curseur = l'outil, geste principal armé (palette) ;
   - sécateur en main, clic sur un outil posé près d'une plante → l'outil reste au sol ;
   - clic droit puis clic gauche sur cet outil → ramassé ;
   - inventaire plein, clic sur un outil → image(s) de l'animation « retombe », outil toujours au sol.
2. **Lire les PNG** avant de conclure ; corriger ① si un plan contredit R1-R4.
3. Écrire le §F5 dans `00_etat.md`, puis passer le sprint « CLOS côté code » : `DETTE.md` (D172 :
   (a)(b) closes côté code, F5 attendu), `BACKLOG.md`, entrée de journal (`journal/` + index
   `journal.md`).

## Vérifications
`dotnet build Symbiose.csproj` vert, 0 avertissement ; golden inchangé ; `tools/compte_ldc.py`
sur les fichiers touchés.

## §F5 (à reporter dans 00_etat)
1. Survoler un outil posé, mains libres : il s'allume. Survoler la boîte / l'appentis : idem.
2. Cliquer l'outil : il est en main, le curseur EST l'outil, son geste est armé.
3. Cliquer une case d'inventaire : même effet ; le glisser-déposer marche toujours.
4. Sécateur en main, cliquer sur un outil posé près d'une plante : coup de sécateur, l'outil reste au sol.
5. Clic droit, puis clic gauche sur l'outil : il est ramassé.
6. Inventaire plein, cliquer un outil : il se soulève et retombe à sa place.
