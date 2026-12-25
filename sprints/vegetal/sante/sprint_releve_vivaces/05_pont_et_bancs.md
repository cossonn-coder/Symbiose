# 05 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-2 et EX-32 à EX-40 existe dans le pont.
## À faire (version du pont incrémentée)
- Vérifier que `plants[]` porte `age_years` et `cause_bilan` pour toutes les plantes ; les ajouter sinon.
- `plants[].cycle` (« vivace », « annuelle », « bisannuelle »), lu sur `life_cycle` : EX-33 et EX-34 comptent une PART des vivaces posées, quel que soit leur nombre (DEC-35). Aucune liste d'espèces écrite en dur.
- Banc **`touffes_allee`** : deux tuiles, une allée ; bambou, ortie, menthe et framboisier d'un côté, assez loin les uns des autres ; terre riche et claire en face, vide ; sans herbes sauvages. Le geste `becher` s'y joue au bord.
- Banc **`menu_ravageurs`** : ortie, thym, lavande, et basilic, du même âge, avec la même quantité de chenilles et de limaces sur chaque plante (`force_faune`), et sans prédateurs. Le catalogue n'a pas de laitue
  (vérifié le 2026-12-23) : le basilic suffit, EX-37 le permet.
- EX-38 et EX-39 se jouent sur `full` avec `temps_impose` et la tranche `gel` : vérifier que la semaine imposée gèle vraiment les feuilles, sur les trois graines.
  Constat du sprint 2 (`sim/temps_impose.py`) : la clé est la semaine AFFICHÉE, le moteur vit la précédente. Le `gel` ne passe sous zéro que la nuit, sur terre nue, jusqu'à la semaine 9 du moteur au moins ; le jour, l'air reste au-dessus de zéro dès la
  semaine 4. Trop tard dans le printemps, ou sous un couvert, il ne gèlera rien : choisir la semaine d'après cela.
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Jouer EX-36 à EX-40 par le pont, chiffres dans `00_etat.md`. Rejouer les exigences des sprints précédents que la relève peut déplacer : EX-7, EX-10, EX-17, EX-18.
Ajout du 2026-12-25 (tri des champignons), marges minces au verdict : EX-31 (4 tuiles sur 8 la même semaine, pile au seuil, graine 2026) ; EX-49 (15 % pour 10, graine 42) ; EX-29, dont les plantains se mettront à semer au tronçon 01.
`tools/simserver/serialize.py` est à 382 lignes de code : une clé neuve de `plants[]` se fabrique dans un fichier à part, comme `racines_pont.py`.
