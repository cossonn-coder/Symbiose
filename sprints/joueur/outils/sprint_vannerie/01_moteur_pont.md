# ① Vannerie — moteur + pont

## Existant vérifié (2026-12-16)
- `sim/atelier_construire.py` `_panier` (marqueur `lettre_vannerie` + osier 3) ; osier = fagots fins de
  saule recépé (`sim/appentis.py`).
- Vent : obstacles 5-uplets à porosité (`fields/abri.py`, `peripherie.obstacles_abri`) ; canal d'obstacles
  supplémentaires ajouté au sprint ③.
- Litière : parcelles typées par plot (sprint décomposition) ; carabe/cloporte au registre faune
  (`fields/population/registry.py`), habitat par `habitat_fn`.
- Usure du bois dehors : `sim/outils_usure.py` (pourriture ∝ humidité ÷ tenue dehors).

## À faire
1. **Recette `plessis`** (osier ≥ 2 + un fagot droit pour les piquets, Vigueur 8) → stock ; **`poser_plessis
   {tile, r, c, bord N|S|E|O}`** le long d'un bord de plot (module NEUF `sim/plessis.py`).
2. **Effets par le milieu** : obstacle de vent bas (h 40 cm, porosité 0,5) ; litière du plot moins emportée
   par le vent (si un transport de litière par le vent existe — vérifier au code ; sinon : habitat seul,
   signaler) ; habitat carabe/cloporte +x sur le plot. Pourriture hebdomadaire selon humidité (formule de
   pourriture des manches réutilisée) → disparaît en litière `bois` au bout de sa vie.
3. **Recette `hotte`** (osier ≥ 4, Vigueur 10) : objet porté (1 place d'inventaire), glanage ×2 (cumulable).
4. **Pont** : plessis posés (position, bord, état en mots) ; hotte dans `player.outils`. Bump version.
5. **Mesure** : banc vent derrière un plessis vs témoin ; densité carabe. `[n=1 seed]`.
6. **Tests** ; suites appentis/atelier/brouette vertes.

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
