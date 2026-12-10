# 2026-12-10 — F5 de CUISSON CADRÉE validé + arrêt de DeepSeek

**F5 (Nico, PC HD 4600, pont 0.6.27)** — sprint archivé sous `sprints/_clos/sprint_cuisson_cadree/`.
- Pan à la main ×16/×32 : fluide, sans à-coup, sans crash.
- Rapport C : « réservés vides » 0 % à tous les paliers [PC, n=1]. « Reste » de la pire fenêtre
  26-35 ms/image presque identique de ×0,5 à ×32 [PC, n=1] → plancher ~30 FPS indépendant du zoom :
  **porte ③ reste fermée**.
- Rapport Z : pire image ×8→×16 441 ms [PC, n=1], dominée par « plantes _Draw » → pinceau CPU, reste en D146 (t).
- Vent qui forcit/faiblit : non vérifiable, rien ne laisse observer le vent.

**Retours versés en dette (aucune dette neuve)** : D146 (q) fenêtre météo à refaire en splats ×32 +
réductible comme un onglet ; D146 (x) rose des vents à acquérir au catalogue, affichée au-dessus de la
fenêtre météo, elle-même à débloquer ; D148 **bug** : semis d'intérieur « prêts à repiquer » dès le semis,
et ne se repiquent pas dehors (priorité 🟠).

**DeepSeek arrêté** (Nico : « n'essaie plus de te connecter au module deepseek », jugé peu utile) :
section retirée de `CLAUDE.md`, consignes retirées de `/sprint-auto`, `/conception`, `/analyzer`, `/advisor`
(plus de `--deep`). Scripts `deep_dive.py` / `alleger.py` et `docs/meta/agent/deepseek_protocol.md` gardés
comme archive.
