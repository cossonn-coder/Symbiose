# Conception — des preuves solides, des captures fiables
Figée le 2027-01-01 avec l'[epic Outils](../../../sprints/meta/outillage/epic_outils/00_epic.md) (DEC-15, DEC-16, DEC-25). Complète [`conception_epic_scrummaster.md`](conception_epic_scrummaster.md) §5. Sprint : `sprints/meta/outillage/sprint_outils_preuves/`. Rien ne change en jeu.

## Ce qu'un verdict doit prouver
1. **Le test mesure l'effet.** Chaque nouveauté est coupée une fois, dans une copie du jeu : son test doit alors échouer. Un test qui reste vert, ou qui plante, est refusé.
2. **On sait quand c'est vrai.** Chaque verdict porte son monde, ses graines et les valeurs qu'il a forcées.
3. **Le codeur n'a pas réglé sur les graines du test.** Une graine neuve est tirée du dernier commit : personne ne la connaît avant la fin du code.
4. **On compare au vrai départ.** Le testeur reçoit une copie du jeu d'avant l'epic.

## Le filet du moteur
- **Un seul outil** lance toutes les suites. Une suite qui ne vérifie rien compte comme rouge.
- **Deux références.** L'ancienne (deux tuiles, deux ans, 5 s) reste seule juge d'un re-figeage. La neuve (jardin `full`, 52 semaines, graine 42) voit ce que l'ancienne ne voit pas. Essayé le 2027-01-01 : couper le perchoir des merles sous les arbres change la neuve, pas l'ancienne ; 34 s de calcul ; deux processus séparés donnent la même empreinte [une graine].

## Les captures
- L'écran virtuel est choisi libre par Xvfb lui-même (`-displayfd`, essayé : trois serveurs à la fois).
- Une image manquante donne une erreur et son compte.
- Les 16 prises de texture du PC de Nico sont une option, rappelée dès qu'un shader a changé.
