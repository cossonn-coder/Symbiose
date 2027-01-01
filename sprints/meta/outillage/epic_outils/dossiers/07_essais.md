# L'automate, le temps et les petits restes
Des parties d'essai qui disent vrai, et un orage quand on en a besoin.

## La nature
- Un jeune arbre venu seul est la relève du jardin, pas une mauvaise herbe.

## Le jeu aujourd'hui
- L'automate arrache ce qu'il n'a pas planté : 43 arbres sur 83 tués par lui [31 ans, graine 42, une partie].
- F12 peint le temps, le jardin ne le vit pas ; le moteur sait déjà imposer sec, pluie ou gel (`sim/temps_impose.py`).
- Fermer l'onglet laisse l'automate jouer, sans le montrer.

## Les options
- L'automate épargne les arbres et les jeunes des espèces posées.
- F12 impose le temps au vrai moteur.
- Restes : cartes de debug semi-transparentes, température du sol dans le même cycle, retour en arrière, fond à l'info-bulle, copie du panneau de l'automate, signe qu'il joue encore.

## Effets sur les autres thèmes
- L'epic Équilibre et l'epic Arbres ont besoin de parties sans arbres arrachés.

## Le coût
- Petit.

## Le conseil
- Tout prendre, en un seul sprint de petits travaux.

## Décisions
### DEC-14 — F12 : le temps imposé touche-t-il ton vrai jardin ?
- **État** : à prendre
- **Pourquoi** : un gel vécu pour de vrai tue des plantes.
- **Options** : A, sur une copie du jardin, qu'on quitte en rappuyant sur F12 ; B, sur le vrai jardin, avec ses morts
- **Conseil** : A, on essaie un gel sans rien perdre.
