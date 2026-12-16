# ② Inventaire des outils — vue Godot + banc + clôture

## Objectif
Rendre l'inventaire lisible et ergonomique (doc §2). Dépend du ① (lieu `porte`, `capacite_outils`,
commande `poser_outil`).

## Existant vérifié (2026-12-16)
- `world/WorldView.Outils.cs` : objets au jardin (`OutilNode`), clic = saisir, `OutilAuChangementDeGeste`
  (saisit l'outil rangé / **repose le tenu** — à retirer), palette grisée « au jardin », icône de l'outil
  tenu au curseur.
- `core/SimBridge.Outils.cs` : commandes d'outil ; `world/AtelierPanel.cs` (ranger, affûter, emmancher).
- Icônes : `visuals/IconeOutil.cs` (`Grille(outil, etats)`), `visuals/icones/IconesOutils.cs`.

## À faire
1. **Changer de geste ne repose plus rien** : supprimer l'appel à `reposer_outil` au changement de geste.
   Armer un geste dont l'outil est porté → rien à faire côté monde (le moteur l'active au geste).
2. **Palette** : un geste dont l'outil est `porte`/`main` est armable (pas grisé) ; grisé « au jardin » ou
   « rangé » sinon (le rangé reste saisissable en un clic depuis la palette, comme avant, si la capacité le
   permet).
3. **Inventaire visible** : une rangée discrète de cases (autant que `capacite_outils`) près de la palette,
   chaque case = l'icône de l'outil porté avec son état d'usure (grilles existantes) ; l'actif surligné ;
   cases vides dessinées. Pas de chiffre.
4. **Poser** : clic droit sur une case (ou glisser la case vers le sol) → `poser_outil` au point du sol
   sous la souris ; **Ranger** depuis la case (menu court : Poser ici / Ranger). Refus « les mains pleines »
   → animation de refus existante + message.
5. **Banc** VM : étendre le banc outils (`world/WorldView.BancOutils.cs`, `tools/capture_vm.sh -X`) ou en
   ajouter un : capture de la palette + inventaire 0/1/2/3 cases, outil posé au sol. Lire les PNG.
6. **§F5** dans `00_etat.md` : checklist (ramasser sans reposé, mains pleines, poser au point, ranger, panier
   → 3 cases, usure visible dans les cases, l'outil posé dehors rouille, l'outil porté non).
7. **Clôture** : `00_etat.md` (verdicts), `DETTE.md` (D149 : retour inventaire traité), `BACKLOG.md`,
   entrée `journal/` + ligne `journal.md`.

## Ne PAS faire
Toucher le moteur (sauf bug bloquant constaté, signalé) ; redessiner les icônes.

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
