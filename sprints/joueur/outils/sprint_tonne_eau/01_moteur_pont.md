# ① Tonne à eau — moteur + pont

## Objectif
Doc §7 (T1-T5). Une réserve d'eau de pluie, reliée à la météo, aux moustiques et au gel.

## Existant vérifié (2026-12-16)
- Pluie : `fields/ecofields/constants.py` `PLUIE_APPORT` (~l. 905, par type d'événement) + `BASE_RAIN`
  (0,006) ; `sim/weather.weather_at(seed, week)` pur.
- Moustique : `fields/population/registry.py` (catégorie `aquatique`), ressource
  `fields/population/resources.py` ~l. 189 `_eau_stagnante_grid(eco, tile, plants)` (lit l'eau de surface).
- Catalogue : `sim/catalogue.py` (`offre_objets`, `commander`, colis S+1, matériaux) ; registre `sim/outils.py`.
- Bâtiments : maison (`House`), appentis (`world.appentis`, sprint ②), Atelier (`game_state["atelier"]`,
  sprint ③). Geste `remplir` posé au sprint ⑤ (source `tonne` réservée).

## À faire
1. **Objet tonne** (module NEUF `sim/tonne.py`) : état `game_state["tonnes"][player] = [{id, x_cm, y_cm,
   batiment, facade, eau_l, couvercle, cerclage_ok}]`. Commande au catalogue (Vigueur, placeholder 30),
   livrée par colis, puis **`poser_tonne {batiment, facade}`** contre une façade (position calculée au pied
   de la façade côté gouttière) ; refus si la façade n'existe pas.
2. **Remplissage** (hook hebdomadaire hors tick écologique, gardé par la clé, patron `tick_sechage`) :
   `eau_l += (BASE_RAIN + PLUIE_APPORT.get(evenement, 0)) × surface_pan_m2 × K_TONNE`, borné à
   `CONTENANCE_L` (200, ×0,5 si cerclage sauté). `PLUIE_APPORT` peut être négatif (sécheresse) : borner
   l'apport à ≥ 0 comme l'hydrologie. Petite évaporation l'été si ouverte (placeholder).
3. **Moustiques** : une tonne **ouverte** et non vide ajoute de l'eau stagnante sur SON plot à la ressource
   du moustique. Intention : contribution lue par `_eau_stagnante_grid` (ou une ressource voisine), sans
   toucher l'eau de surface du sol. Sans tonne → bit-identique.
4. **Couvercle** : recette Atelier `couvercle` (fagots/planches, Vigueur faible) posé sur une tonne.
5. **Gel** : semaine où la température de l'air passe sous 0 °C et `eau_l > 0,8 × contenance` → `cerclage_ok
   = False` (déterministe). Recette Atelier `cerclage` pour réparer. Geste **`vider_tonne`** (0-1 Vigueur) :
   l'eau va au sol du plot (humidité, via l'écriture existante d'arrosage — pas de champ neuf).
6. **Remplir l'arrosoir** à la tonne (`remplir tonne`, coût 1) : prélève les doses (conversion doses ↔ litres
   placeholder `L_PAR_DOSE` 10) ; refus si la tonne est vide.
7. **Pont** : `player.tonnes` en mots (`vide`/`basse`/`à moitié`/`pleine`, couvercle, cerclage) + position ;
   commandes `poser_tonne`, `vider_tonne`. Bump version.
8. **Mesure de l'effet** : banc 1 an seed 42 `full` : niveau de la tonne semaine par semaine (pluie vs
   sécheresse), moustiques sur le plot d'une tonne ouverte vs couverte, casse au gel. Limites `[n=1 seed]`.
9. **Tests** NEUFS ; suites catalogue/atelier/eau vertes.

## Ne PAS faire
Modifier l'hydrologie du sol hors `vider_tonne` ; la vue.

## Golden
Intact (opt-in ; aucune tonne dans le smoke).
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
