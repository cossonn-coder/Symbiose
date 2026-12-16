# ① Inventaire des outils — moteur + pont

## Objectif
Retour F5 de D149 (Nico) : un outil ramassé **reste sur soi**. Fin du « reposé au sol en changeant de geste »
et du « cliquer l'objet puis l'effet ». Doc §2 (I1-I5).

## Existant vérifié (2026-12-16)
- `data/code/sim/outils_objets.py` : lieux `jardin` / `atelier` / `main` / `boite` ; `saisir` repose
  d'abord l'outil tenu (`reposer`) ; `reposer` renvoie l'outil à `retour` ; `noter_usage` fixe `retour =
  jardin` au point du dernier geste ; `refus_outil` exige `lieu == "main"` ; `ramasser_pour` (automate).
- `data/code/sim/outils_usure.py` : `ABRIS = ("atelier", "boite")` ; `tick_usure_outils` saute les abris
  pour le volet « dehors » (rouille, pourriture).
- `sim/atelier_construire.py` (~l. 84) et `outils_usure.affuter` exigent `lieu == "atelier"` ;
  `sim/catalogue.py` (~l. 141) met l'outil pris au colis « en main » et range l'ancien à `atelier`.
- Pont : commandes `saisir_outil`, `reposer_outil`, `ranger_outil` (`tools/simserver/`), bloc
  `player.outils` (`bloc_outils`).
- Panier : compteur `game_state["appentis"][player]["paniers"]` (`sim/appentis.py`), pas un objet-outil.

## À faire
1. **Lieu `porte`** : un outil sur soi. **Au plus un** des portés est `main` (l'actif) ; les autres sont
   `porte`. `refus_outil` accepte l'outil s'il est `main` **ou** `porte` — et dans ce cas l'outil
   devient l'actif (le geste l'arme, sans coût). Garder `main` comme « l'actif » pour ne pas casser la vue
   ni l'usure (`noter_usage`).
2. **Capacité** : `CAPACITE_BASE = 2` (placeholder F5) ; `+1` si `paniers ≥ 1` ; prévoir un point
   d'extension lisible pour la brouette (sprint ④ : +3) — une fonction `capacite(game_state, player)`.
   Compte = outils `main` + `porte`. `saisir` d'un outil au sol/rangé quand c'est plein → refus sans
   Vigueur, message « les mains pleines ».
3. **Plus de reposé automatique** : `saisir` ne repose plus rien ; l'ancien actif passe `porte`.
   **`poser_outil {outil, x_cm, y_cm}`** (geste volontaire, 0 Vigueur) : l'outil (porté) retombe `jardin` au
   point donné. `reposer` (et la commande `reposer_outil`) : garder pour compatibilité mais il ne doit plus
   être appelé par la vue au changement de geste (la vue est au ②) — le documenter comme obsolète.
4. **Ranger** : range l'outil désigné (paramètre `outil` optionnel, défaut l'actif) à l'abri ; coût
   inchangé (`COUT_RANGER`). Les gestes `affuter` / `construire` exigent toujours l'outil RANGÉ (inchangé).
5. **Usure** : `porte` (et `main`) = pas de volet « dehors » (ajouter à la logique d'abri du tick, sans
   toucher à l'usure à l'effort `user_au_geste`). L'outil **posé au jardin** rouille comme avant.
6. **Catalogue** : à la prise d'un colis, l'outil va `porte` si la capacité le permet, sinon à l'abri
   (`atelier`) — plus de rangement forcé de l'actif.
7. **Automate** (`ramasser_pour`) : prend l'outil s'il y a de la place, sinon pose l'outil porté le moins
   récemment utilisé à l'abri (pas de blocage de l'automate).
8. **Pont** : `player.outils[*].lieu` peut valoir `porte` ; `player.capacite_outils` (nombre, lu par la vue
   pour dessiner les cases d'inventaire — pas un HUD chiffré) ; commande `poser_outil`. Bump version.
9. **Tests** : adapter `tests/test_outils_objets.py` (saisir ne repose plus, capacité, poser, panier +1,
   usure du porté) ; suites outils/usure/catalogue/appentis/atteignabilité/acces_gestes + `test_sim_server`
   vertes.

## Ne PAS faire
Toucher l'usure à l'effort, les recettes, la boîte aux lettres ; créer la brouette (sprint ④) ; la vue.

## Golden
Intact (opt-in : `outils_objets` n'existe qu'en `full`/`propre`).
## Cadre commun (à respecter, tous tronçons)
- Lire d'abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/outils/conception_atelier_eau.md`
  (section citée), et pour le socle outils `docs/joueur/outils/conception_outils_incarnes.md`.
- **Golden** : `cd data/code && python3 -m tests.test_golden` doit passer **INCHANGÉ** (aucun re-figeage
  prévu). Tout état neuf est **opt-in** : créé seulement en monde `full`/`propre` (pont `cmd_init`,
  `tools/simserver/commands.py` ~l. 222, même périmètre que la ceinture et les outils-objets). Sans état →
  comportement d'avant au bit près (smoke, bancs, tests de façades).
- **Interdits** : pas de DeepSeek ; **ne jamais lancer `test_epaisseur_500ans`** ; zéro RNG (hash du seed) ;
  aucun bonus/malus direct sur une plante (effets par les champs du milieu) ; pas de chiffre en HUD primaire.
- **Taille** : `tools/simserver/serialize.py` (~346 LDC) et `tools/simserver/actions.py` (~321),
  `core/SimBridge.cs` (~354) sont en 🟡 → le code neuf va dans des **modules neufs** (patron
  `tools/simserver/appentis_pont.py`, `core/SimBridge.Outils.cs`) ; compter avec `tools/compte_ldc.py`.
- **Pont** : bump `ENGINE_VERSION` (`tools/simserver/version.py`, commentaire de version en tête) + les
  tests de version `tests/simserver/*`. Le golden ne voit pas le pont : vérifier par **snapshot JSON HEAD vs
  après** (monde `full`, seed 42, quelques semaines) **hors clés neuves** = identique.
- **C#** : `dotnet build Symbiose.csproj` vert, 0 avertissement ; le F5 visuel est à Nico. Banc VM :
  `tools/capture_vm.sh` (voir `-X` outils, `-b full`).
- Fin de tronçon : mettre à jour le `00_etat.md` (verdict, mesures, écarts au kickoff), commit.
