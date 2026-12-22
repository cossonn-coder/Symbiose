# ⑥ Vue Godot, clôture et recette F5

## Objectif
On cueille, on voit partir ce qu'on a pris, on le retrouve sur l'étagère.

## Existant vérifié
- Désignation : `world/WorldView.Recolte.cs`, `visuals/PlantRenderer.FruitMur.cs` ; envoi : `world/WorldView.ActionDispatch.cs`.
- Pièce : `world/PlacesAppentis.cs`, `world/PlacesPiece.cs` (bulles, menus ; `Cle` décide quand la pièce se redessine), `world/PieceInterieure.cs`.
- Les herbacées sont dessinées par ports (`visuals/PlantRenderer.Port*.cs`), sans segments au moteur ; plantes précuites et mises en cache : la clé de cache
  doit changer quand un brin est pris.

## À faire
1. `recolter` envoie le fruit ou le brin visé. Une grappe dessinée peut représenter plus de fruits qu'elle n'en montre : le dessin doit se vider avec le
   nombre, et le dernier fruit parti ne laisse rien.
2. Brins : le brin cliqué disparaît, les autres restent, il repousse. Faire correspondre les tiges du port aux places du moteur. Port où c'est impossible :
   le dire dans `00_etat.md` et réduire le pied en proportion.
3. Étagères dans la pièce : contenants, bulles du pont, menu à partir des verbes donnés par le pont. La vue ne décide rien.
4. Retour du geste en mots, déjà fait par le pont : vérifier qu'il s'affiche en entier.
5. Automate : sa récolte joue l'icône sur la plante, le fruit part aussi du dessin ; son onglet dit les gestes de réserve en français correct.
6. `dotnet build Symbiose.csproj` vert, 0 avertissement. Captures `tools/capture_vm.sh` : pommier avant / après, basilic avant / après, étagère garnie, lot gâté.
7. Clôture : `DETTE.md` (D137 : sprint 1 clos, restent sprints 2 et 3 ; dette neuve « vrais fruits comptés pour poivron, haricot, myrtille »),
   `docs/joueur/gestes/backlog_gestes.md` et `journal_gestes.md`, `BACKLOG.md` si le sujet y figure, `journal.md` + entrée.

## Recette F5 (à recopier dans `00_etat.md`)
1. **Dans les Paramètres, couper « Vigueur infinie (test) »**, puis ouvrir le banc `recolte_gardee`.
2. Cliquer une pomme mûre : elle quitte l'arbre. La même ne se cueille pas deux fois.
3. Cliquer une branche de basilic : celle-là disparaît, pas les autres. Elle repousse en quelques semaines.
4. Cueillir une carotte, puis du blé : la plante est partie.
5. Ouvrir l'appentis : tout est sur les étagères, chaque sorte se reconnaît.
6. Manger une pièce, en faire sécher un lot, prendre les graines d'une tomate, porter le lot gâté au compost.
7. Laisser passer quelques semaines : les fraises se gâtent avant les pommes, cela se voit sans lire.
8. Allumer l'automate et laisser passer une saison : il cueille, les étagères se remplissent, les lots gâtés partent au compost.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/gestes/conception_recolte_gardee.md` (§3 = ce sprint ; §4-§5 hors périmètre).
- **Prérequis** : `sprint_economie_vigueur` (D192) CLOS côté code. Sinon s’arrêter et le dire.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` ; `golden_hash.txt` INCHANGÉ, aucun re-figeage prévu. `python3 -m tests.test_vigueur` aussi.
- Zéro RNG ; aucune modification du tick écologique ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Taille : `tools/compte_ldc.py`. `gestes.py`, `serialize.py` et `boucle.py` (moteur) sont déjà entre 300 et 400 : code neuf dans des modules neufs.
- Les repères « vérifié » datent du 2026-12-22, avant D192 et l’eau de l’arrosoir : refaire le `grep` avant de s’y fier.
- Tout chiffre mesuré porte sa limite entre crochets, collée au chiffre. Commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas embarquer le travail d’une autre session.
