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
| ④ | `04_banc_cloture.md` — banc VM gels simulés, coût mesure rendu, §F5, clôture | **FAIT** 2026-12-15 (non commité) |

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

- ④ (vue + scripts, build vert, golden `bce813af…` intact) : `world/WorldView.BancGels.cs` (neuf,
  `--capture-gels=1`, `tools/capture_vm.sh -b smoke --gels`) — turbo, puis un gel par palier (la
  pire fenêtre est gardée par palier) : ×4 appel synchrone `Legende` pendant un step en vol ; ×8
  `OS.DelayMsec(60)` dans le _Process encadré (`ImageBancGels()` entre `ProcessCorps` et
  `FinProcessChrono`) ; ×16 focus perdu SIMULÉ (`_Notification(ApplicationFocusOut)`, même chemin que
  Godot) + image géante 1,5 s + focus rendu. Rapport C extrait en `DOSSIER/rapport_gels.txt`, jugé
  par `tools/verifier_gels.py` (code de sortie). Résultat **5/5** [VM llvmpipe, n=2 runs] : ×4 attente
  pont 11-15 (verrou 11-14) ms/image ; ×8 inexpliqué 52-55 ms/image, pont 0 ; hors jeu 3 fenêtres
  (focus ×1) ; ×16 pire fenêtre 80-87 ms, inexpliqué ≤ 0,6 (image géante exclue) ; transport +8 ms.
  **Deux défauts trouvés par le banc, corrigés** : (1) le 1er run donnait verrou 2 ms pour 8 appels —
  un appel lancé à l'image même du step devance le thread du pool sur le verrou (c'est le STEP qui
  attend) : le banc laisse 5 ms au step [banc seulement] ; (2) **tick ventilé faux (③)** : « moteur »
  venait du `ms_tick` du dernier snapshot APPLIQUÉ, qui peut dater d'un step plus ancien que le pipe
  (application étalée) → transport −14 ms. Corrigé : `SimBridge.StepMoteurMs` lu dans la MÊME réponse
  que pipe/parse (`SimBridge.Chronos.cs`, +1 LDC dans `SimBridge.cs` → 358, vigilance).
  **Coût de la mesure rendu permanente** (`tools/perf_vm.sh -b smoke -z 4 -n 8 [-M 0]`, nouvel arg
  `--capture-rendu-mesure=0` = coupée, repli compris) : avec − sans = +0,7 / −0,4 / +1,9 ms/image →
  **~+0,7 ms/image [VM llvmpipe, 3 paires A/B de 8 relevés de 1 s, 1 paire écartée sous charge, bruit
  ±2 ms — à relire au PC]** ; sous le seuil de bruit VM, **non basculé** (`RenduMesurePermanent` reste
  true) : le PC tranche (F5). **Lecture CPU processus** : 74-79 µs [VM, n=2] (253 µs au ③ [n=1]) →
  gardée telle quelle (1/s hors banc E, par image au banc E : < 0,1 ms/image).

## F5
Checklist pour Nico (PC, monde full, partie normale ; tout se lit dans le rapport C — touche C, collé ici) :
1. **Lancer une partie**, laisser tourner ~1 min à ×4 en turbo (2-3 semaines passent).
2. **Zoomer** sur 2-3 paliers (×4, ×8, ×16), ~20 s chacun.
3. **Observer une plante PENDANT un tick turbo** (survol + clic Observer, ou ouvrir la palette /
   saisir un outil pendant que la semaine calcule) — plusieurs fois.
4. **Quitter la fenêtre** (Alt+Tab ~5 s) puis revenir ; **la réduire** puis la rouvrir.
5. **Touche C**, coller le rapport. À lire :
   - bloc « rendu par palier » : ligne « hors jeu (exclues ci-dessous) : N fenêtres … (focus perdu ×≥1,
     réduite ×≥1) », et AUCUNE « pire fenêtre » géante (> 1 s) ;
   - sous `[client]` : « tick … = moteur + sérialisation + transport + parse + vue » — somme = tick,
     **transport ≥ 0** (corrigé au ④) ;
   - « pont depuis le fil principal » : le **verrou** doit monter après le point 3 ; et la pire fenêtre du
     palier où tu observais doit montrer « attente pont a (verrou v) » non nulle → **tranche l'hypothèse
     D154** (appels synchrones bloqués par le step en vol) ;
   - chaque pire fenêtre : « reste r = attente pont · hors _Process · inexpliqué · CPU / mur » ;
     « lecture CPU processus » (µs).
6. **Coût de la mesure rendu permanente (garde D2, optionnel)** : noter le FPS ×4 au rapport ; puis
   Projet › Paramètres du projet › Éditeur › Exécution › Arguments principaux = `-- --capture-rendu-mesure=0`,
   relancer, même scène, noter le FPS (puis RETIRER l'argument). Écart > 1 ms/image → passer
   `RenduMesurePermanent` à false (`world/WorldView.PerfPalierCause.cs`, repli déjà codé).
7. Touche Z après un cran de zoom suivi d'un Alt+Tab → changement marqué `[HORS JEU]`.

## REPRISE
①②③④ faits (non commités au moment du ④ : l'orchestrateur commite). Sprint **CLOS côté code** ;
D154 → « close côté code, F5 attendu » dans `DETTE.md` (BACKLOG.md : aucune entrée D154, non touché).
Reste : F5 de Nico (§F5) ; journal (orchestrateur). Rejouer le banc : `tools/capture_vm.sh -b smoke --gels`
(code de sortie = verdict de `tools/verifier_gels.py`).
