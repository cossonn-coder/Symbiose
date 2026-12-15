# ④ Banc VM de validation + §F5 + clôture (D154 D6)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/meta/outillage/conception_rapport_gels.md`.
Prérequis : ①②③ commités.

## Objectif
Prouver sur la VM (Xvfb, `tools/perf_vm.sh` / `tools/capture_vm.sh`, lis-les pour choisir lequel
étendre) que le rapport attribue correctement chaque gel, avant que Nico ne s'y fie au PC.

## Intention
- Un mode de banc (argument de capture, pas de touche joueur) qui provoque, à des instants connus :
  (1) un **appel synchrone au pont pendant un step en vol** (gel « attente du pont ») ;
  (2) une **attente forcée sur le fil principal** hors pont (ex. `OS.DelayMsec`) → doit tomber dans
  « inexpliqué » ou le poste de l'endroit, pas dans « attente pont » ;
  (3) une **perte de focus simulée** (si Xvfb ne la produit pas, appeler directement le même chemin de
  code que la notification) → fenêtre « hors jeu », exclue.
- Le banc écrit le rapport C dans un fichier et un test (ou le script) **vérifie** chaque attribution
  (seuils larges : la VM est lente).
- **Coût de la mesure du rendu permanente** (garde D2) : mesurer FPS/image avec et sans, n≥3 fenêtres ;
  consigner au §Mesures avec sa limite entre crochets [VM, llvmpipe — à relire au PC]. Si > 1 ms/image
  sur la VM, NE PAS basculer : noter, c'est le PC qui tranche.
- Clôture : §F5 de `00_etat.md` (checklist pour Nico : lancer une partie, zoomer, observer une plante
  pendant un tick, quitter la fenêtre, copier le rapport C), D154 → « close côté code » dans `DETTE.md`,
  `BACKLOG.md` si concerné.

## NE PAS
- Pas de journal (l'orchestrateur s'en charge). **Golden inchangé.** Ne pas lancer test_epaisseur_500ans.
