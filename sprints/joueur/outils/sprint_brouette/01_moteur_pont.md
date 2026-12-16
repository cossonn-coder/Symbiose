# ① Brouette — moteur + pont

## Objectif
Doc §5. Une brouette construite qui étend l'inventaire et le glanage ; le broyeur devient « poussé ».

## Existant vérifié (2026-12-16)
- Recettes : `sim/atelier_construire.py` (`RECETTES = ("manche","panier","tuteurs")`, `COUT`, `_fagot`,
  `_payer`, `construire`) — après le sprint ③, construire exige l'Atelier bâti.
- Capacité : `capacite(game_state, player)` posée au sprint ① de la série (point d'extension brouette).
- Registre `sim/outils.py` : `broyeur` `en_main: True`, pièces `metal`, catalogue.
- Glanage : `sim/actions/paillage.py` `BRASSEE_BOIS = 1.0` (×2 avec un panier, D149 ③).

## À faire
1. **Recette `brouette`** : `MASSE_BROUETTE` 4 (placeholder) de fagots (au moins un fagot droit ≥ 3 cm pour
   les brancards) + Vigueur `COUT["brouette"]` 15 ; refus sans débit si matière manque ; une seule brouette.
2. **Objet** brouette dans `outils_objets` (registre `sim/outils.py` : `en_main` False, pas de geste propre,
   pièces `manche` (bois, pourrit dehors) — elle s'use et se répare comme un manche). Lieux : `jardin`
   (position), `appentis`/`atelier`, ou **`suit`** (elle accompagne le joueur : posée au point du dernier
   geste à chaque geste — choisir le plus simple entre « suit » et « posée près ») ; documenter le choix.
3. **Capacité +3** quand la brouette `suit` le joueur (ou est dans la même tuile que le dernier geste).
4. **Broyeur poussé** : compte pour 2 places ; le saisir exige la brouette qui suit ; sinon il reste en place
   et le geste `broyer` exige d'être… simple : refus « trop lourd à porter, il faut une brouette » s'il
   n'est ni porté ni à portée. Ne pas casser `broyer`.
5. **Glanage** ×2 avec la brouette qui suit (cumulable avec le panier).
6. **Pont** : `player.outils` montre la brouette (lieu, état) ; `capacite_outils` à jour. Bump version.
7. **Tests** : recette, capacité, broyeur 2 places, glanage ×2 ; suites outils/appentis/atelier vertes.

## Ne PAS faire
La vue ; toucher l'usure des autres outils.

## Golden
Intact (opt-in).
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
