# ① Reliquats du frêne — vue + clôture de la série ATELIER & EAU

## Existant vérifié (2026-12-16)
- Frêne `AshTree` (*Fraxinus excelsior*) au catalogue depuis D149 ⑤ ; rendu : `visuals/PlantRenderer.Arbres.cs`
  (écorce gris clair, sans recette d'écorce dédiée), `.Leaf`, `.Organs`, `.Rameaux`.
- Écorces : `tools/splat/recettes/ecorce.js` + `tools/splat/cuire_ecorces.js` → atlas `ecorces.json`
  (**s'assemble ENTIER** : ajouter une essence recuit toutes les écorces — c'est pourquoi D149 ⑥ l'a sautée).
- Fleurs : `visuals/PlantRenderer.FleurSnes.cs` ; fruits d'arbre : `visuals/PlantRenderer.FruitsArbre.cs`.

## À faire
1. **Écorce** : essence frêne dans `ecorce.js` (gris clair lisse jeune → crevassé en losanges serrés âgé).
   Recuire l'atlas : vérifier d'abord que les essences existantes sortent **identiques** (comparer les PNG
   avant/après, octet ou pixel) ; si l'assemblage n'est pas reproductible, ajouter le frêne sans recuire les
   autres (mode d'ajout) et le signaler.
2. **Fleurs nues** anémophiles (bouquets pourpre-noir sur rameaux nus, avant les feuilles) dans `FleurSnes`.
3. **Samares** en grappes pendantes, brun clair, persistantes l'hiver, dans `FruitsArbre`.
4. Banc (frêne au monde full ou banc `houppiers`) aux 4 saisons ×4/×8, lu.
5. **§F5** ; **clôture de la série** : `DETTE.md` (D153 et reliquats D149 → clos côté code), `BACKLOG.md`
   (série ATELIER & EAU close côté code), `journal/` + `journal.md`.

## Golden
Intact (pure vue ; le moteur n'est pas touché).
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
