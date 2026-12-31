# 01 — Le carnet note la première fois (golden INCHANGÉ)
**But** : EX-41. Conception, point 1.
## À faire
1. Trois événements neufs dans le journal du joueur : `premiere_soif`, `premier_pourpre`, `premier_reseau_casse`. Une seule fois chacun par joueur, avec l'espèce et le lieu. Les deux premiers se lisent sur les plantes à la fin de la semaine
   (eau reçue, signe `pourpre`) ; le troisième, sur le résultat du geste `becher` (`reseau_coupe`). Détection hors du tick : voir le piège du carnet de sprint.
   Patron existant : `noter_fanaisons` (`sim/fanaison.py`), appelé par `cmd_step_week` (`tools/simserver/commands.py`) après le tick et avant `J.consigner` : une ligne ajoutée à `gs["log"]`, relue par `sim/evenements.py`. Le carnet et la maîtrise la lisent dans le même journal.
   La bêche écrit sa ligne au moment du geste ; elle entre au carnet au tick suivant, datée de la semaine du geste.
   **La note doit durer** (relu le 2026-12-31) : le journal ne garde que 200 lignes (`JOURNAL_MAX`, `sim/journal.py`), soit les 4 à 10 dernières semaines à partir de la vingtième [`full`, graines 42, 7, 2026, une partie chacune]. Rangée comme les autres, une première fois serait effacée avant que le joueur la comprenne, et le
   carnet ne pourrait plus en dire la cause au palier. Garder ces trois notes hors du repli, au plus trois par joueur, à leur place dans l'ordre des semaines. « Déjà notée » ne se lit donc pas dans les 200 lignes.
2. `CONCEPT_DE` et les gabarits des deux registres : soif → « eau » ; pourpre → aucun concept ne porte le phosphore (« azote » ne parle que d'azote) : le créer avec sa fiche (`sim/concept_corpus.py`, et `CONCEPTS` dans `sim/encyclopedie_types.py`) ; réseau cassé → « mycorhize », qui existe
   (`sim/champignon_encyclo.py`) et se gagne déjà en nommant les champignons. Vérifier que le raccourci `debug palier3` ouvre le concept neuf (`_CONCEPTS`, `tools/simserver/debug_pont.py`).
   Le pourpre a deux causes, froid et terre pauvre : garder dans l'événement celle qui valait ce jour-là.
3. Textes : à la première personne, une phrase, sans chiffre ni jargon ; le registre qui explique nomme la cause. Ton des gabarits voisins.
4. Ces événements donnent une preuve de maîtrise comme les autres : suivre `sim/maitrise_detection.py`, sans changer les seuils.
5. **Première soif** : la lire sur le signe que l'écran montre, `sim/semiologie.secheresse` (eau reçue × vaisseaux qui conduisent, depuis la correction 1 du sprint 2), pas sur `eau_recue` seule ni sur `drought_memory`. Le carnet et le port flétri disent
   ainsi la même chose la même semaine (EX-41).
6. **Premier pourpre** (tri de la nourriture, 2026-12-25) : même principe, ne noter que le pourpre que l'écran MONTRE. Le signe du pont ne suffit pas : bien plus de plantes le portent qu'elles ne le montrent. La règle (il cède aux dégâts visibles, et à l'endurcissement en automne et en hiver, DEC-45) ne vit que dans la vue, `visuals/PlantRenderer.Pourpre.cs` : la reprendre en Python, à un seul endroit.
   Trois morceaux : les dégâts devant lesquels il cède ; les seuils de `SeuilTeinte` (`visuals/PlantRenderer.cs`) ; et le plus fort des signes colorés gagne. Lire les intensités de `leaf_symptoms`, arrondies à trois décimales comme la vue les reçoit, et la saison du snapshot : la marge tient à un millième.
   **EX-41 porte sur 52 semaines depuis le 2026-12-31 (DEC-61)** ; les 40 premières n'en montrent qu'un (compte refait le 2026-12-31, golden `3dd4c060…`) : le pont porte le signe dès la 29e semaine jouée, sur 34 plantes à la 38e ; l'écran ne le montre qu'à la 33e, sur une phacélie de la tuile S, pourpre 0,082 et endurcissement 0,049 pour un seuil de 0,05
   [`full`, graine 42, une partie, règle rejouée en Python]. Graines 7 et 2026 : 8 et 7 semaines, 1 ou 2 plantes [une partie chacune]. **Compte refait après D149 (pont 0.6.61, même golden) : identique**, avec ou sans coup de bêche à la 30e semaine. Le pourpre se voit nettement à partir de la 43e semaine jouée, au printemps : 17, 7 et 12 plantes à la fois [graines 42, 7, 2026, une partie chacune].
   Ce sprint ne change pas le golden, le compte ne doit donc pas bouger. S'il tombe à zéro, s'arrêter et le dire à `/epic` : ne pas noter un pourpre invisible, ne pas toucher aux seuils de la vue.
   La cause existe déjà : `cause_pourpre` (`sim/semiologie.py`), phrases dans `signes_corpus.VOIX_POURPRE`.
7. **Premier réseau cassé** (tri des champignons, 2026-12-25) : `reseau_coupe` existe, dans la réponse de `becher` (0 à 1, lu avant le geste, 0 sur un refus, parasite non compté ; `tools/simserver/reseaux_pont.py`). Rien à noter à 0. Seul le joueur bêche : l'automate n'a que la grelinette, qui ne coupe rien.
   La note qui explique dit que la bêche a coupé ce qui aidait la plante à trouver son phosphore, pas ce qui la « nourrissait » : rassasiée, elle n'en reçoit rien (DEC-53).
## Preuve
Golden inchangé. Test neuf : chaque événement est noté une fois, pas deux ; le texte change au palier. La note d'une première fois est encore là, et s'explique au palier, après plus de 200 lignes de journal. `test_carnet`, `test_journal`, `test_maitrise_detection`, `test_voix_dispersion` verts.
