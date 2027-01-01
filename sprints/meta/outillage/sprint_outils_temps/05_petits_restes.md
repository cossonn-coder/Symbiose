# 05 — Les petits restes (EX-35 ; D80 a, D81, D201 i et l, D219 d, D36 b)
Lire `00_etat.md` et ces dettes dans `DETTE.md`. Cinq choses sans lien, petites.

1. **Panneau de l'automate** (`WorldView.Automate.cs`, `AutomateContent.cs`) :
   - C copie le panneau quand son onglet est ouvert ; fermé, C copie le rapport comme avant ; patron : `WorldView.PerfReport.cs` ;
   - onglet fermé et automate en marche : un signe à l'écran dit qu'il joue ;
   - Maj+A pousse l'objectif « tomate », qui meurt toujours tôt : prendre une cible qui réussit dans le monde ouvert (le basilic au banc), et le vérifier ;
   - 60 lignes ne suffisent pas en grand monde (`TRACE_MAX`, `automate_cmd.py`) : envoyer les entrées NEUVES de la semaine, toutes, et laisser la vue garder les siennes, en nombre borné. Mesurer le poids du snapshot avant et après. Le sprint des limites a pu changer ce journal : lire son compte rendu s'il est passé.
2. **`debug reset`** efface aussi les premières fois du carnet, `journal[joueur]["premieres"]` (D201 i).
3. **Feuilles pourpres** jamais vues (D201 l) : une capture de la sphaigne, une de la tomate et une d'un jeune arbre à ×2. Un défaut vu se corrige s'il est petit, sinon se note.
4. **Jouer plusieurs semaines d'un coup** (D36 b) : MESURE SEULE. Sur 52 semaines, monde `full`, graine 42 : temps du moteur, de la mise en JSON, du transport, de la vue. Écrire dans `00_etat.md` ce qu'on gagnerait, en part du total, et un conseil. Ne rien coder.
5. **Points pour la recette** dans `00_epic.md` : F12, les cartes, le panneau de l'automate.

## Critères
Golden inchangé, build vert, `test_automate_*` verts. `DETTE.md` : D138 (a), D45, D80 (a), D81, D201 (i)(l), D219 (d) fermées avec leur preuve ; D36 (b) avec son chiffre.
