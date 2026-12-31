# Verdicts après l'audit, EX-29 reprise, 2026-12-31
Commit testé : `df984a7d`. Mode : test à reprendre, EX-29 seule (texte précisé par DEC-64) ; les exigences du même fichier rejouées. Contrôle imports : conforme. Tableau rejoué par l'orchestrateur, pas le récit du testeur.

| Exigence | Verdict | Mesure | Graines |
|---|---|---|---|
| EX-24 | passe | parasite sur la souche occupée / libre : 42 → 0.68/1.68, 7 → 0.77/1.92, 2026 → 0.58/1.46 | 42, 7, 2026 |
| EX-45 | passe | affaibli : réserves en moins avec le parasite ; sain : écart : 42 → 56.6% ; 0.0000, 7 → 82.3% ; 0.0000, 2026 → 60.0% ; 0.0000 | 42, 7, 2026 |
| EX-28 | passe | réseau après moutarde / après blé : 42 → 0.07/0.55, 7 → 0.07/0.56, 2026 → 0.08/0.61 | 42, 7, 2026 |
| EX-29 | passe | plantains × semaines pourpres après moutarde / après blé : 42 → 230/6, soit +224 (sucres, pour information : 428.9/489.6), 7 → 220/0, soit +220 (sucres, pour information : 291.0/352.4), 2026 → 242/10, soit +232 (sucres, pour information : 346.9/422.7) | 42, 7, 2026 |
| EX-30 | passe | azote du milieu fin d'hiver, sous moutarde / terre nue : 42 → 0.517/0.971, 7 → 0.471/0.887, 2026 → 0.515/0.983 | 42, 7, 2026 |

**Le test peut échouer** : sur une copie du jeu où la moutarde nourrit les champignons comme les autres plantes, EX-29 échoue sur chaque graine, +15, +6 et +27 pour 100 demandés [graines 42, 7, 2026, une partie chacune, mesuré par le testeur ; mêmes comptes de pourpre que la copie jouée par l'orchestrateur avant la reprise].
**Test modifié** : `ex_champignons.py`, lecture d'EX-29 seule ; diff relu.
**Les autres exigences** n'ont pas été rejouées : depuis `verdicts_2026-12-31_sprint_lire_sous_terre.md`, seuls deux phrases du cèpe, une liste de test et un commentaire ont changé dans le jeu, golden inchangé.

**Compte de l'epic** : 50 exigences ; 46 tenues, **1 échoue (EX-2, DEC-59)**, 3 attendent Nico (EX-26, EX-43, EX-44).
**Conclusion : conforme**, sauf EX-2.
