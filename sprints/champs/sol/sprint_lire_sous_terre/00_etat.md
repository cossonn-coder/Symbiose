# Sprint LIRE SOUS TERRE — état
Dans l'epic `sprints/champs/sol/epic_sous_sol` (sprint 7 sur 7, après `sprint_releve_vivaces`). Conception : `docs/champs/sol/conception_lire_sous_terre.md`.
**Exigences** : EX-41 à EX-44 (`epic_sous_sol/02_exigences.md`) ; EX-43 et EX-44 se jouent à la recette. Ne rien écrire dans `epic_sous_sol/verif/`.

## Tronçons (golden INCHANGÉ partout)
| | Kickoff | État |
|---|---|---|
| 01 | `01_carnet.md` | à faire |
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

## §REPRISE
Rien de codé. Prochain geste : tronçon 01, une fois `sprint_releve_vivaces` conforme.
