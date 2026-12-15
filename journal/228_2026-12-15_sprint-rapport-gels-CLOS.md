# 2026-12-15 — Sprint RAPPORT DES GELS (D154) CLOS côté code (①→④)

Sprint : `sprints/meta/outillage/sprint_rapport_gels/` · conception `docs/meta/outillage/conception_rapport_gels.md`.
Exécuté par `/sprint-auto`. Pur outillage (pont + vue) : il MESURE, ne corrige rien. Golden **`bce813af…` intact**
aux 4 tronçons, build C# vert. Pont 0.6.33 → **0.6.34**.

## Tronçons
- ① `cf25dd64` — pont : chrono construction du snapshot + `json.dumps` + octets émis (`*_step_prec`, valeurs du step
  précédent), `perf_report.emission`. Smoke VM [n=1, seed 42] : snapshot ~5,5 ms, JSON ~2 ms, ~41 Ko.
- ② `c95509d9` — fenêtres hors jeu (focus perdu / réduite) détectées (`WorldView.PerfHorsJeu.cs`) et exclues des
  stats par palier, du banc E et du rapport Z (`[HORS JEU]`) ; ligne « hors jeu » au rapport C.
- ③ `17bd6670` — « reste » ventilé : attente pont (verrou / aller-retour / parse, fil principal seul,
  `SimBridge.Chronos.cs`) · hors `_Process` · inexpliqué · CPU / mur (`WorldView.PerfReste.cs`) ; rendu Godot mesuré
  en permanence (repli `RenduMesurePermanent`) ; tick client = moteur + sérialisation + transport + parse + vue.
- ④ `46c5782c` — banc VM `capture_vm.sh -b smoke --gels` (gel pont ×4, `_Process` ×8, hors jeu ×16) +
  `tools/verifier_gels.py` : 5/5 attributions correctes [VM, 2 lancements]. Défaut du ③ corrigé (transport négatif :
  durée moteur relue dans la même réponse, `StepMoteurMs`).

## Mesures
- Coût mesure rendu permanente ~+0,7 ms/image [VM, 3 paires, bruit ±2 ms] → conservée, le PC tranche (`-M 0`).
- Lecture CPU processus 74-79 µs [VM, n=2], lue 1×/s (chaque image au banc E).

## Décisions en route
- Attente pont = cumul à part dans `SimBridge`, pas un poste `PerfPostes` (double compte évité).
- `PerfPostes.Retirer` ajouté (image exclue du banc E ne fausse pas le « reste »).

## Reste
`core/SimBridge.cs` 358 LDC (🟡 vigilance). Refactor auto-léger no-op (aucun fichier > 400). DETTE D154 close côté
code. F5 : checklist 7 points au §F5 de `00_etat.md` — le point 3 (observer pendant un tick turbo → « verrou » non nul)
tranche l'hypothèse D154.
