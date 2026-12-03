# ① Serveur : ticks propres / contaminés, fenêtre d'un an, espèces compressées — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/meta/outillage/conception_rapport_perf.md` (§2 R1-R4, §3),
puis `data/code/tools/simserver/perf.py` (`diagnostic`, `WorstTicks`), `perf_tick.py` (forme de la sonde :
`cpu_ms`, `machine` = `charge_machine.bilan` ou None), `charge_machine.py`, `perf_annees.py`,
`commands.py` (`cmd_init` ≈ l.250 crée les traqueurs ; `cmd_step` ≈ l.325-336 les alimente ;
`cmd_perf_report` ≈ l.389), `version.py` (`ENGINE_VERSION`, journal de versions en tête).
Golden attendu : **`bce813af…` INTACT** (le golden tourne hors serveur ; ne rien toucher sous `sim/`, `plants/`, `fields/`).

## Objectif
1. **Classification d'un tick** (R1) : une fonction pure `contamine(ms_tick, mesure) -> bool` + deux
   constantes nommées (`ATTENTE_MAX = 0.25` de la durée, `CHARGE_MAX_PCT = 85`). Attente = `ms_tick − cpu_ms`.
   `mesure["machine"]` None → on ne juge que l'attente. Commentaire pédagogique : pourquoi chaque seuil
   (rejeu du 2026-11-04 cité dans `perf_tick.py`), et la mention [non calibrés].
2. **Deux classements** (R2) : remplacer l'usage de `WorstTicks` unique par deux instances (ou une classe
   qui en tient deux) : `propres` (K=3, dump complet comme aujourd'hui) et `contamines` (K=3). Pour les
   contaminés, le rapport n'a besoin que d'une ligne : durée, attente %, charge %, `godot_ms`, `autres_ms`
   — le dump peut rester complet côté serveur, c'est la vue qui condense. Persistance disque : garder le
   comportement « nouveau record absolu → JSON » pour les **propres** seulement (un record contaminé ne
   dit rien du moteur).
3. **Fenêtre glissante** (R3) : deque des 52 derniers `(ms_tick, contaminé)` ; au rapport seulement,
   calculer médiane et p95 (toutes / propres seules) + nombre de contaminés. p95 sur ≤ 52 valeurs :
   méthode simple et documentée (rang `ceil(0,95·n)`), pas de numpy.
4. **Espèces compressées** (R4) : dans `diagnostic`, remplacer `par_espece` complet par `dominantes`
   = 3 premières `[nom, n]` + `n_especes`. Le bilan par an (`perf_annees`) est inchangé. Vérifier au code
   qui d'autre lit `par_espece` (grep `par_espece` dans tout le dépôt, C# compris : `WorldView.PerfReport.cs`
   le lit → le ② l'adapte ; si un AUTRE lecteur existe, garder la clé et le signaler dans `00_etat.md`).
5. **`cmd_perf_report`** renvoie : `fenetre` (stats R3), `propres`, `contamines`, `annees`, `current`
   (compressé), et **toujours** `chronique` (la vue la déplacera sur Maj+C au ②). **Garder la clé `worst`**
   (= `propres`) le temps du ② pour qu'un binaire de vue non encore migré ne casse pas ; le ② la retire
   ou la laisse (à lui de juger, le noter).
6. `ENGINE_VERSION` +1 au patch, ligne de journal dans `version.py`.

## Placement (intention, à vérifier)
Le classement et la fenêtre sont de l'outillage serveur : `perf.py` (217 LDC) peut grossir ; s'il passe
300 LDC, mettre classement + fenêtre dans un module neuf `tools/simserver/perf_fenetre.py`. `commands.py`
ne doit gagner que les quelques lignes d'appel.

## Vérification
- Test ciblé neuf (`data/code/tests/test_perf_rapport.py` ou équivalent, style des suites existantes) :
  `contamine()` sur des cas bornes (24 %/26 % d'attente, charge 84/85, machine None) ; deux classements
  qui ne s'éjectent pas (5 ticks contaminés longs + 2 propres courts → les 2 propres restent) ; p95 sur
  une liste connue.
- Un `init` + quelques `step` via le serveur, puis `perf_report` : JSON valide, clés attendues.
- `python3 -m tests.test_golden` → `bce813af…`.

## Ne PAS faire
- Toucher la sonde (`perf_tick.py`) ou ajouter une mesure dans le tick moteur.
- Lancer `test_epaisseur_500ans` (long, interdit).
- Modifier le C# (c'est le ②).
