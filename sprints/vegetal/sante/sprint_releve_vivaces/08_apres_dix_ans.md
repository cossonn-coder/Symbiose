# 08 — Après dix ans, les plantes de lumière se ressèment encore (golden RE-FIGÉ si un réglage change, annoncé à Nico le 2026-12-30)
**Pourquoi** : DEC-57, réponse de Nico le 2026-12-30 : « c'est ok qu'une espèce envahi si les conditions lui sont propices et que c'est un comportement émergent. corrige maintenant. » Joué AVANT le 05.
**But** : un jardin laissé seul garde aussi achillée, armoise, lavande, thym et trèfle après dix ans. **Pas** un but : freiner l'ortie, la violette ou le bambou. Nico accepte qu'une espèce domine si le milieu la favorise.

## Ce qu'on sait
Sans automate, `full`, graines 42, 7, 2026, une partie chacune (`epic_sous_sol/mesures/resultats/partie_25ans_<graine>.json`) :
- vivaces et arbres posés encore là, sur 36 : 35, 34, 35 l'an 10 ; 26, 29, 27 l'an 25 ;
- les cinq s'éteignent dans les trois parties ; dernier pied mort de vieillesse 15 fois sur 15, et plus aucune naissance avant la fin (dernière naissance de l'armoise : an 6, 2 et 2) ;
- ce sont exactement les cinq espèces qui ont un `clair_requis`. Lu au code : leur graine a besoin de lumière DEUX fois, à la chute (`sim.clonal.chance_de_prendre`) puis à la levée (`sim/succession.py`).
**Supposé, jamais mesuré après l'an 10** : le jardin se referme et leurs graines n'ont plus de lumière. À prouver ou à démentir AVANT de toucher un réglage.

## À faire
1. **Mesurer où la lignée se casse**, sans rien changer, par année et pour ces cinq espèces, ans 5 à 25 : part des parcelles au-dessus de chaque seuil de `clair_requis` ; graines produites (fécondation comprise), perdues à la chute, mangées par le mulot, refusées à la levée et pourquoi (lumière, place, tapis, eau, chaleur) ;
   jeunes levés et leur cause de mort. En témoin, une vivace qui tient (menthe ou fraisier). `mesures/releve_vivaces.py` du sprint sert de base. Trois graines ensemble, en arrière-plan, `nice -n 15`, cinq processus au plus.
2. **Dire la cause en une phrase, avec son chiffre.** Si ce n'est pas la lumière, suivre la vraie.
3. **Corriger à l'endroit qui casse**, en ne touchant qu'aux valeurs marquées « supposé » dans les fiches et les conceptions, une à la fois, mesurée avant et après, avec une raison de naturaliste (source si possible). Régler sur une période courte autour de la cassure, confirmer sur 25 ans : **deux essais de 25 ans au plus**.
   Si la lumière est comptée deux fois à tort, le corriger est permis, sauf que l'achillée envahissait quand elle ne l'était qu'une [essai de cinq ans, en tête de `sim/releve.py`] : regarder ce qu'elle devient, et pourquoi.
4. **Interdits** (philo #2) : plafond ou bonus par espèce, repousse forcée, graine qui apparaît sans mère, jardin éclairci d'office. Une plante de lumière doit continuer à manquer là où il fait sombre.
5. Visé, sans être une exigence : 30 vivaces et arbres posés sur 36 l'an 25, sur chaque graine. **Si deux essais n'y suffisent pas, ou s'il faut un mécanisme neuf** (clairières, chute d'arbres, réserve de graines qui dure) : garder ce qui aide vraiment, ou rien, écrire dans `00_etat.md` ce qui manque et ce qu'il faudrait concevoir, et s'arrêter là.

## Preuve
- Avant et après, 25 ans, trois graines : vivaces présentes, pieds de chacune des cinq, plus nombreuse espèce, plantes, temps moyen d'une semaine.
- **EX-32 à EX-34 toujours tenues à dix ans** ; EX-35 relevée. Si elle est dépassée, dire si le milieu l'explique : depuis la réponse de Nico, ce n'est plus un défaut en soi, mais c'est à lui dire.
- Golden, population : re-figés seulement si un réglage change, avec la preuve qu'en remettant l'ancienne valeur en mémoire on retrouve les empreintes d'avant (`cb09c404…`, `9d1f5b81…`). Vigueur inchangée. Suites du sprint vertes, un test du réglage neuf.
- Conception `docs/vegetal/sante/conception_releve_vivaces.md` et textes de l'encyclopédie mis à jour s'ils ne disent plus vrai.
