# sprint_relief_geologie — état (D158, CONCEPTION EN COURS)

**Phase** : A — **EN PAUSE depuis le 2026-12-16** (Nico : « on va pas faire ça tout de suite »,
lot 1 resté sans réponse). Rien de figé. Nom de sprint provisoire.
Étude à lire : `docs/champs/topologie/etude_geologie_erosion.md`.

## Constats vérifiés au code (2026-12-16)
- `altitude` = micro-relief PAR TUILE (`init_eco`, hash `tile_id+"_alt"`, 20±20 cm),
  ruissellement intra-tuile ; bord de tuile = exutoire (`s_voisin = 0`,
  `fields/ecofields/ruissellement.py`) → une altitude macro absolue (+300 cm)
  ferait aspirer toute l'eau par les bords : il faudra un exutoire RELATIF.
- Ceinture D73 = 4 secteurs scalaires tirés au hash (`fields/peripherie.py`,
  `generer_ceinture`) ; falaise dérivée d'une rivière voisine ; posée seulement en
  `full`/`propre` (`tools/simserver/commands.py:222`).
- **Golden** : `tests/test_golden.py` construit ses tuiles par `init_eco` direct,
  sans ceinture → un relief posé seulement en `full`/`propre` laisse le golden
  INTACT (D158 prévoyait un re-figeage : inutile).
- Vue : projection unique `WorldView.WorldToScreen(x,y)` (iso 2:1, 4 rotations,
  `PxPerCmZ` 0,39 px/cm), 100 appels dans 59 fichiers ; relief par plot déjà
  extrudé (`WorldView.Relief.cs`, `ReliefRisePx`, 6 appels) ; falaise =
  `DecorLayer.Roche.cs` (grille de blocs procédurale → « briques ») ; couche
  `DecorLayer.Devant.cs` existe (avant-plan).

## Recommandations soumises à Nico (en attente)
- Méthode « profil d'équilibre construit » (strates + tracé + incision + vallons +
  talus), pas de simulation d'érosion itérative.
- Le relief vit DANS la projection : `WorldToScreen` lit la hauteur du sol → les
  100 appelants montent avec le terrain sans être touchés ; `ScreenToWorld`
  (clic) à inverser sur le relief.
- Ceinture = lecture du relief (scalaires D73 conservés, dérivés).
- Sol des tuiles par la place (alluvions/colluvions/plateau) : option, tronçon à part.

## Questions ouvertes (lot 1, posées le 2026-12-16)
1. Jardin : terrasse en pente douce (reco) ou vraiment vallonné ?
2. Cadrage du relief qui passe devant le jardin (rotations caméra) ?
3. Variété : la graine tire la géologie (reco) ou toujours calcaire + falaise + rivière ?

## Découpage pressenti (non arbitré)
① relief moteur pur (non branché) → ② ceinture dérivée du relief → ③ jardin sur
la terrasse (+ exutoire relatif) → ④ pont (carte de hauteurs à l'init) →
⑤ vue : projection en relief + maillage terrain + avant-plan → ⑥ vue : falaise
type Buoux, vallons, rivière/chemin/ouvrages/coins reposés, bancs F5.
Perf : génération seule (~0,3 s estimé [non mesuré]), tick inchangé.

## §REPRISE
À la reprise (sur demande de Nico seulement) : reposer le lot 1. Lire `CLAUDE.md`, ce fichier, l'étude. Attendre/relire les réponses de Nico au
lot 1, les reporter ci-dessus, puis lot 2 (sol par la place ? masque d'horizon ?
emprise de calcul ?) → accord → phase B.
