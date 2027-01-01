# Sprint OUTILS, LES PREUVES
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_preuves_captures.md`](../../../../docs/meta/outillage/conception_preuves_captures.md). Exigences : EX-3 à EX-9, EX-31, EX-32. Outillage seul : golden `5c8dec87…` et pont intouchés d'un bout à l'autre, rien à essayer en jeu, pas de tronçon vue.

| Tronçon | Quoi | État |
|---|---|---|
| `01_socle_du_testeur.md` | DEC-25 : les tests peuvent lancer nos outils. **Codé AVANT la ligne de base de l'epic** | à faire |
| `02_verdicts.md` | coupure d'essai, conditions, tri par sprint, graine neuve, jeu de départ (EX-3, 4, 5, 31) | à faire |
| `03_toutes_les_suites.md` | un outil, puis zéro suite rouge (EX-6) | à faire |
| `04_bancs_honnetes.md` | bancs qui ne testent pas ce qu'ils disent ; `test_croissance` scindé | à faire |
| `05_seconde_reference.md` | le jardin planté (EX-7), `/curator` réparé | à faire |
| `06_captures.md` | écran libre, échec bruyant, 16 prises, banc de la pièce, fiche F2 (EX-8, 9, 32) | à faire |

Ordre : tel quel. Le 04 et le 05 supposent le 03.

## Règles communes
- **Interfaces des outils** : elles sont écrites dans `02_exigences.md` de l'epic, « Interfaces des outils ». Le testeur écrit ses tests dessus avant le code : options, clés de sortie et codes ne changent pas. Un vrai empêchement se signale, il ne se contourne pas.
- Codeur : ne rien écrire dans `verif/` de l'epic.
- Un vrai défaut du JEU trouvé en réparant une suite : ne pas le corriger, ne pas adoucir le test. L'écrire ici, « Défauts du jeu trouvés », avec sa mesure ; le chef d'orchestre le dit à Nico et ouvre la dette.
- `test_epaisseur_500ans` ne se lance JAMAIS (Nico).
- Mesures longues : en parallèle, 8 à la fois au plus (16 cœurs, 11 Go de mémoire).

## Hors du sprint
D199 (c), la faune qui dépend de l'ordre des tuiles : défaut du moteur, reste en dette.

## Défauts du jeu trouvés
Aucun à ce jour.

## §REPRISE
Rien n'est codé. Prochain geste : tronçon 01, puis la ligne de base de l'epic, puis 02.
