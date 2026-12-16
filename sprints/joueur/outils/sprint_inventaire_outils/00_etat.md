# Sprint INVENTAIRE DES OUTILS — état partagé

Série ATELIER & EAU (D153), sprint **①/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §2. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16 — retour F5 de D149)
- L'outil saisi **reste dans l'inventaire** (lieu neuf `porte`) ; armer un geste depuis la palette suffit.
- Capacité bornée : 2 (+1 panier, +3 brouette au sprint ④). Plus aucun reposé automatique ; **poser** = geste
  volontaire. Porté = usure à l'effort seulement (pas de rouille/pourriture).

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — lieu `porte`, capacité, poser/ranger, usure, pont | **FAIT** 2026-12-16 (`654c5102`) |
| ② | `02_vue.md` — palette, inventaire visible, poser au clic, banc, §F5 | **FAIT** 2026-12-16 |

## Verdict ① (2026-12-16)
- Golden **inchangé** `bce813af…`. Pont **0.6.36** : `porte`, `player.capacite_outils`, `poser_outil
  {outil, x_cm, y_cm}` (point MONDE, borné au monde), `ranger_outil {outil?}`, `reposer_outil` obsolète.
- Snapshot full seed 42 HEAD vs après (init + 4 sem. + `saisir_outil secateur` + 1 sem.) : identique hors
  `capacite_outils` et version, SAUF l'usure du sécateur tenu la 6ᵉ semaine (ne rouille plus = I5, voulu).
- Suites vertes : outils_objets 54/54, catalogue_objets 46/46, usure 20/20, appentis, atteignabilité,
  acquisition_outils, boite_chemin, catalogue_lot2/mulch, palette, gestes_manuels, automate ×2,
  peripherie_pont, test_sim_server 375/375.
- **Écarts au kickoff** : (a) `refus_outil` reste une LECTURE PURE (appelée par les tests et avant
  dépense) ; l'armement est une fonction séparée `armer(gs, player, verbe)`, appelée par
  `outils_pont.refus_sans_outil` après un refus nul. (b) « moins récemment utilisé » (automate) = rang
  `activation` croissant posé sur l'objet à chaque passage actif (pas d'horloge). (c) Au colis, l'outil
  va `porte` (pas actif) ; au rachat de l'outil actif, le neuf arrive `porte`. (d) `ranger` exige
  l'outil SUR SOI (on ne range pas à distance un outil posé au jardin). (e) `serialize.py` 346→348 LDC
  (🟡, une clé). Message de refus : « pas l'outil sur toi (…) » (clés `refus`/`outil_requis` inchangées).

## Verdict ② (2026-12-16)
- Golden **inchangé** `bce813af…` (pure vue). `dotnet build` **vert, 0 avertissement**.
- Neufs : `world/CaseOutil.cs` (72 LDC), `world/WorldView.Inventaire.cs` (125), `world/WorldView.BancInventaire.cs` (48).
  Touchés : `WorldView.Outils.cs` (177), `GesteIcon.cs` (`AuJardin` → `OutilAilleurs`), `WorldView.Controls.cs`
  (2 lignes), `WorldView.Palette.cs`, `WorldView.Actions.cs` (commentaire), `WorldView.BancOutils.cs`,
  `core/SimBridge.Outils.cs` (`PoserOutil`, `RangerOutil(outil?)`), `world/AtelierPanel.cs`, `tools/capture_vm.sh`.
- Banc VM (`-b full -X`, lu) : 0 → 1 → 2 cases remplies, 3ᵉ saisie refusée « les mains pleines » (message au
  HUD), capacité 3 forcée côté vue → 3ᵉ case vide, sécateur posé en (710, 1560) visible au sol à ×4.
- **Écarts au kickoff** : (a) « Poser ici » du menu = mode pose : le clic gauche SUIVANT sur le jardin donne
  le point (clic droit annule) — un menu ouvert sur la case n'a pas de point de sol sous la souris ; le
  glisser-lâcher pose directement. (b) Case surlignée + curseur = l'outil ARMÉ (celui du geste courant s'il
  est porté, sinon le tenu) — le moteur ne l'active qu'au geste, la vue l'annonce dès l'armement.
  (c) Palette grisée aussi « à la boîte aux lettres » (lieu `boite`). (d) Onglet Atelier : « Ranger » offert
  pour tout outil porté (pas seulement le tenu), lieu `porte` dit « sur toi ». (e) Le 3ᵉ cas « panier » n'est
  vu au banc que par capacité forcée côté vue (le panier n'est pas tressable au banc).

## §F5 (Nico, monde full)
1. Cliquer un outil au jardin : il entre dans une case sous la palette ; changer de geste ne le repose PAS.
2. Ramasser un 3ᵉ outil avec 2 cases pleines : refus « les mains pleines » + animation de refus.
3. Glisser une case sur le jardin : l'outil tombe au point lâché. Clic droit → « Poser au sol » → clic au sol :
   idem ; clic droit annule la pose en attente.
4. Clic droit → « Ranger à l'Atelier » : la case se vide, Vigueur −2 ; l'outil est « rangé » dans l'Atelier.
5. Palette : un geste dont l'outil est porté n'est pas grisé ; « au jardin » / « rangé » grisés (info-bulle) ;
   armer un geste à l'outil rangé le saisit.
6. Tresser un panier (Atelier) → 3 cases.
7. Usure visible dans les cases (lame émoussée, manche cassé) ; case de l'outil armé surlignée ; curseur = son icône.
8. Un outil posé dehors rouille au fil des semaines ; un outil porté, non.

## Série (ordre d'orchestration)
① inventaire → ② appentis_visible → ③ atelier_batiment → ④ brouette → ⑤ eau_arrosoir → ⑥ tonne_eau →
⑦ pergola_construite → ⑧ vannerie → ⑨ reliquats_frene (tous sous `sprints/joueur/outils/`).

## §REPRISE
Sprint **CLOS côté code** (①②). Reste : **F5 de Nico** (checklist §F5 ci-dessus), puis archiver sous
`sprints/_clos/` ; suite de la série : `/sprint-auto sprint_appentis_visible`.
