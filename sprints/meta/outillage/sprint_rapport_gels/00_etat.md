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
| ② | `02_fenetres_hors_jeu.md` — focus/réduite marqués et exclus | **FAIT** 2026-12-15 (non commité) |
| ③ | `03_ventilation_reste.md` — rendu permanent, attente pont, hors _Process, CPU, tick client | **FAIT** 2026-12-15 (non commité) |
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

- ② (vue seule, build vert) : nouveau partial `world/WorldView.PerfHorsJeu.cs` — `_Notification`
  (ApplicationFocus ET WMWindowFocus, focus perdu = l'un OU l'autre) + polling
  `DisplayServer.WindowGetMode()==Minimized` à chaque image. Image hors jeu = état hors jeu au
  début OU à la fin OU bascule pendant (`_imageHorsJeu`, posé par `SuivreHorsJeu()` dans
  `MesurerPerfRendu` avant les échantillonneurs). Fenêtre ~1 s touchée → non versée à son palier
  (donc hors FPS/p95/pire fenêtre), comptée dans la ligne « hors jeu : N fenêtres, X s cumulées
  (focus perdu ×a, réduite ×b) » en tête du bloc « rendu par palier » du rapport C. Arrivée de
  palier en cours abandonnée. Banc E : image exclue de la distribution/à-coups, durée retirée de
  `sec`, postes retirés via `PerfPostes.Retirer` (ajout ; appels/octets non retirés). Zoom (Z) :
  changement marqué `[HORS JEU]`, sorti de la synthèse par paire. Vérif VM (`capture_vm.sh -y
  6:4,8`, Xvfb) : « hors jeu : aucune fenêtre (×0, ×0) » → pas de faux positif sous Xvfb. Perte
  de focus réelle non simulable ici → banc D6 au ④.

- ③ (vue seule, build vert, golden intact) : `core/SimBridge.Chronos.cs` (neuf) — fil principal
  reconnu par l'id managé capturé à la construction (pont créé dans `_Ready`) ; `Request` note 4
  horodatages (avant verrou / verrou pris / réponse lue / parse fini) → cumuls verrou, aller-retour,
  parse, appels, fil principal SEUL (+3 LDC dans SimBridge.cs, 357). `world/WorldView.PerfReste.cs`
  (neuf) — `_Process` encadré (`DebutProcessChrono`/`FinProcessChrono`, corps renommé `ProcessCorps`
  à cause de ses `return`) ; cumul « hors _Process » + ce qui y est déjà attribué (postes, pont) ;
  `VentilerReste` : reste = attente pont a (verrou v) · hors _Process b (= mur hors − postes/pont
  hors − rendu CPU) · inexpliqué c (= reste − a − b, peut être < 0 si un GC tombe hors _Process) ·
  CPU d / mur e (`Process.TotalProcessorTime`, instance gardée, TOUS threads du processus). Rendu
  mesuré en PERMANENCE (`RenduMesurePermanent`, repli codé : 1 s après changement de palier + après
  fenêtre > 33 ms) ; banc E ne l'éteint plus en sortie. Pire fenêtre par palier ET 5 pires images du
  banc E portent la ventilation ; CPU lu ~1/s (fenêtres) et à chaque image au banc E seulement.
  Rapport C : `[client]` + « tick = moteur + sérialisation (snapshot + JSON) + transport + parse
  (octets) + vue » (vue = tick − pipe − parse : lecture pool + attente _Process ; `perf_report` lu
  AVANT la ligne client, step en vol → « appariement ±1 semaine ») + ligne « pont depuis le fil
  principal (cumul session) … lecture CPU processus x µs ». Smoke VM [n=1, Xvfb llvmpipe, smoke
  seed 42, -T 3 -y 8:4,8] : tick 161 = 43 + 8 + 3 + 4 + vue 103 ms ; pire fenêtre ×4 reste 14,4 =
  pont 0 · hors _Process 13,7 · inexpliqué 0,7 ; CPU 11 030 / mur 1 051 ms (llvmpipe 16 threads) ;
  lecture CPU 253 µs [VM, n=1] → à juger au ④ (OK à 1/s, à surveiller au banc E par image).

## F5
(à remplir au ④) — point du ② : quitter la fenêtre (Alt+Tab) / la réduire pendant une partie,
revenir, touche C → ligne « hors jeu : 1+ fenêtres … » et plus de fenêtre géante en « pire
fenêtre » ; touche Z après un cran de zoom suivi d'un Alt+Tab → `[HORS JEU]`.
Points du ③ : touche C → sous `[client]`, ligne « tick … = moteur + sérialisation + transport +
parse + vue » (somme = tick) et ligne « pont depuis le fil principal » ; « pire fenêtre » de chaque
palier : « reste r = attente pont a (verrou v) · hors _Process b · inexpliqué c · CPU d / mur e ».
Survoler / observer une plante (ou ouvrir palette, saisir un outil) PENDANT un tick turbo → « verrou »
monte dans la ligne pont, et la pire fenêtre montre une attente pont non nulle. Lire au rapport le
coût de la mesure rendu permanente (④) et « lecture CPU processus » (µs).

## REPRISE
① fait (pont 0.6.34, golden intact, suite pont verte). ② fait (vue, build vert, golden intact).
③ fait (vue, build vert, golden intact). Reprendre au ④ : `04_banc_cloture.md`. Notes pour le ④ :
le banc de gels simulés peut s'appuyer sur `SimBridge.Principal*Ms` (attente pont) et
`ChronosReste` (PerfReste.cs) ; coût de la mesure rendu = basculer `RenduMesurePermanent` (readonly
static) ; « lecture CPU processus » ~253 µs [VM, n=1] — si trop cher au banc E par image, ne
garder que les fenêtres. Écart au kickoff ③ : l'attente pont n'est PAS un poste de `PerfPostes`
(un appel synchrone peut tomber DANS un poste → double compte) mais un cumul à part dans SimBridge.
