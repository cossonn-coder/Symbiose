# ⑥ Vue Godot, clôture et recette F5

## Objectif
On cueille, on voit partir ce qu'on a pris, on le retrouve sur l'étagère.

## Existant vérifié
- Désignation : `world/WorldView.Recolte.cs`, `visuals/PlantRenderer.FruitMur.cs` ; envoi : `world/WorldView.ActionDispatch.cs`.
  `CibleRecolte` n'envoie que la plante. L'index du fruit existe déjà : `FindFruitNear`, comme pour `manger` (`target.fruit`). Sans fruit porté, le clic
  envoie la plante entière : c'est là que passent brins, carotte, blé et trèfle à quatre feuilles.
- Pièce : `world/PlacesAppentis.cs`, `world/PlacesPiece.cs` (bulles, menus ; `Cle` décide quand la pièce se redessine), `world/PieceInterieure.cs`.
- Les herbacées sont dessinées par ports (`visuals/PlantRenderer.Port*.cs`), sans segments au moteur ; plantes précuites et mises en cache : la clé de cache
  doit changer quand un brin est pris. Port : `CleDuPort` (`visuals/PlantRenderer.Ports.cs`), qui ignore aussi `Nombre` : l'y ajouter, sinon une grappe
  entamée garde son image. Arbre : `CleDeLArbre` (`PlantRenderer.CleStable.cs`) le compte déjà.
- `PlacesPiece.Cle` ne lit que outils, appentis, matériel et mains : y ajouter la réserve, sinon la pièce ne se redessine pas.
- Bancs de capture à reprendre (`tools/capture_vm.sh`) : `-E recolter` (clics fruit mûr, collet, fruit vert), `-C` (clic sur chaque fruit d'un port),
  `--interieur appentis` (`world/WorldView.BancPiece.cs` : ajouter des lots à `BlocPlein` et `BlocMele`), `-U ferme` (gestes de l'automate). Lancer celui de la
  pièce avant de commencer, pour savoir ce qui était déjà rouge.

## À faire
1. `recolter` envoie le fruit ou le brin visé. Une grappe dessinée peut représenter plus de fruits qu'elle n'en montre : le dessin doit se vider avec le
   nombre, et le dernier fruit parti ne laisse rien.
2. Brins : le brin cliqué disparaît, les autres restent, il repousse. Faire correspondre les tiges du port aux places du moteur. Port où c'est impossible :
   le dire dans `00_etat.md` et réduire le pied en proportion.
3. Étagères dans la pièce : contenants, bulles du pont, menu à partir des verbes donnés par le pont. La vue ne décide rien.
4. Retour du geste en mots, déjà fait par le pont : vérifier qu'il s'affiche en entier.
5. Automate : sa récolte joue l'icône sur la plante, le fruit part aussi du dessin ; son onglet dit les gestes de réserve en français correct.
6. `dotnet build Symbiose.csproj` vert, 0 avertissement. Captures `tools/capture_vm.sh -b recolte_gardee` : pommier avant / après, basilic avant / après, étagère garnie, lot gâté.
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
- **Prérequis** : `sprint_economie_vigueur` (D192), clos côté code, vérifié le 2026-12-31 (code, git, tests).
- **Chemins** : `sim/`, `plants/`, `tools/simserver/`, `tools/jardinier_auto/`, `tests/` et `bancs/` sont sous `data/code/` ; `tools/splat/`, `tools/capture_vm.sh`, `tools/compte_ldc.py`, `world/`, `visuals/` et `assets/` sont à la racine du dépôt.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` ; `tests/golden_hash.txt` (`5c8dec87…`) INCHANGÉ, aucun re-figeage prévu. `python3 -m tests.test_vigueur` aussi.
- Zéro RNG ; aucune modification du tick écologique ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Taille (`tools/compte_ldc.py`, code pur au 2026-12-31) : `serialize.py` 391, `simserver/actions.py` 334, `gestes.py` 329, `carnet.py` 326, `quetes.py` 324, `instance.py` 318, `PlantRenderer.cs` 318, `evenements.py` et `commands.py` 300. Code neuf dans des modules neufs ; dans ceux-là, le branchement seul.
- Repères relus au code le 2026-12-31 (pont 0.6.70, après l’epic Sous-sol et les petits correctifs).
- Tout chiffre mesuré porte sa limite entre crochets, collée au chiffre. Commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas embarquer le travail d’une autre session.
