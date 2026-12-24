# 04 — Dix ans, et une faune plus légère
**But** : EX-2, EX-32 à EX-35. C'est le tronçon qui juge les cinq sprints ensemble.
## À faire
0. **À tenir** : cinq vivaces posées sur six encore là (EX-33) ; un pied de moins de trois ans chez la moitié des vivaces basses posées (EX-34, `age_years`) ; à la fin de CHAQUE année, 100 pieds et un tiers des plantes au plus par espèce (EX-35).
1. **Dix ans, trois graines, automate éteint**, contre le commit de départ de l'epic (noté dans `00_epic.md`), lancés ensemble. Relever : vivaces présentes, âges, pieds par espèce, réseau du parasite, arbres morts et leur cause,
   temps de la semaine sur dix ans et sur la dernière année.
   Deux outils de `epic_sous_sol/mesures/` à adapter d'abord : depuis le sprint 1 le tick est coupé en `passe_milieu.py` et `passe_vivant.py`. `chrono_tick.py` ne voit plus que de grosses étapes ; `releve_vraie_vitesse.py` remplace
   `emettre_ramets` dans `boucle`, où cela ne fait plus rien, sans erreur : viser `sim.engine.passe_vivant`.
2. **Faune, sans changer un résultat** : une espèce endormie (`phenology` nulle) n'a pas besoin de sa nourriture ni de son habitat, sauf ce que relisent `activite()` et `faim()`. Les calculer seulement si on les lit. Puis les lectures
   communes à plusieurs espèces : une fois par semaine et par tuile. Outil : `epic_sous_sol/mesures/part_faune.py`. Preuve : golden, population et vigueur INCHANGÉS.
3. **Si une exigence manque** : ne toucher qu'aux valeurs marquées « supposé » dans les fiches et les conceptions, une à la fois, avec la mesure avant et après. Jamais de plafond d'espèce ni de repousse forcée : la place, la lumière,
   la terre et les ravageurs décident. Au plus trois tours de dix ans ; ensuite écrire dans `00_etat.md` ce qui manque et ce qui a été essayé, et s'arrêter là.
4. **Coût** au-dessus de +20 % après la faune : le dire avec la répartition par phase. L'ordre prévu : regrouper les étages en une passe, puis la question de DEC-17 à Nico.
## À ne pas faire
Lancer `test_epaisseur_500ans`. Changer une exigence ou un seuil.
