# Des preuves solides
Quand on dit « bon », on sait dire pourquoi, et dans quelles conditions.

## La nature
- Un test qui passe encore quand on retire la nouveauté ne prouve rien.
- L'audit du sous-sol l'a vu sur la moutarde : quatre décisions et deux changements de référence auraient été évités.

## Le jeu aujourd'hui
- Six suites rouges de longue date, jamais triées (D218 g).
- La référence (golden) tourne sur deux tuiles presque nues pendant deux ans.
- Le testeur n'a ni le jeu de départ, ni une graine inconnue du codeur.
- Demander les tests d'un sprint lance aussi ceux des sprints à venir, 13 min par passe [une mesure].

## Les options
- Couper chaque nouveauté une fois, dans une copie du moteur : le test doit échouer.
- Une seconde référence, sur un jardin planté, à côté de l'ancienne.

## Effets sur les autres thèmes
- Moins de questions tardives à Nico (thème 1).

## Le coût
- Une seconde référence allonge chaque contrôle : à mesurer avant de la figer.

## Le conseil
- Tout prendre. Rien ne se voit en jeu ; une suite rouge qui cache un vrai défaut du jeu sera dite à Nico.

## Après la critique
- D97 (fichier de tests trop long) et D210 (d) (le test de la moutarde) se font ici.

## Décisions
### DEC-15 — Choix techniques pris par Claude : coupure d'essai obligatoire, seconde référence sur jardin planté, graine cachée, jeu de départ fourni au testeur
- **État** : prise le 2027-01-01
- **Pourquoi** : aucun effet visible en jeu ; à relire par Nico avec la conception.
