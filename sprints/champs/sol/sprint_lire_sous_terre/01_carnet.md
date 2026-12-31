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
6. **Premier pourpre** (tri de la nourriture, 2026-12-25) : même principe, ne noter que le pourpre que l'écran MONTRE. Le signe du pont ne suffit pas : bien plus de plantes le portent qu'elles ne le montrent. La règle (il cède aux dégâts visibles, et à l'endurcissement en automne et en hiver, DEC-45) ne vit que dans la vue, `visuals/PlantRenderer.Pourpre.cs` : la reprendre en Python, à un seul endroit.
   **Les 40 semaines d'EX-41 n'en montrent plus qu'un** (compte refait le 2026-12-31, golden `3dd4c060…`) : le pont porte le signe dès la 29e semaine jouée, sur 34 plantes à la 38e ; l'écran ne le montre qu'à la 33e, sur une phacélie de la tuile S, pourpre 0,082 et endurcissement 0,049 pour un seuil de 0,05
   [`full`, graine 42, une partie, règle rejouée en Python]. Graines 7 et 2026 : 8 et 7 semaines, 1 ou 2 plantes [une partie chacune]. Refaire ce compte sur le jeu du jour AVANT de coder. S'il tombe à zéro, s'arrêter et le dire à `/epic` : ne pas noter un pourpre invisible, ne pas toucher aux seuils de la vue.
   La cause existe déjà : `cause_pourpre` (`sim/semiologie.py`), phrases dans `signes_corpus.VOIX_POURPRE`.
7. **Premier réseau cassé** (tri des champignons, 2026-12-25) : `reseau_coupe` existe, dans la réponse de `becher` (0 à 1, lu avant le geste, 0 sur un refus, parasite non compté ; `tools/simserver/reseaux_pont.py`). Rien à noter à 0. Seul le joueur bêche : l'automate n'a que la grelinette, qui ne coupe rien.
   La note qui explique dit que la bêche a coupé ce qui aidait la plante à trouver son phosphore, pas ce qui la « nourrissait » : rassasiée, elle n'en reçoit rien (DEC-53).
## Preuve
Golden inchangé. Test neuf : chaque événement est noté une fois, pas deux ; le texte change au palier. `test_carnet`, `test_journal`, `test_maitrise_detection`, `test_voix_dispersion` verts.
