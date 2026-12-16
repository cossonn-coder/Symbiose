# ② Atelier bâti — effets de milieu (ombre, mur chaud, vent, égout, nichoirs)

## Objectif
Doc §4.1. Le bâtiment agit **uniquement par les champs du milieu**, comme la maison et la ceinture.

## Existant vérifié (2026-12-16)
- Lumière : `fields/light.py` — la maison (`house.footprint_bounds`, `height_cm`, `wall_albedo`) et les
  occulteurs de ceinture (`fields/peripherie.occulteurs` → `(x0,y0,x1,y1,hauteur_cm,opacité)`, liste
  `lisieres` balayée comme la maison, ~l. 253/460) ; bonus de façade `_wall_albedo_bonus` (~l. 147) ;
  **cache géométrique `geom_key`** (~l. 300) : tout obstacle neuf DOIT y entrer, sinon poser/démonter
  l'Atelier ne serait jamais pris en compte.
- Vent : `fields/abri.py`, obstacles 5-uplets `(cx,cy,h,r,porosité)` (`peripherie.obstacles_abri`) ;
  appels `eco.tick_light(...)` / `eco.tick_abri(...)` dans `sim/engine/boucle.py` (~l. 238, 262) avec
  `house=` et `ceinture=`.
- Pluie : `fields/ecofields/constants.py` `PLUIE_APPORT` (~l. 905) + `BASE_RAIN` ; masque « couvert » posé
  au ① (plus de pluie sous l'emprise).
- Osmie : `fields/population/registry.py` (`_osmie_habitat_grid`, POLLINATOR_NAMES).

## À faire (intention ; le placement exact est à décider au code)
1. **Ombre** : l'Atelier bâti (pas le chantier ? → le chantier ombre à moitié, simple : opacité 0,5) devient
   un occulteur opaque de hauteur ~250 cm, transmis à la lumière par le même canal que les occulteurs de
   ceinture (liste d'occulteurs supplémentaires). Entre dans `geom_key`.
2. **Mur chaud** : bonus d'albédo devant la façade la plus ensoleillée, albédo bois `0,20` (placeholder,
   < calcaire 0,35). Réutiliser `_wall_albedo_bonus` ; ne pas dupliquer la formule.
3. **Abri du vent** : obstacle porosité 0 (capsule englobant le rectangle, même approximation que la
   maison).
4. **Égout du toit** : semaines de pluie, l'eau tombée sur le toit (surface × apport de pluie) est versée
   sur la rangée de plots au pied de la façade d'avant-toit (côté donné par l'orientation), en plus de la
   pluie normale. Écrire au même moment du tick que l'apport de pluie (vérifier l'ordre : un apport
   effacé avant lecture = tronçon inerte).
5. **Nichoirs à osmies** : l'Atelier bâti augmente l'habitat de l'osmie sur les plots dans un rayon ~3 m
   (bûches percées sous l'avant-toit), via son `habitat_fn` (pas de densité imposée).
6. **Mesure de l'EFFET** (un tronçon inerte n'est pas un succès) : banc Python (`mesures/banc_effets.py`,
   seed 42 `full`, Atelier posé en semaine 10, 1 an) : lumière-sol au nord vs sud du bâtiment, humidité
   au pied de l'égout vs témoin, vent à l'abri vs témoin, densité d'osmie près vs loin. Consigner les écarts
   avec leur limite `[n=1 seed]`. Coût de tick avant/après `[VM, charge à noter]` (cible ≤ +10 %).
7. **Pont** : rien de neuf si la vue n'en a pas besoin (l'ombre est déjà dans les champs). Sinon bump.
8. **Tests** : effets nuls sans Atelier (bit-identique), effets non nuls avec.

## Ne PAS faire
Ajouter l'hirondelle ; un bonus direct sur une plante ; la vue.

## Golden
Intact (aucun Atelier dans le smoke → listes vides → bit-identique).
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
