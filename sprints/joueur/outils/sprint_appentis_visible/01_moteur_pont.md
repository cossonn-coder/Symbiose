# ① Appentis visible — moteur + pont

## Objectif
Doc §3 (AP1-AP4). Le lieu abstrait `atelier` des outils devient un lieu **réel** : l'appentis, coin de départ
adossé à la maison. L'Atelier bâti arrive au sprint ③ ; ce tronçon prépare la distinction.

## Existant vérifié (2026-12-16)
- Lieux d'outil (`sim/outils_objets.py`) : `atelier` = rangé ; `outils_usure.ABRIS` contient `atelier` ;
  `affuter` (`sim/outils_usure.py` ~l. 227) et `construire` (`sim/atelier_construire.py` ~l. 84) exigent
  `lieu == "atelier"` ; `sim/catalogue.py` (~l. 141-144) range à `atelier` ; `livrer(..., "atelier")` dans
  `sim/outils.py` (~l. 274).
- Stock de bois : `game_state["appentis"][player]` (`sim/appentis.py` : fagots, bois_mele, paniers…) —
  déjà nommé « appentis », sans géométrie.
- Maison : `world/building.py` `House` (centre, `width_cm`/`depth_cm` 800, `footprint_bounds`). Patron de
  géométrie au hash : `sim/boite_aux_lettres.py` `geometrie` (côté de la maison au hash du seed).

## À faire
1. **Renommer le lieu de rangement** `atelier` → **`appentis`** pour les outils (état, abris, `affuter`,
   catalogue, `livrer`, `ranger`, automate). Prévoir que le sprint ③ ajoutera `atelier` (bâti) comme
   SECOND abri : écrire les tests d'abri via un ensemble (`ABRIS`) et non via un littéral.
   **Compatibilité** : un état d'outils déjà sauvé avec `atelier` → lu comme `appentis` (migration douce à
   la lecture ; pas de migration de save < v1.0 exigée, mais ne pas planter).
2. **Construire à l'appentis = refusé** (« il te faudrait un atelier ») — SAUF sous un drapeau de dispense
   pour les tests/bancs existants qui construisent (`test_appentis`, `test_acquisition_outils`…) : choisir la
   voie la moins intrusive (ex. `construire` autorisé quand aucun Atelier n'est *prévu* dans ce monde =
   hors `full`/`propre`) et la documenter. Dans les mondes de jeu : refus jusqu'au sprint ③.
   ⚠ **Écart volontaire** à D149 : tuteurs, panier et manche attendront l'Atelier bâti (doc §3 AP3).
   Vérifier `tests/test_atteignabilite.py` et `tests/bancs/test_acces_gestes.py` : si un marqueur devient
   inobtenable avant le ③, l'atteignabilité doit le voir passer par l'Atelier (adapter l'oracle, signaler).
3. **Affûter à l'appentis** : autorisé (pierre à aiguiser).
4. **Géométrie** : `sim/appentis_lieu.py` (NEUF) — `geometrie(house, seed)` → pignon (côté E ou O au hash,
   canal neuf), rectangle ~300×150 cm **inclus dans l'emprise de la maison**, contre ce pignon ; hauteur
   du faîtage bas ~220 cm. Ne rien ajouter à la lumière/au vent (dans le volume de la maison).
5. **Pont** : `world.appentis {x0_cm, y0_cm, x1_cm, y1_cm, cote, hauteur_cm}` à l'init (mondes de jeu) ;
   `player.appentis` gagne une **charge lisible** pour le tas (ex. `tas` ∈ {vide, maigre, moyen, gros} en
   mots, à partir de la masse totale fagots + bois mêlé + osier). Les outils rangés apparaissent avec
   `lieu = "appentis"`. Bump version.
6. **Tests** : suites outils/usure/appentis/catalogue/acquisition/atteignabilité/acces_gestes vertes ;
   test neuf de géométrie (dans l'emprise, côté stable pour un seed, varie entre seeds).

## Ne PAS faire
L'Atelier bâti, la lettre de Gaston (sprint ③) ; ajouter un occulteur ; la vue.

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
