# ② Tonne à eau — vue Godot + banc + clôture

## À faire
1. Recette splats `tonne.js` (douelles bois, cercles fer, robinet), poses : niveau d'eau visible par le
   dessus si ouverte (4 niveaux), `couvercle`, `cerclage_saute` (fuite : tache humide au pied) ; gel :
   glace en surface les semaines de gel. Descente de gouttière contre la façade.
2. Nœud contre la façade ; clic = `remplir tonne` (arrosoir actif) ou menu Vider / Couvercle.
3. Moustiques : la vie macro existante les montre déjà (rien à faire si `MacroLife` lit la densité) — vérifier.
4. Pose : choisir la façade au clic sur un mur (maison, appentis, Atelier).
5. Banc lu (4 rotations, 4 niveaux, couvercle, cerclage) ; §F5 ; clôture (`00_etat.md`, `DETTE.md`,
   `BACKLOG.md`, `journal/`).

## Golden
Intact (pure vue).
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
