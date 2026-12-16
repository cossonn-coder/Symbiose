# ① Pergola construite — moteur + pont

## Existant vérifié (2026-12-16)
- `sim/actions/supports.py` `poser_pergola` → `_poser_support` (Vigueur seule) ; gate
  `sim/actions/deblocage.py` ~l. 115 `"poser_pergola": [("maitrise","palissage",1)]`.
- `world/support.py` `Support` (`support_type`, `height_cm`, `finesse` « INERTE … la pergola occulteuse et
  le rendu le liront plus tard ») ; grimpe `sim/grimpe.py`.
- Lumière : canal d'occulteurs supplémentaires ajouté au sprint ③ (Atelier) — le réutiliser ; `geom_key`.

## À faire
1. **Recette `pergola`** (`sim/atelier_construire.py`) : 4 perches droites ≥ 200 cm, Ø ≥ 4 cm + Vigueur 20 ;
   produit une pergola EN STOCK (compteur) ; `poser_pergola` consomme le stock dans les mondes de jeu
   (opt-in) et garde son comportement d'avant ailleurs (bancs grimpantes, tests).
2. **Ombre partielle** : chaque pergola posée devient un occulteur horizontal d'opacité = couverture
   foliaire actuelle des grimpantes accrochées (lire la densité de feuillage saisonnière existante — pas de
   calcul neuf de feuillage). Pergola nue → ombre ~0,1 (charpente). Entre dans `geom_key` (la couverture
   change à la semaine : clé arrondie pour garder le cache HIT hors changement réel).
3. **Mesure** : banc 1 an, pergola + grimpante caduque : lumière-sol sous la pergola été vs hiver. `[n=1]`.
   Coût de tick ≤ +10 %.
4. **Pont** : stock de pergolas en mots (Atelier) ; aucune autre clé si possible. Bump si besoin.
5. **Tests** : recette, stock, ombre nulle sans pergola (bit-identique), ombre ∝ couverture ; suites
   grimpantes vertes.

## Golden
Intact (aucune pergola dans le smoke).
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
