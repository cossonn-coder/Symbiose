# Sprint MINI-JEUX DE L'ATELIER (D185, 4ᵉ et dernier sprint) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§5). **Préalable :
`sprints/rendu/splatting/sprint_interieur_atelier/` CLOS** (actions avec paramètre `q`, pièce de l'atelier, point
d'entrée « action → mini-jeu → q »). Golden `bce813af…` **intact à tous les tronçons**. Pas de DeepSeek.
Jamais `test_epaisseur_500ans`.

## Décisions clés (Nico, 2026-12-20)
- Chaque action d'entretien / construction = un **mini-jeu** ; la vue en tire **`q ∈ [0,1]`**, le moteur applique
  (déterministe : le geste est un paramètre). Retour VISUEL, aucune jauge ni chiffre.
- **L'adresse compte** : angle, force, régularité, couverture, juste emploi. Résultat continu, **jamais de dégât**.
- **La main apprend** : tolérance par action qui s'élargit à la répétition ; maîtrise haute → **geste sûr** en 1 clic.
- Affûter : médaillon EN COUPE, **x = glisser, y = angle, vitesse = force** ; **angle cible par outil** (≈15° lames
  fines, 20-25° serpe/coupe-branches, 25-35° hache/bêche/pioche). Tuteur : branche droite de bonne grosseur,
  **ébrancher au ras**, **appointer la base**.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_main.md` — main qui apprend, geste sûr, pont | **FAIT** (2026-12-21, golden intact, non commité) |
| ② | `02_affuter.md` — médaillon pierre + meule (abri et atelier) | à faire |
| ③ | `03_emmancher.md` — étau, plane, maillet, cheville | à faire |
| ④ | `04_gratter_huiler.md` — brosse + pinceau | à faire |
| ⑤ | `05_panier_tuteur.md` — tresser ; choisir, ébrancher, appointer ; clôture §F5 de la série D185 | à faire |

## §① — fait (2026-12-21)
**Clés de pont réelles (0.6.46)** :
- `player.mains` = `{action: {tolerance, sur_possible}}`, les sept actions toujours présentes : `affuter_pierre`, `affuter_meule`, `emmancher`,
  `derouiller`, `huiler`, `panier`, `tuteurs`. Main neuve = `{1.0, false}` ; `tolerance` monte jusqu'à 2,5 (jamais affichée).
- `affuter`, `construire`, `derouiller`, `huiler` acceptent `sur?` (booléen, défaut `false`). Acquis → `q` ignorée, vaut 1. Pas acquis →
  `applied: false`, « ta main n'est pas encore assez sûre pour ce geste », sans dépense. Non booléen → `ok: false`.
- Recettes de `construire` → actions : `manche` → `emmancher`, `panier` → `panier`, `tuteurs` → `tuteurs`.

**Moteur** : `sim/mains.py` (neuf) ; `sur` dans `outils_usure.affuter`, `etabli.derouiller` / `huiler`, `atelier_construire.construire`. État
`game_state["mains"][player][action]` = entier, écrit seulement par une action réussie. Pont : `etabli_pont.bloc_mains`, `lire_geste`.

**Objets de maîtrise** : affûter, emmancher, dérouiller, huiler → technique NEUVE `entretien-des-outils` (fiche en 3 niveaux ; `pierre-à-aiguiser` et
`meule` sont des objets, pas un savoir-faire) ; panier → `vannerie` ; tuteurs → `taille` (ébrancher et appointer, déjà apprise au jardin).
Chaque réussite crédite cet objet du poids d'un geste au jardin (0,34).
**Placeholders F5** : tolérance 1 + 1,5 × (1 − e^(−n/8)) ; geste sûr au palier 3 = 18 gestes du savoir-faire, toutes actions d'entretien confondues.

**Vérifié** : golden `bce813af…` INCHANGÉ ; `tests/test_mains.py` (neuf) 40/40 ; `test_sim_server` 414/414 ; 26 autres suites voisines vertes ; `dotnet build` vert.
LDC : `mains.py` 29 ; `serialize.py` 363 (🟡, +1, pré-existant) ; le reste ≤ 236. Pas vérifié : rien en vue (aucun C#), calibrages non sentis.

### Écarts au kickoff
- **« Main très exercée, n ≥ 40 » NON codé** : règle sans effet. Chaque geste crédite aussi la maîtrise, donc le palier 3 arrive toujours avant
  (18 gestes). Elle ne servirait que si le palier passait à 4 (42 gestes) ou si le poids baissait.
- **Les tuteurs ne se taillent qu'UNE fois** par avatar (marqueur `posseder_tuteurs`, d'avant) : leur tolérance restera à 1 et la répétition n'y
  apprend rien. Un bon tailleur a le geste sûr dès cette unique botte.
- Le savoir-faire d'entretien est partagé : qui n'a fait qu'huiler 18 fois a aussi le geste sûr à l'affûtage. À juger au F5.
- Une action inutile (huiler un manche déjà huilé) exerce la main ; elle coûte sa Vigueur, donc laissé ainsi.

### À savoir pour ②
- Aucun C# touché : `SimBridge.Affuter` / `Construire` / `Derouiller` / `Huiler` n'envoient pas encore `sur`.
- `sur_possible` vrai → proposer le geste sûr À CÔTÉ du mini-jeu ; faux → ne pas le montrer (le moteur refuse de toute façon).
- `tolerance` multiplie la LARGEUR de la fenêtre (angle, force, rythme), pas `q`. Relire `player.mains` à chaque jeu : elle bouge à chaque réussite.
- Le geste sûr ne sauve pas le mauvais emploi : bêche à la pierre = lame à 0,7, même sûr.
- Angles cibles : `player.etabli.angles_deg` ; emploi : `player.etabli.emploi`.

## REPRISE
① fait. Lancer ② (`02_affuter.md`) : lire « Clés de pont » et « À savoir pour ② » ci-dessus, puis §④ de `sprint_interieur_atelier/00_etat.md`
(`GestesEtabli.Jouer` ; `Choix.Appel` est synchrone, un mini-jeu dure).
