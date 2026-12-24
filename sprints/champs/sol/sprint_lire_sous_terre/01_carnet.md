# 01 — Le carnet note la première fois (golden INCHANGÉ)
**But** : EX-41. Conception, point 1.
## À faire
1. Trois événements neufs dans le journal du joueur : `premiere_soif`, `premier_pourpre`, `premier_reseau_casse`. Une seule fois chacun par joueur, avec l'espèce et le lieu. Les deux premiers se lisent sur les plantes à la fin de la semaine
   (eau reçue, signe `pourpre`) ; le troisième, sur le résultat du geste `becher` (`reseau_coupe`). Détection hors du tick : voir le piège du carnet de sprint.
2. `CONCEPT_DE` et les gabarits des deux registres : soif → « eau » ; pourpre → concept des nutriments s'il existe, sinon le créer avec sa fiche (`sim/concept_corpus.py`) ; réseau cassé → le concept qui porte déjà le mycélium.
   Le pourpre a deux causes, froid et terre pauvre : garder dans l'événement celle qui valait ce jour-là.
3. Textes : à la première personne, une phrase, sans chiffre ni jargon ; le registre qui explique nomme la cause. Ton des gabarits voisins.
4. Ces événements donnent une preuve de maîtrise comme les autres : suivre `sim/maitrise_detection.py`, sans changer les seuils.
5. **Première soif** : la lire sur le signe que l'écran montre, `sim/semiologie.secheresse` (eau reçue × vaisseaux qui conduisent, depuis la correction 1 du sprint 2), pas sur `eau_recue` seule ni sur `drought_memory`. Le carnet et le port flétri disent
   ainsi la même chose la même semaine (EX-41).
## Preuve
Golden inchangé. Test neuf : chaque événement est noté une fois, pas deux ; le texte change au palier. `test_carnet`, `test_journal`, `test_maitrise_detection`, `test_voix_dispersion` verts.
