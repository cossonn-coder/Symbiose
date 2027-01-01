# La mémoire du moteur
Un jardin éternel doit oublier ce qui ne sert plus.

## La nature
- Une graine gardée perd peu à peu son pouvoir de lever. Durée par espèce : à sourcer avant de figer.

## Le jeu aujourd'hui
- La mémoire monte de 4 Mo par an sans automate, 6 avec [VM, dix ans, graine 42, une partie chacune].
- Ce qui grossit le plus : le journal de l'automate, 3,5 Mo, et les graines du joueur, 2,2 Mo [an 10, taille une fois rangée, même mesure].
- Le journal de l'automate n'est jamais vidé ; les graines ne vieillissent jamais.
- Le reste de la hausse suit en partie le nombre de plantes ; pas encore expliqué en entier.

## Les options
- Journal de l'automate : garder les dernières années, résumer les autres. Choix technique, pris par Claude.
- Graines : les laisser vieillir, ou en plafonner le nombre.

## Effets sur les autres thèmes
- Génétique et gestes : des graines qui vieillissent donnent un sens à ressemer.

## Le coût
- Non mesuré.

## Le conseil
- Faire vieillir les graines : la limite vient alors de la nature, pas d'un chiffre arbitraire.

## Décisions
### DEC-12 — Trouver une limite, quitte à repenser le moteur
- **État** : prise le 2027-01-01

### DEC-13 — Les graines du joueur vieillissent-elles ?
- **État** : à prendre
- **Pourquoi** : elles s'accumulent sans fin, 14 337 à l'an 31 [une partie, avec automate].
- **Options** : A, oui, une graine trop vieille ne lève plus et quitte la réserve, plus ou moins vite selon l'espèce ; B, non, mais un nombre maximal par espèce ; C, toutes gardées, rangées de façon plus serrée
- **Conseil** : A, comme dans un vrai sachet oublié au fond d'un tiroir.
