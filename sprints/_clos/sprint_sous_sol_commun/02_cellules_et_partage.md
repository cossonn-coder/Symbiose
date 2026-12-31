# 02 — Les cellules du monde et le partage (golden re-figé, annoncé)
**But** : les racines puisent en cellules du monde, denses au pied, et toutes les plantes sont servies ensemble. Modèle et chiffres : conception, points 1 à 4.

## Où
Paquet neuf `data/code/fields/sous_sol/`, qui n'importe JAMAIS `sim` :
- `cellules.py` : l'index du monde, les cellules hors tuile créées à la demande, la maison interdite, `racines_de(plante, eco)` → liste `(cellule, poids)` gardée tant que `(x_cm, y_cm, rayon)` ne change pas ;
- `service.py` : reçoit les demandes additionnées, écrit une seule fois par cellule, rend la part servie.
Dans `sim/engine/`, un fichier neuf calcule la demande de chaque plante et remplace la boucle d'`_apply_uptake` pour les tuiles.
L'état vit dans `game_state` (listes et dictionnaires simples, prêts pour le JSON), créé à la première semaine s'il manque : golden, bancs et tests montent leur monde sans lui.

## Règles
- **Tuiles isolées** : des tuiles qui se chevauchent (même origine, défaut des tests), ou dont l'origine n'est pas un multiple de 50 cm (banc `stress_au_bilan`), sont isolées, chacune dans son repère, sans allée ni voisine.
  Détecter le chevauchement par les cellules, pas seulement par l'origine égale. Test dédié.
- **Maison** : emprise = `House.footprint_bounds`. Dans le monde complet aucune tuile n'est dessous, mais des bancs en ont (`foret_ports`, `houppiers`, `nucleation`, `ombre_mur`, `verger_mur`…), et `foret_ports` y a trois pieds
  plantés. Une plante dont le PIED est sous l'emprise garde les parcelles de sa tuile. Jamais de liste vide : au pire, la parcelle du pied.
- **Hors tuile** : dans le rectangle des tuiles, une allée ; au-delà, le côté de la ceinture (`game_state["ceinture"]`, `cote` 0 nord, 1 est, 2 sud, 3 ouest ; types `foret`, `riviere`, `falaise`, `prairie`, `friche`).
  Sans `ceinture` (golden, smoke, presque tous les bancs) : prairie.
- **Demande** : reprendre à l'identique les facteurs de `UptakeMixin.plant_uptake` (asphyxie, structure, campagnol, lumière, sécheresse, transpiration, microbiome, pH, épaisseur, mycorhize sur P), avec
  `share` remplacé par le poids de la racine. `plant_uptake` RESTE pour les pots (`world/container.py`) et des tests qui l'appellent directement : même signature, mêmes valeurs au bit près.
  On peut en sortir les facteurs communs dans une fonction partagée (plutôt que les recopier), à ce prix.
- **Faim d'azote** : la part immobilisée par le bois frais n'est pas servie, comme aujourd'hui.
- **Nourriture ressentie** : `sim/nutrition_plante.py` lit les mêmes `(cellule, poids)`, chaque cellule rapportée à l'équilibre de SA terre. Hors tuile, équilibre de la terre × facteur du côté.
  La calculer pour TOUT le jardin juste après le service, la garder sur la plante, la relire à la croissance (`croissance.py`, `facteur_nutrition`). Lue plus tard, elle dépendrait de l'ordre : la tuile voisine
  aurait déjà vécu sa seconde passe.
- **L'eau ressentie** reste lue au pied (`eau_percue`) : elle change au sprint suivant.
- **Carnivore, stades sans besoin** : inchangés.
- Une ligne de journal par plante, au format actuel ou plus court.

## Golden
Il BOUGE : le partage simultané et les racines denses au pied changent chaque prélèvement. Re-figeage annoncé ; dire de combien bougent plantes, stocks N, P, K et eau du smoke. Relancé deux fois : même empreinte.

## Preuve
- `tests/test_parasite.py` remplace `Engine._apply_uptake` par une enveloppe appelée tuile par tuile, pour imposer réseau et sol sec avant le prélèvement. Si la méthode n'est plus appelée ainsi, le test ne force plus rien
  SANS échouer pour autant : garder ce point d'accroche, ou adapter le test, et vérifier qu'il force encore.
- Tests neufs : même résultat du SERVICE quand on inverse l'ordre des plantes (le reste du tick dépend déjà de cet ordre dans une tuile) ; même jardin après quelques semaines quand on inverse l'ordre des tuiles ; jamais plus servi que présent ; rien sous la maison ; une plante au bord vide la parcelle d'en face ; un pot ne change pas.
- `test_nourriture`, `test_eau`, `test_campagnol_uptake`, `test_confinement`, `test_trefle_cycle` verts, ou écart expliqué.
- Cinq ans, trois graines, contre le commit d'avant : plantes, arbres, tick. Attendu : prélèvement moins cher qu'avant, plantes du même ordre.

## À ne pas faire
Changer la levée (tronçon 04), les autres lecteurs de `root_plots` (tronçon 03), la recharge des minéraux des tuiles.
