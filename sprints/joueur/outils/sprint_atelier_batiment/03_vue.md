# ③ Atelier bâti — vue Godot + banc + clôture

## Objectif
Voir et poser l'Atelier : pose fantôme orientable, chantier qui monte, bâtiment fini, nichoirs, démontage.

## Existant vérifié (2026-12-16)
- Splats structures : `tools/splat/recettes/*.js`, `cuire.js`, rangement double (`lib/rangement.js` +
  `visuals/SplatRangement.cs`) ; maison `world/WorldView.Maison.cs` ; ombres de plantes sur façade/toit
  (D156) ; appentis (sprint ②) comme patron de bâtiment bois.
- Gestes posés : palette (`world/WorldView.Actions.cs`, `ActionDispatch`), icônes `visuals/icones/`.
- Lettres : panneau Courrier existant (le texte de Gaston s'y lit).

## À faire
1. **Recettes splats** : `atelier.js` (colombage/planches, toit à deux pans, porte + avant-toit côté façade
   longue, bûches percées sous l'avant-toit) en poses `chantier_1`, `chantier_2`, `bati` ; 4 vues.
2. **Pose fantôme** : armer `poser_atelier` montre l'emprise 6×4 plots sous la souris, **rotation** (touche
   ou molette, à choisir sans conflit avec la rotation caméra), teinte refus si le moteur refuserait
   (lecture des règles côté moteur : utiliser la réponse du moteur, ne pas dupliquer la règle en C#).
3. **Nœud** `visuals/AtelierNode.cs` : pose selon `etat` et semaines écoulées ; outils rangés visibles
   (comme l'appentis) ; ombres reçues (D156) si simple, sinon reliquat noté.
4. **Démonter** : depuis l'onglet Atelier du hub ou clic sur le bâtiment.
5. **Icône** de geste `poser_atelier` en grille faite main (style des icônes existantes).
6. **Banc** VM : Atelier posé aux 4 orientations × 4 rotations caméra, chantier→bâti, ×4/×8 ; heatmap debug
   F6 de la lumière/humidité montrant l'ombre et l'égout. Lire les PNG.
6bis. **Raccourci debug « lettre de Gaston »** (demande Nico 2026-12-18, pour tester sans attendre casse +
   30 gestes) : une touche (Maj+F-quelque chose, choisie libre de conflit — vérifier les raccourcis existants)
   envoie une commande **debug du pont** (`tools/simserver`, pas le moteur) qui force l'arrivée de
   `lettre_atelier_gaston` ; idéalement une 2ᵉ pression (ou la même) comble le désir (6 perches) pour ouvrir
   la pose directement. Déterministe, sans effet hors debug, golden intact. **Donner la touche dans §F5.**
7. **§F5** (raccourci debug en tête, lettre de Gaston, pose, refus, chantier, ombre et humidité visibles en F6, osmies qui viennent,
   démontage et sol tassé) + **clôture** (`DETTE.md` D153 → clos côté code, `BACKLOG.md`, `journal/`).

## Ne PAS faire
Toucher le moteur (sauf bug bloquant signalé).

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
