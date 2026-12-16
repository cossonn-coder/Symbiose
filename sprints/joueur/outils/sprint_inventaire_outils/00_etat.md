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
| ① | `01_moteur_pont.md` — lieu `porte`, capacité, poser/ranger, usure, pont | **FAIT** 2026-12-16 (non commité) |
| ② | `02_vue.md` — palette, inventaire visible, poser au clic, banc, §F5 | à faire |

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

## Série (ordre d'orchestration)
① inventaire → ② appentis_visible → ③ atelier_batiment → ④ brouette → ⑤ eau_arrosoir → ⑥ tonne_eau →
⑦ pergola_construite → ⑧ vannerie → ⑨ reliquats_frene (tous sous `sprints/joueur/outils/`).

## §REPRISE
`/sprint-auto sprint_inventaire_outils` — lire `CLAUDE.md`, ce fichier, puis le premier kickoff « à faire »
(① fait → **②** `02_vue.md` : la vue n'envoie plus `reposer_outil` au changement de geste ; lire
`capacite_outils` et le lieu `porte`).
