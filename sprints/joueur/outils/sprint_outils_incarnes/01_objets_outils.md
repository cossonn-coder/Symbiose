# ① Objets-outils — l'outil devient un objet à saisir (moteur + pont)

**Lire d'abord** : `CLAUDE.md`, `00_etat.md` (ce dossier), `docs/joueur/outils/conception_outils_incarnes.md`
§1-§2 et §7 (pont). Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Objectif
Aucun outil au départ. Tout geste qui n'est pas « à mains nues » exige son **outil EN MAIN** (en plus du savoir
déjà exigé). Les outils ont un **lieu** (jardin / atelier / main / boite) ; arrosoir, sécateur et bêche sont
posés au jardin au départ ; on les saisit, les repose, les range.

## À faire
1. **Registre** (`sim/outils.py`) : pour chaque outil, `gestes` servis, `pieces` (préparées pour le ②, pas
   d'usure ici), `provenance` (`jardin` / `catalogue` / `atelier`). Ajouter **arrosoir**, **bêche**,
   **grelinette** (commandée), **composteur** (commandé, objet de pose : vérifier au code quel geste le pose
   aujourd'hui, `poser_bac` probablement, et le lier sans changer ce geste). Lister au code tous les verbes qui
   devraient demander un outil (table §2.2 du doc = indicative) ; un verbe sans outil plausible reste aux mains.
2. **`GESTES_BASE`** (`sim/actions/deblocage.py`) → mains nues : `planter, recolter, manger, ecraser, deraciner,
   pincer, arracher, glaner, favoriser_auxiliaire`. `arroser, becher, grelinette, creuser, drainer` en sortent :
   ils restent OUVERTS au savoir (ils ne demandent aucune maîtrise) mais exigent leur outil en main. Choisir la
   forme la plus simple qui garde `geste_ouvert` honnête pour la palette (ex. : savoir ouvert + outil requis =
   deux informations distinctes exposées au pont).
3. **État** `game_state["outils_objets"][player][outil] = {lieu, x_cm, y_cm, pieces…}` (nom libre, JSON lisible),
   créé à l'initialisation d'un joueur. **Outils de départ** posés au jardin à quelques mètres de la maison,
   position par hash du seed (aucun RNG vivant), jamais sous la maison ni hors du monde. Posséder = poser aussi
   le marqueur `posseder_*` existant (la chaîne de savoir reste intacte). Pour ce tronçon, l'achat à l'Atelier
   (`acquerir_outil`) **reste en place** ; il livre l'outil au lieu `atelier`. Le ④ le remplacera.
4. **Gestes** saisir (au jardin : clic sur l'objet ; à l'atelier : depuis la palette), reposer (au point du
   dernier clic du geste de l'outil), ranger (→ atelier, coût FAIBLE). Un seul outil en main. Saisir : 0 Vigueur.
5. **Gate** : un geste à outil sans cet outil en main est **refusé sans dépense de Vigueur**, avec un message
   métier distinct (« pas l'outil en main ») exploitable par la vue. Placer le contrôle là où il précède la
   dépense : vérifier au code le chemin `tools/simserver/actions.py:_do_action` → gestes → `cout_action`.
6. **Pont** : bloc `player.outils` (id, lieu, position, provenance), commandes `saisir_outil`, `reposer_outil`,
   `ranger_outil` ; version du pont montée (`tools/simserver/version.py`, entrée commentée comme les autres) ;
   suites de test qui comparent la version mises à jour.
7. **Automate et bancs** : `tools/jardinier_auto` ramasse ses outils (ou les reçoit d'office par un drapeau
   explicite) ; les bancs (`tools/banc_*.py`, `tools/bancs/`) et les ops debug qui armaient des gestes posent les
   outils en main d'office. Aucun banc existant ne doit casser silencieusement : lancer ceux que le grep montre
   affectés.

## Tests
Suite neuve `tests/test_outils_objets.py` : départ (3 outils au jardin, position déterministe par seed, 2 seeds
différents → positions différentes), saisir/reposer/ranger, gate (refus sans Vigueur dépensée), mains nues
toujours possibles, marqueur `posseder_*` posé. Suites touchées vertes (déblocage, outils, pont, automate…).

## Golden
`python3 -m tests.test_golden` → **inchangé** (`bce813af…`). Couche joueur seulement.

## NE PAS
Pas d'usure (②), pas d'appentis (③), pas de catalogue ni de boîte (④), pas de C#. Ne pas supprimer de code
(règle Nico : conserver ; marquer obsolète en commentaire si besoin).

## Fin
Mettre à jour `00_etat.md` (tableau des tronçons + §① : formes choisies, écarts au kickoff, chiffres).
