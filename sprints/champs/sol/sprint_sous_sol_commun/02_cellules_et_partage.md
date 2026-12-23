# 02 — Les cellules du monde et le partage (golden re-figé, annoncé)
**But** : les racines puisent en cellules du monde, denses au pied, et toutes les plantes sont servies ensemble. Modèle et chiffres : conception, points 1 à 4.

## Où
Paquet neuf `data/code/fields/sous_sol/`, qui n'importe JAMAIS `sim` :
- `cellules.py` : l'index du monde, les cellules hors tuile créées à la demande, la maison interdite, `racines_de(plante, eco)` → liste `(cellule, poids)` gardée tant que `(x_cm, y_cm, rayon)` ne change pas ;
- `service.py` : reçoit les demandes additionnées, écrit une seule fois par cellule, rend la part servie.
Dans `sim/engine/`, un fichier neuf calcule la demande de chaque plante et remplace la boucle d'`_apply_uptake` pour les tuiles.
L'état vit dans `game_state` (listes et dictionnaires simples, prêts pour le JSON), créé à la première semaine s'il manque : golden, bancs et tests montent leur monde sans lui.

## Règles
- **Même origine pour plusieurs tuiles** (défaut des tests) : l'index le détecte et isole ces tuiles, chacune dans son repère, sans allée ni voisine. Test dédié.
- **Demande** : reprendre à l'identique les facteurs de `UptakeMixin.plant_uptake` (asphyxie, structure, campagnol, lumière, sécheresse, transpiration, microbiome, pH, épaisseur, mycorhize sur P), avec
  `share` remplacé par le poids de la racine. `plant_uptake` RESTE pour les pots (`world/container.py`) et n'est pas modifié. Mettre les facteurs communs dans une fonction partagée plutôt que de les recopier.
- **Faim d'azote** : la part immobilisée par le bois frais n'est pas servie, comme aujourd'hui.
- **Nourriture ressentie** : `sim/nutrition_plante.py` lit les mêmes `(cellule, poids)`, chaque cellule rapportée à l'équilibre de SA terre. Hors tuile, équilibre de la terre × facteur du côté.
- **L'eau ressentie** reste lue au pied (`eau_percue`) : elle change au sprint suivant.
- **Carnivore, stades sans besoin** : inchangés.
- Une ligne de journal par plante, au format actuel ou plus court.

## Golden
Il BOUGE : le partage simultané et les racines denses au pied changent chaque prélèvement. Re-figeage annoncé ; dire de combien bougent plantes, stocks N, P, K et eau du smoke. Relancé deux fois : même empreinte.

## Preuve
- Tests neufs : même résultat quand on inverse l'ordre des tuiles et des plantes ; jamais plus servi que présent ; rien sous la maison ; une plante au bord vide la parcelle d'en face ; un pot ne change pas.
- `test_nourriture`, `test_eau`, `test_campagnol_uptake`, `test_confinement`, `test_trefle_cycle` verts, ou écart expliqué.
- Cinq ans, trois graines, contre le commit d'avant : plantes, arbres, tick. Attendu : prélèvement moins cher qu'avant, plantes du même ordre.

## À ne pas faire
Changer la levée (tronçon 04), les autres lecteurs de `root_plots` (tronçon 03), la recharge des minéraux des tuiles.
