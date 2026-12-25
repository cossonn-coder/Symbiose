# 2026-12-25 — Sprint L'AIR QUI SÈCHE, codé, vérification à venir (epic sous-sol, 3 sur 7)

`/sprint-auto` dans `/epic sous-sol`, 4 tronçons, de nuit, sans Nico. Golden `5dabf913…` → `f82ef1b9…` (①) → `2ec91ffb…` (②), annoncés. Population `28f6db08…` → `db6b2784…`. Vigueur 137/137. Pont 0.6.54. Ferme D204 si le testeur confirme.

## Livré
- ① La terre et les plantes sèchent de nouveau selon la chaleur, le ciel et le vent (demande de Nico, DEC-39). Un coin abrité garde son eau.
- ② Une terre manque d'air quand ses gros trous sont pleins, et une racine en demande moins au froid (DEC-42). L'argile n'étouffe plus les plantes en temps ordinaire.
- ③ `drainer` enlève l'eau en trop et laisse la réserve ; `deriver` dit quand l'eau coule déjà plus bas que la terre ; fiches et carnet corrigés. Pont : trois temps imposés de plus, option `sans_abri`.
- ④ La pastille d'« asphyxie » montre l'eau de la terre et non la flaque. Huit captures.

## Mesuré par les codeurs (le testeur juge à part)
- Eau perdue sous une canicule imposée : 1,17 à 1,20 fois celle d'un beau temps ; eau gardée à l'abri par grand vent : 1,28 fois [graines 42, 7, 2026, une partie chacune].
- Plantes d'argile qui étouffent, ans 2 et 3 : 33, 10, 22 % avant, 0 % après [mêmes graines].
- Jardin un peu plus sec : 4 à 12 % de plantes en moins à deux ans [mêmes graines].

## Appris
- Une canicule du jeu, plus douce que celle qu'on impose, ne se distingue presque pas d'un beau temps à l'œil : 51 % de terre craquelée contre 45 % [graine 2, une partie]. L'exigence se mesure, elle ne se voit pas encore.
- Une bonne part de l'avantage de l'argile l'été venait de sa nourriture : à nourriture égale il passe de 2,17 à 2,73 à 1,35 à 1,65 [graines 42, 7, 2026].
- Un agent peut se figer sur une commande qui ne démarre jamais (deux fois en une soirée). Une surveillance qui réveille l'orchestrateur a ramené la perte de 3 h 19 à 23 min.

## Reste
Vérification par le testeur, tri des découvertes (`sprint_air_qui_seche/00_etat.md`), cinq points à l'écran dans « À regarder à la recette » de `epic_sous_sol/00_epic.md`.
