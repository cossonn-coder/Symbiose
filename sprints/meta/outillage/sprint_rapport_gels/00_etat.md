# Sprint RAPPORT DES GELS (D154) — état partagé

Conception **FIGÉE le 2026-12-15** : `docs/meta/outillage/conception_rapport_gels.md`. Pur outillage
(vue + pont). Golden **`bce813af…` intact** à tous les tronçons. Pas de DeepSeek.

## Décisions (Nico, 2026-12-15)
- D1 fenêtres « hors jeu » (focus perdu / réduite) exclues des stats, listées à part.
- D2 rendu Godot mesuré en permanence ; repli si > 1 ms/image au PC.
- D3-D5 attente du pont sur le fil principal, « reste » ventilé (pont / hors _Process / CPU vs mur),
  tick client ventilé (moteur / sérialisation / transport / parse / octets).
- D6 banc VM qui simule les gels et vérifie l'attribution.
- Ce sprint MESURE, ne corrige rien. Hypothèse à trancher : appels synchrones au pont depuis le fil
  principal (Observer, Palette, SaisirOutil…) bloqués par le step en vol.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_pont_serialisation.md` — chrono sérialisation + octets, pont 0.6.34 | **FAIT** 2026-12-15 (non commité) |
| ② | `02_fenetres_hors_jeu.md` — focus/réduite marqués et exclus | à faire |
| ③ | `03_ventilation_reste.md` — rendu permanent, attente pont, hors _Process, CPU, tick client | à faire |
| ④ | `04_banc_cloture.md` — banc VM gels simulés, coût mesure rendu, §F5, clôture | à faire |

## Mesures
- ① (pont 0.6.34) : `perf` du snapshot gagne `ms_snapshot_step_prec` (durée de `_snapshot`,
  chrono dans `cmd_step_week`), `ms_json_step_prec` (`json.dumps`, chrono dans la boucle de
  `server.py` — seul lieu où la ligne naît, une seule sérialisation), `octets_step_prec`
  (len de la ligne ASCII, hors `\n`) ; None au 1er step. `perf_report.emission` =
  {ms_snapshot, ms_json, octets} du dernier step émis. État : `EmissionStep` (`perf.py`),
  `server._emission`. Seul `step_week` ok alimente la mesure (snapshot/action ne la touchent
  pas). Clés ajoutées à `_PERF_VOLATILE` (harness). Smoke VM [n=1, seed 42, 14 plantes] :
  snapshot ~5,5 ms, JSON ~2 ms, ~41 Ko. Suite pont 375/375, golden `bce813af…` intact.
- Pour le ③ : transport = pipe client − ms_tick − ms_snapshot − ms_json ; mais ces deux
  dernières sont celles du step PRÉCÉDENT dans le snapshot → pour ventiler le step N, la vue
  appariera le step N avec les `*_step_prec` du snapshot N+1 (ou lira `perf_report`).

## F5
(à remplir au ④)

## REPRISE
① fait (pont 0.6.34, golden intact, suite pont verte). Reprendre au ② : `02_fenetres_hors_jeu.md`.
