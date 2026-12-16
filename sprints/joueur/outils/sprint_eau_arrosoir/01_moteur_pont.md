# ① Eau de l'arrosoir — moteur + pont

## Objectif
Doc §6 (E1-E3). Aujourd'hui `arroser` a de l'eau illimitée ; l'arrosoir devient un contenant.

## Existant vérifié (2026-12-16)
- `sim/actions/gestes.py` ~l. 213 `arroser(game_state, player, eco, r, c, urgence, feuillage)` : écrit
  `eco.humidite += DOSE_ARROSAGE` (0,5, `fields/ecofields/constants.py` ~l. 327) × `facteur_eau`
  (`sim/outils_usure.py` ~l. 117 : arrosoir percé par la rouille livre moins).
- Ceinture : `fields/peripherie.py` (secteurs, type `riviere`, `ligne_eau`) ; gel/glace de la rivière lus
  par la vue (D155) — chercher l'état moteur correspondant (température de la semaine) avant de s'en servir.
- Patron de position au hash : `sim/boite_aux_lettres.py`, `sim/outils_objets.position_depart`.
- Automate : `ramasser_pour` + exécution des gestes (`execution.executer`).

## À faire
1. **Contenance** : l'objet arrosoir porte `eau` ∈ [0, `CONTENANCE` 4] (doses). Créé plein. `arroser`
   (mondes à outils-objets seulement) consomme 1 dose ; à vide → refus SANS Vigueur, `refus =
   "arrosoir_vide"`. La rouille (`metal` bas) **fuit** : −1 dose par semaine au tick d'usure si métal <
   seuil rouille, en plus de `facteur_eau`.
2. **Puits** (module NEUF `sim/puits.py`) : position au hash du seed, à 2-5 m d'une façade, dans le jardin,
   hors emprise d'Atelier ; géométrie exposée. Pas d'effet écologique (pas d'obstacle).
3. **Geste `remplir {source}`** (arrosoir porté et actif) : `puits` → plein, coût `COUT_REMPLIR_PUITS` 3 ;
   `riviere` → plein, coût 6, refusé si pas de secteur rivière ou rivière gelée (semaine de gel) ; `tonne`
   → préparé pour le sprint ⑥ (refus « pas de tonne » tant qu'elle n'existe pas). Payé en entier ou refus.
4. **Automate** : quand l'arrosoir est vide, il remplit au puits avant d'arroser.
5. **Pont** : `player.outils.arrosoir.eau` en MOTS (`vide`/`bas`/`à moitié`/`plein`) ; `world.puits`
   {x_cm, y_cm} ; commande `remplir`. Bump version.
6. **Tests** NEUFS : contenance, refus à vide sans Vigueur, remplir aux sources, rivière absente/gelée,
   fuite, automate ; vérifier qu'hors mondes de jeu `arroser` est bit-identique (golden, bancs d'arrosage).

## Ne PAS faire
La tonne (sprint ⑥) ; modifier `DOSE_ARROSAGE` ; la vue.

## Golden
Intact (opt-in : le smoke n'a pas d'outils-objets).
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
