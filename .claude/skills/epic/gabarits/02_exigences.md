# Exigences — epic <NOM>
<!-- Gabarit. Exemple rempli : à remplacer. Contrôlé par :
     python3 tools/verif/controle.py exigences <dossier-epic>
     python3 tools/verif/controle.py essais <dossier-epic>      (avant de demander l'accord)
Lu par script : un titre « ### EX-n — phrase vérifiable », puis TOUS ces champs. Valeur longue : lignes suivantes indentées.
- Sert : UC-n[, UC-m] ou « règle : golden », « règle : budget de tick »
- Genre : nouveauté | non-régression            - Preuve : machine | image | Nico
- Où : la donnée du pont. Absente aujourd'hui : écrire « à ajouter au pont par `sprint_x` » ; la ligne de base admet alors « non observable ».
- Essayé, sauf si la preuve est Nico : ce qu'on a mesuré et quand, sur un prototype hors dépôt ou sur le jeu actuel (la mesure existe-t-elle, le seuil est-il hors du bruit ?).
  Sinon « impossible avant le code, <raison> », pour un tiers des nouveautés au plus. Exemple : impossible avant le code, la commande `journal` n'existe pas et rien ne la remplace
- Banc ou temps imposé : citer l'exigence jumelle dans un jardin ordinaire (« jumelle : EX-n »). Part de plantes : écrire le minimum (« au moins 20 plantes »). Sinon, avertissement.
- État : à tester | passe | échoue | non observable | à jouer par Nico (seul champ modifiable une fois figé)
- Facultatifs, « non, <raison> » : Coupure (pas de preuve par coupure), Graine neuve (pas jugée sur une graine tirée après le code)
« sans objet » n'est admis que si la preuve est Nico. -->

### EX-1 — Arroser au pied mouille aussitôt la parcelle visée, et elle seule
- **Sert** : UC-1
- **Sprint** : `sprint_exemple_reserve`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : écart d'humidité, parcelle par parcelle, entre la partie arrosée et la même partie sans arrosage
- **Où** : `fields` → `humidite`, tuile E ; geste : `saisir_outil` arrosoir, puis `action arroser` au point (275, 375) cm
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 0 semaine (juste après le geste)
- **Seuil** : écart ≥ 0,4 sur la parcelle visée ; < 0,001 partout ailleurs
- **Essayé** : le 2027-01-01, jeu actuel : 0,52 et 0,55 sur la parcelle visée, 0 ailleurs [graines 42 et 7, une partie chacune]
- **État** : à tester

### EX-2 — Quatre semaines après, la parcelle arrosée garde une part sensible de l'eau reçue
- **Sert** : UC-1
- **Sprint** : `sprint_exemple_reserve`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le même écart d'humidité, sur la parcelle visée
- **Où** : `fields` → `humidite`, tuile E ; même geste qu'EX-1
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 4 semaines
- **Seuil** : écart ≥ 0,2 pour chaque graine
- **Essayé** : le 2027-01-01, prototype hors dépôt : 0,31 et 0,27, contre 0,04 et 0,03 sur le jeu actuel [graines 42 et 7, une partie chacune]
- **État** : à tester

### EX-3 — La terre arrosée se distingue à l'œil de la terre voisine
- **Sert** : UC-1
- **Sprint** : `sprint_exemple_vue`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : la teinte du sol au pied de la plante, en jouant UC-1
- **Où** : écran de jeu, palier ×8
- **Monde** : full
- **Graines** : sans objet
- **Durée** : 4 semaines
- **Seuil** : Nico retrouve la parcelle arrosée sans aide
- **État** : à jouer par Nico
