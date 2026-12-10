# Sprint FENÊTRE MÉTÉO & GIROUETTE — état partagé

Conception FIGÉE le 2026-12-10 : `docs/joueur/interface/conception_fenetre_meteo_rose.md`.
Sources : D146 (q)(x), D54 (a). Golden **`bce813af…` intact à tous les tronçons**. Pas de DeepSeek.

## Décisions clés (Nico, 2026-12-10 ; détail au §2 du doc)
- Encart en splats au grain ×32 (densité 8, ×4 Nearest), réductible en languette.
- Fenêtre débloquée par une lettre du **vieux Gaston**, arrivée au palier 1 `météo` (A : survol pendant puis
  après une pluie ; B : plante flétrie → pluie → redressée ; premier venu). Lien « regarder le ciel » dans la
  lettre → ouverture immédiate.
- **Girouette coq** sur la cheminée (Atelier, après la fenêtre) ; **anémomètre** devant la porte (palier 2
  `météo`, 2ᵉ lettre de Gaston). Tout ce qui est débloqué se voit dans le jardin.
- Vent : mesure d'abord, remèdes sous portes. Banc de la chaîne complète (D10).
- Outils incarnés + usure → **D149**, conception séparée.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_banc_vent.md` — banc VM sauts / plantes figées + portes | **FAIT** 2026-12-10 (golden intact, build vert) — 2 portes OUVERTES |
| ② | `02_remedes_vent.md` — lissage de la force, pose pendant recuisson (sous portes) | à faire |
| ③ | `03_moteur_pont.md` — palier 1 météo, lettres Gaston à action, girouette Atelier, pont 0.6.28, banc chaîne | à faire |
| ④ | `04_cuisson_pieces.md` — splats ciel + coq (16 lacets × 4 vues) + anémomètre | à faire |
| ⑤ | `05_vue_encart.md` — encart splats, languette, masqué avant déblocage | à faire |
| ⑥ | `06_vue_instruments_cloture.md` — girouette, anémomètre, liens lettres, Atelier, banc, clôture + §F5 | à faire |

## Points de vigilance
- Palier 2 `météo` = stagnations `froid` levées : le ③ mesure s'il est atteignable ; s'il ne l'est presque
  pas, le SIGNALER à Nico, ne pas changer le critère.
- Palier 1 peut aussi venir d'une stagnation `froid` levée (auto-découverte) : accepté.

## Mesures / verdicts
### ① Banc du vent (2026-12-10)
Outil : `tools/capture_vm.sh -b full -c X,Y -z Z -u 10` → `--capture-vent-rampe=10`
(`world/WorldView.BancVent.cs`, sans Movie Maker, temps mural) ; journal `[BancVent] DEBUT/FIN`.
Scénario après repos du montage : calme → marche ↑0,6 (3 s) → ↓0,2 (9 s) → rampe 0,2→1,0→0,2 (2×10 s)
→ marche ↑0,8 → ↓0,2. Lecture : `PlantRenderer.PoseDemandee` (`_pose`, plafond du port) et
`PoseAffichee` (= min(_pose, cellules peintes − 1), même règle que `PlantBaker.Region`).
Saut d'**atlas** = saut affiché sans saut d'onde (la cuisson fait sauter) ; saut d'**onde** = le modèle.
Charge VM : `uptime` 3,2 avant → 6,8 / 12,0 / 15,8 pendant les 3 runs [VM chargée, FPS contaminé].

| Cadrage | plantes vis. | sauts affichés 1ʳᵉ s après marche | dont d'atlas | figées pic / > 10 % / rattrapage, marche calme→0,6 |
|---|---|---|---|---|
| ×8 c 1000,1500 [VM llvmpipe, n=2] | 40 | 0–7,5 % (max ↑0,8) | 0 | 10,0 % / 0 s / 1,7–1,8 s |
| ×4 c 1500,700 [VM llvmpipe, n=1] | 24 | 29–33 % (↓0,2, ↑0,8, ↓0,2) ; 4,2 % (calme→0,6) | 0–1 plante | **41,7 % / 1,93 s / 2,76 s** |

- Rampes 10 s (les deux sens) : **0 saut** et figées ≤ 16,7 % pendant ≤ 0,33 s [n=3] ; la pose moyenne suit
  la force dans les deux sens (courbe au journal). → une force qui varie en ~10 s ne saute pas.
- Régime établi (hors marche, ~12 s cumulées) : 0 / 0 / 3 sauts affichés au total [n=3] contre 7–8
  plantes distinctes dans la seule seconde qui suit une marche (×4) → les sauts des marches sont la
  **marche de force** elle-même (fond ∝ force qui bondit), pas le FPS (7–13 i/s [VM llvmpipe]).
- Tous les sauts sont des sauts d'**onde** (sauts d'atlas ≈ 0) : le « saute » vu au F5 vient de la marche
  hebdomadaire de `SetWind`, pas de la cuisson.
- ×8 c 1000,1500 plie très peu : abri moyen 0,17, 39/40 plantes jamais au-delà de la pose 2 même à
  force 1,0 [n=2] (lisière abritée près de la maison) — l'onde y est presque invisible, ce cadrage seul
  aurait masqué les deux effets. Le ② doit mesurer AUSSI un cadrage exposé (×4 c 1500,700 : abri 0,52).
- « Figée » se voit surtout au **calme → vent** (atlas à 1 pose, toutes les plantes à recuire) ; entre
  deux vents déjà levés, les poses atteignables sont déjà cuites (hystérésis CUISSON CADRÉE ②).

**Porte LISSAGE (② a) : OUVERTE** — 29–33 % > 5 % à ×4 [VM llvmpipe, n=1] ; 7,5 % à ×8 [n=1 sur 2].
Seuil 5 % gardé (l'écart au régime établi est net, aucun motif de l'ajuster).
**Porte POSE PENDANT RECUISSON (② b) : OUVERTE** — 41,7 % figées pendant 1,93 s > 1 s au calme→0,6,
×4 [VM llvmpipe chargée, n=1] ; fermée à ×8 (pic 10,0 %, pas > 10 %). Seuil 10 % gardé. Réserve : la
durée dépend de la vitesse de cuisson VM (charge 12–16) — au PC elle sera plus courte ; le ② re-mesure.
Note ② : le lissage (a) rend chaque image de montée « forcit » → `Apply` salit TOUTES les plantes à
chaque image de la rampe (observé sans dommage : figées ≤ 16,7 % pendant 0,33 s sur la rampe 10 s).

## §F5
(liste exhaustive écrite au ⑥)

## REPRISE
`/sprint-auto sprint_fenetre_meteo_rose` — reprend au premier tronçon « à faire » (② : les DEUX portes
sont ouvertes ; banc de contrôle = `-u 10` aux deux cadrages ci-dessus, avant/après).
