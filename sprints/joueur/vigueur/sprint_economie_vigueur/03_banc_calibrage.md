# ③ Banc de calibrage — un an de jardinier simulé

## Objectif
Régler les placeholders par la mesure, pour que Nico n'ait que le ressenti à juger.

## À faire
1. Outil `tools/banc_vigueur.py` : fait tourner la couche joueur SEULE (pas de monde, pas de plantes : quelques millisecondes), 3 ans de 52 semaines,
   par les vraies fonctions de `sim.vigueur` / `sim.corps`. Profils : calme (rien), régulier, acharné (dépense tout), alterné
   (3 semaines de travail, 1 de repos), saisonnier (hiver calme) ; chacun sans manger, puis en mangeant à sa faim.
2. Sortie : Vigueur dépensée par an, recharge moyenne, forme max, et semaines pour regagner la forme après un hiver, contre la première montée.
3. Critères :
   - acharné ET alterné peuvent dépenser plus par an qu'avant le sprint (880 au plus [calcul : 48 × 10 + 4 × 100, sans maîtrise]) ;
   - alterné ≥ 90 % d'acharné : souffler ne coûte presque rien ;
   - une semaine de repos isolée fait perdre moins de 10 % de la forme ; un hiver calme en fait perdre plus de la moitié ;
   - la forme se regagne en moitié moins de temps que la première fois, à ± 25 % ;
   - manger à sa faim apporte entre un quart et la moitié de la dépense annuelle d'un régulier ;
   - cueillir un arbre entier (effort × fruits mesurés : pommier 107-115, cerisier 961-1 864, figuier 298-357, noyer 29-119 [1 pied, 1 an, n=2 seeds])
     coûte moins que ce qu'il nourrit, pour chaque espèce.
   Si deux critères se contredisent, garder les placeholders et le dire dans `00_etat.md`.
4. Ajuster les constantes, reporter les valeurs retenues dans le doc §3, garder les critères tenus en test (`tests/test_corps.py`).
5. Mesurer sans rien changer : part de `tailler` dans une année, bonus de maîtrise à plusieurs accumulations → D85 (b), une phrase dans `00_etat.md`.

Tout chiffre écrit porte sa limite entre crochets, collée au chiffre (règle de Nico).

## Ne PAS faire
Changer les coûts des gestes, `PALIER_BONUS_K` ou la forme des formules sans Nico.

## Cadre commun
- Lire d’abord : `CLAUDE.md`, le `00_etat.md` de ce sprint, `docs/joueur/vigueur/conception_economie_vigueur.md`.
- **Golden** (depuis `data/code/`) : `python3 -m tests.test_golden` et `python3 -m tests.test_vigueur` ; `golden_hash.txt` ET `vigueur_hash.txt` INCHANGÉS.
  Aucun re-figeage prévu : si un hash bouge, c’est un bug.
- Zéro RNG ; aucun effet sur une plante ; pas de DeepSeek ; ne JAMAIS lancer `test_epaisseur_500ans`.
- Tests lents : lancer les suites indépendantes en parallèle, sans saturer la machine.
- Taille : `tools/compte_ldc.py` ; code neuf dans des modules neufs, commentaires pédagogiques en français.
- Fin : `00_etat.md` à jour (verdict, mesures, écarts), commit nommé fichier par fichier, push. Ne pas toucher aux dossiers
  `sprint_recolte_gardee` et `sprint_jardin_perenne` (autres conceptions en cours).
