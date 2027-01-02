# Conception — un jardin éternel qui sait oublier
Figée le 2027-01-01 avec l'[epic Outils](../../../sprints/meta/outillage/epic_outils/00_epic.md) (DEC-12, 13, 15, 21, 23). Sprint : `sprints/meta/outillage/sprint_outils_limites/`.

## Ce qui grossit, et sa limite
| Quoi | Limite |
|---|---|
| Conflits entre plantes déjà réglés (ils retiennent des plantes mortes) | retirés aussitôt : personne ne les relit |
| Graines du joueur | elles vieillissent, comme dans la nature (DEC-21) |
| Journal de l'automate | trois ans de détail, puis un résumé par année |
| Récoltes gâtées | un an sur l'étagère, puis elles ont pourri et disparaissent (DEC-33) |
| Relevés de saison du rapport | gardés entiers, mais comprimés : 5 Ko par an au lieu de 170 [an 20, graine 2026, une partie] ; pas de plafond |

Essayé sur vingt ans, automate en marche : de l'an 12 à l'an 20, la mémoire monte de 0,1 à 0,2 Mo par an avec les limites, de 3,9 à 4,1 sans [VM, graines 42, 7, 2026, une partie chacune ; graines toutes mortes à dix ans dans cet essai].

## Les graines
Pleine force pendant D années, D propre à l'espèce ; puis la force baisse en ligne droite jusqu'à 0 à 2 × D, où la graine disparaît. La force multiplie l'indice de niche à la levée : une graine faible attend plus longtemps en terre. Le carnet prévient quand un lot commence à faiblir, donc D années avant la perte. Une graine plantée ne vieillit plus.
Durées et sources : DEC-21, `epic_outils/dossiers/06_memoire.md`.

## L'automate
Il épargne tous les ligneux et les jeunes des espèces posées, et arrache encore les herbes (DEC-23). Les jardins avec automate auront plus d'arbres : 90, 68 et 55 ligneux à l'an 20 au lieu de 33, 41 et 28 [graines 42, 7, 2026, une partie chacune].
