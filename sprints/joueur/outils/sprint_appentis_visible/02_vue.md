# ② Appentis visible — vue Godot (splats) + banc + clôture

## Objectif
L'appentis se voit (doc §3 AP1, AP4) : un appentis bas sous un toit à un pan, adossé au pignon donné par
`world.appentis`, avec son **tas de bois** (4 états de `tas`) et les **outils rangés pendus au mur**.

## Existant vérifié (2026-12-16)
- Maison : `world/WorldView.Maison.cs` ; structures en splats cuits `assets/splats/structures/` (préfixes
  rangés par `tools/splat/lib/rangement.js` ET `visuals/SplatRangement.cs`) ; recettes
  `tools/splat/recettes/*.js` cuites par `cuire.js` (4 vues, ×0,5 → ×8) ; patron récent : boîte aux lettres
  (`boite_lettres.js`, `visuals/BoiteAuxLettresNode.cs`), outils (`outil.js` + pièces, `visuals/OutilNode.cs`).
- Ombres des plantes sur les structures (D156) : façade sud et pan sud du toit.
- Onglets : `world/AppentisPanel.cs` (stock en mots), `world/AtelierPanel.cs`.

## À faire
1. **Recettes splats** NEUVES : `appentis.js` (charpente bois, toit à un pan en tuiles/ardoise accordé à la
   maison, ouvert sur une face), `tas_bois.js` (poses `maigre`/`moyen`/`gros` : fagots liés + bûches),
   éventuellement crochets. Préfixe neuf dans les DEUX fichiers de rangement. Planche de contrôle lue.
2. **Nœud** `visuals/AppentisNode.cs` : appentis + tas selon `tas` + icônes/pièces des outils `lieu =
   appentis` pendus au mur (réutiliser les pièces cuites d'`OutilNode`, petites). Tri en profondeur correct
   aux 4 rotations (l'appentis est contre la maison).
3. **Clic sur l'appentis** = ouvre l'onglet Appentis (stock) ; l'Atelier du hub reste accessible
   (onglet) mais « construire » affiche le refus du moteur tant qu'il n'y a pas d'Atelier bâti.
4. **Banc** : capture aux 4 orientations ×4/×8, tas vide → gros (forcer le stock en banc), outils pendus ;
   lire les PNG. Poids des splats ajoutés mesuré (`du -b`).
5. **§F5** + **clôture** (`00_etat.md`, `DETTE.md` D153 avancement, `BACKLOG.md`, `journal/`).

## Ne PAS faire
Recuire les structures existantes ; toucher le moteur.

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
