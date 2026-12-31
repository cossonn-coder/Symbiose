# Sprint LIRE SOUS TERRE — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 7 sur 7, après `sprint_releve_vivaces`). Conception : `docs/champs/sol/conception_lire_sous_terre.md`.
**Exigences** : EX-41 à EX-44 (`epic_sous_sol/02_exigences.md`) ; EX-43 et EX-44 se jouent à la recette. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons (golden INCHANGÉ partout)
| | Kickoff | État |
|---|---|---|
| 01 | `01_carnet.md` | codé le 2026-12-31, non commité |
| 02 | `02_encyclopedie.md` | à faire |
| 03 | `03_pont_du_trou.md` | à faire |
| 04 | `04_vue_godot_le_trou.md` | à faire |

## Vérifié au code le 2026-12-23
- **Piège** : le golden hache le journal du moteur ligne à ligne. Ajouter une ligne de journal dans le tick le fait bouger. Les premières fois se détectent donc hors du tick, là où le serveur consigne la semaine (`sim/journal.consigner`).
- Carnet : `sim/carnet.py`, lecteur seul ; table `CONCEPT_DE[(genre, cause)]`, deux registres (décrit, explique), seuil `SEUIL_CARNET` = 3 ; le registre se choisit à la lecture.
- Encyclopédie : `sim/encyclopedie.py`, types dans `encyclopedie_types.py` (7 onglets, dérivés des tables du moteur), textes dans `sim/encyclopedie_corpus/`, `sim/concept_corpus.py`, `sim/champignon_encyclo.py`. Trois niveaux au plus.
- `creuser` (`sim/actions/gestes.py` 740) baisse la parcelle et dérange le microbiome ; une cuvette retient l'eau. Le même verbe vise aussi la ceinture (`paysage.creuser_peripherie`).
- Palier ×8 = palier de référence du dessin ; ×16 et ×32 l'agrandissent.

## Ce que la relève a changé (tri du 2026-12-31)
- Points de départ : golden `3dd4c060…`, pont 0.6.61 (relu le 2026-12-31, après D149).
- Le premier pourpre d'EX-41 ne tient qu'à une plante, une semaine : voir 01, point 6.
- Bêche, arrosoir et sécateur s'ouvrent rangés à l'abri (D149, fait) : `saisir_outil` les y prend dès l'ouverture, `becher` marche ensuite comme avant.
- Le journal n'a que 200 lignes, 4 à 10 semaines : les premières fois doivent y échapper (01, point 1).

## Tronçon 01, fait le 2026-12-31 (golden `3dd4c060…` inchangé, pont 0.6.62)
- **Où** : `sim/premieres_fois.py` (détection, ligne de log, textes), `sim/signes_visibles.py` (la règle du pourpre visible, comparée au C# par le test), `tools/simserver/premieres_pont.py` (quand le serveur regarde). Test : `tests/test_premieres_fois.py`.
- **La note dure** : `sim/journal.py` saute ces trois genres quand il replie. « Déjà notée » vit à part, dans `journal[joueur]["premieres"]`.
- **Plante choisie** : celle qui montre le signe le plus fort cette semaine-là. Les pots ne comptent pas : ils n'ont ni haut ni fond.
- **En jeu** [`full`, graines 42, 7, 2026, une partie chacune] : soif à la 5e, 6e et 6e semaine jouée ; pourpre à la 33e, 29e et 27e, le même compte que celui du kickoff ; réseau cassé au premier coup de bêche. Après 52 semaines, les trois notes sont là et changent de texte au palier.

### Ce qui a changé par rapport au kickoff
- **La soif a deux causes, pas une.** « Le dessus a séché avant le fond » n'était vrai que sur une graine des trois : sur les deux autres la terre était sèche jusqu'au fond (`soif_fond`, descendu du pont dans `sim/semiologie.py`). La note garde celle du jour.
- **La soif n'est notée que si le haut de la terre est sec.** Une plante aux racines rongées ou aux vaisseaux rompus flétrit aussi en terre fraîche, et la note aurait accusé la terre.
- **Seul le réseau des racines compte pour le réseau cassé.** `reseau_coupe` prend le plus dense des trois ; ceux du bois et de l'humus n'aident personne à trouver son phosphore.
- **Le signe `pourpre` passe du concept `sol` à `phosphore`** (`signes_corpus.py`) : sinon la note du carnet et l'info-bulle se seraient expliquées à deux moments différents. C'est aussi ce qui fait ouvrir le concept par `debug palier3`.

### À décider : le palier du phosphore ne se gagne pas en jouant
La première fois découvre le concept et donne une preuve ; il en faut six pour le palier 3, et rien d'autre n'en donne. Hors `debug palier3`, vision ou réglage « carnet interprétatif anticipé », la note du pourpre ne dira donc jamais sa cause. Même trou que D95 (le concept `sol`, d'avant, l'avait aussi). L'eau se gagne par les soifs qu'on lève, la mycorhize en nommant les champignons. Combien de pourpres faut-il avoir vus pour comprendre ? C'est un choix de pédagogie, laissé à `/epic`.

### Pour le 02
- La fiche de concept `phosphore` est écrite (`sim/concept_corpus.py`) ; ne pas la refaire.
- Un concept rangé seulement dans `CONCEPTS` n'est toujours pas ouvert par `debug palier3`.

### Tailles (code pur)
`carnet.py` 318 (313 avant) et `tools/simserver/actions.py` 336 (333 avant), déjà en vigilance ; `commands.py` 298.

## §REPRISE
Tronçon 01 relu et commité. En route : le complément DEC-62 (une espèce vue pourpre = une preuve). Puis tronçon 02.
