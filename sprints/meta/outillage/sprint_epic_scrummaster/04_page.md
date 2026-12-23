# ④ Page interactive de l'epic

**Lire** : `CLAUDE.md`, `00_etat.md`, conception §8, gabarits de ①.
**Golden** : intact.

## À faire
1. Une page HTML autonome, **pensée pour un téléphone tenu à la main**, quatre vues : carte du système (toucher un acteur → donne, reçoit, existe, manque), thèmes en
   diapositives à faire glisser, décisions (prises / à prendre), suivi (use cases → exigences → verdicts).
2. Un script `tools/verif/page_epic.py` qui la produit depuis les fichiers de l'epic. La carte et les dossiers ont besoin d'un format simple lisible par script : le fixer ici, et
   l'ajouter aux gabarits.
3. Publication en page **privée** (outil d'artefact de la session, dont lire le guide avant). Même adresse à chaque mise à jour. Adresse notée dans `00_epic.md`.
4. Dire dans `/epic` quand la mettre à jour : après chaque tour de questions, chaque verdict, chaque arrêt.

## Contraintes
- Français accentué, noms d'espèces en français, phrases courtes : Nico découvre le domaine biologique.
- Chiffres fragiles : limite entre crochets collée au chiffre, jusque dans la page.
- Aucune donnée personnelle (nom, e-mail, chemin du poste).
- Un sous-agent peut ne pas avoir l'outil de publication : alors produire le fichier, et l'orchestrateur publie.

## Fini quand
Page produite avec un exemple tiré de D195 (racines, champignons, sol, plantes), vue en capture à la largeur d'un téléphone (environ 390 px), sans débordement, chaque vue atteignable au pouce.
