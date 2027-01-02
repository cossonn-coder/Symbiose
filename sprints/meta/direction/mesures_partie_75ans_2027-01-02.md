# Partie de Nico, 75 ans, 2027-01-02
Extrait de ses rapports C, Maj+C et Z, collés dans la conversation. **Une seule partie** : graine 42, monde `full`, commit `8a106ad5` (pont 0.6.73, limites de mémoire 01 à 04 comprises, sans la correction 1), automate branché 3861 semaines sur 3874. La partie entière est sur son PC (`partie_2027-01-02_14h41m08`, `.txt` et `.json`). Elle visait cent ans ; arrêtée par Nico vers l'an 75.

## Le jardin [graine 42, une partie]
| Année | plantes | espèces | arbres | trois premières |
|---|---|---|---|---|
| 1 | 89 | 38 | 15 | bourse-à-pasteur 9, minette 7, achillée 5 |
| 10 | 332 | 35 | 27 | trèfle 43, pissenlit 26, minette 25 |
| 20 | 320 | 31 | 31 | bambou 53, lierre 51, ortie 34 |
| 30 | 400 | 31 | 31 | lierre 81, bambou 53, ortie 49 |
| 40 | 495 | 29 | 31 | ortie 171, lierre 58, bambou 52 |
| 50 | 463 | 24 | 29 | ortie 135, framboisier 85, lierre 73 |
| 60 | 537 | 23 | 25 | ortie 194, bambou 96, framboisier 80 |
| 70 | 559 | 21 | 22 | ortie 195, bambou 113, lierre 83 |
| 75, en cours | 675 | 22 | 20 | ortie 231, bambou 149, lierre 118 |

- Vivaces et arbres posés encore là : 35, 31, 30, 26, 24, 22, 21, 21 sur 36 aux ans 1, 20, 30, 40, 50, 60, 70, 75.
- Derniers pieds d'arbres : cerisier an 41, hêtre an 57, pommier an 57, figuier an 58. Arbres : 116 levées, dont 56 noisetiers et 33 noyers ; 110 morts, dont 84 de moins d'un an (ombre 31, sécheresse 20, herbivorie 13).
- Terre du haut, % d'une terre au repos :

| An | 1 | 5 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 75 |
|---|---|---|---|---|---|---|---|---|---|---|
| azote | 111 | 67 | 70 | 67 | 94 | 104 | 111 | 133 | 91 | 144 |
| phosphore | 131 | 109 | 115 | 161 | 205 | 236 | 258 | 239 | 211 | 197 |

- À l'an 75, haut / milieu / fond : azote 144 / 68 / 137, phosphore 197 / 95 / 23.

## Mémoire du moteur, Windows [graine 42, une partie]
La colonne « RSS » du bilan est le PIC depuis le lancement, pas la mémoire du moment.

| An | 20 | 25 | 30 | 35 | 40 à 62 | 70 | 74 | 75 |
|---|---|---|---|---|---|---|---|---|
| pic, Mo | 134 | 139 | 145 | 153 | 153 | 159 | 162 | 165 |
| plantes | 320 | 365 | 400 | 441 | 365 à 574 | 559 | 597 | 680 |

À l'an 75 : 161 Mo sur le moment ; journal de l'automate 12674 entrées, carnet 200, graines 8258.

## Vitesse et écran, sur son PC
- Moteur : semaine médiane 1,35 s l'an 15, 1,40 l'an 20, 2,08 l'an 50, 2,32 l'an 74 [une partie, mode Turbo].
- Écran : 15 images par seconde au ×0,5, 23 au ×1, 25 au ×2, 29 au ×4 [un relevé].
- Au ×1 : 63 pages de dessin, 1008 Mo pour 8,4 Mo utiles (1 %), au-dessus du plafond de 1024 Mo avec le reste (1031).
- Pire à-coup : ×2→×4, 552 ms, l'image où 55 pages sont détruites d'un coup, 1760 Mo rendus [un cas].
