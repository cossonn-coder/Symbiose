# ① Atelier bâti — lettre de Gaston, pose, chantier, démontage

## Objectif
Doc §4 (G1-G7). L'Atelier devient un objet du monde posé sur des plots, débloqué par une lettre.

## Existant vérifié (2026-12-16)
- Lettres : `sim/quetes_corpus.py` (patron `lettre_vannerie_gaston`, lettres « le voisin vient, montre »
  ~l. 180) ; déclencheurs dans `sim/quetes._declencheur_satisfait` (~l. 374 : `palier`, `saison`,
  `("appentis","osier")`) ; conditions (désirs) ~l. 186 (`recolte_cumulee`, `hauteur_min`,
  `floraison_min`, `nombre_vivant_min`, `action`) ; récompenses ~l. 432 (`technique`, `structure`…).
  Le mini-catalogue de conditions est réputé « fermé » : en ajouter une est permis ICI, **à signaler**.
- État d'usure par pièce : `sim/outils_usure.py` (`casse`, `affuter`) ; compteur d'usage à créer s'il
  n'existe pas (vérifier `noter_usage`).
- Stock : `sim/appentis.py` (fagots `{espece, diam_cm, longueur_cm, droit, sec, masse}`).
- **Aucun mécanisme de plot non plantable n'existe** (vérifié au grep : pas de masque « couvert »).
  `world/interieur.py` traite l'emprise de la MAISON (hors tuiles) — pas réutilisable tel quel.
- Lieux d'abri des outils après le sprint ② : `appentis` (ensemble `ABRIS`).

## À faire
1. **Lettre `lettre_atelier_gaston`** : déclencheur NEUF (ex. `("outils", "premiere_casse")`) = un manche
   cassé OU une lame affûtée au moins une fois, ET usage cumulé ≥ `USAGE_MIN` 30 gestes à outil ; désir =
   `N_PERCHES` 6 fagots droits, secs, diamètre ≥ 4 cm à l'appentis (condition NEUVE, signalée) ; texte sans
   nommer le geste ; récompense = marqueur `atelier_permis` + réévaluation des déblocages.
   **Ajout D163 (h), Nico 2026-12-17** : Gaston y **conseille quelle partie de quel arbre tailler pour un
   manche** (règle réelle `atelier_construire.convient` : brin droit, Ø 2,5-4 cm, ≥ 80 cm — la dire en
   mots de paysan, sans chiffre : un rejet droit de noisetier/frêne gros comme le pouce, long comme le bras).
2. **Geste `poser_atelier {tile, x_cm, y_cm, orientation 0-3}`** (module NEUF `sim/atelier_batiment.py`) :
   emprise 300×200 cm (6×4 plots, pivotée), entièrement dans le jardin (peut chevaucher deux tuiles ?
   → **refuser** : une seule tuile, plus simple, à signaler si gênant). Refus sans dépense : ligneux sous
   l'emprise, structure (bac, pile, ruche, support, conteneur, mare), déjà un Atelier, désir non rempli.
   Payer : consommer les `N_PERCHES` fagots + Vigueur `COUT_ATELIER` 40, en entier ou refus. Herbacées sous
   l'emprise : arrachées en litière (via le chemin d'arrachage existant, pas de mort scriptée).
3. **Chantier** : `SEMAINES_CHANTIER` 3 ; état `game_state["atelier"][player] = {tile, r0, c0, orientation,
   etat: chantier|bati, semaine_pose}` ; passage à `bati` dans un hook hors tick écologique (patron
   `livrer_colis` / `tick_sechage` dans la boucle, gardé par la clé, import paresseux — vérifier l'ordre).
4. **Plots couverts** (mécanisme NEUF, transversal → à placer avec soin) : intention = sous l'emprise, **aucune
   germination ni semis/planter/repiquer**, et **pas de pluie** sur ces plots ; le sol garde ses champs.
   Implémenter comme un masque par tuile lu par la germination (banque de graines / succession), par les
   gestes de semis/plantation, et par l'apport de pluie de l'hydrologie. Le masque est **posé hors tick**
   par le geste → s'assurer qu'aucun reset de tick ne l'efface. Masque absent → bit-identique (golden).
5. **Atelier bâti = abri + seul lieu de construction** : `atelier` rejoint `ABRIS` ; `ranger` propose
   l'Atelier s'il existe (défaut : le plus proche du dernier geste ? → simple : l'Atelier s'il est bâti,
   sinon l'appentis) ; `construire` exige un outil rangé **à l'Atelier bâti** ; affûter : appentis ou Atelier.
6. **`demonter_atelier`** : rend 50 % de la masse en bois mêlé à l'appentis, retire le masque, dégrade
   `structure_sol` sous l'ancienne emprise (sol tassé — via le champ existant, ampleur placeholder), outils
   rangés à l'Atelier → appentis. Coût Vigueur modéré.
7. **Voix** : lettre (texte), `geste_corpus` pour `poser_atelier`/`demonter_atelier`, une ligne de carnet si
   un concept existant convient (ne pas inventer de concept sans `CONCEPT_DE`).
8. **Pont** (module NEUF `tools/simserver/atelier_pont.py`) : `world.atelier` / `player.atelier` {tile,
   rect monde, orientation, etat} ; commandes `poser_atelier`, `demonter_atelier`. Bump version.
9. **Tests** NEUFS `tests/test_atelier_batiment.py` : déclencheur, désir, pose (refus, coûts, herbacées),
   chantier, masque (pas de germination, pas de semis, pas de pluie), démontage, abri/construction ;
   suites existantes vertes.

## Ne PAS faire
Les effets de lumière/vent/égout/nichoirs (tronçon ②) ; la vue (③).

## Golden
Intact (opt-in ; aucun Atelier dans le smoke).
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
