# ② Terme NID + couvain d'osmie (sprint NIDS POLLINISATEURS, D177)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier (le ① y a consigné l'entité `Hampe`),
`docs/faune/pollinisation/conception_nids_pollinisateurs.md` §4.2-4.3. Moteur seul. Golden **RE-FIGÉ, annoncé** :
la capacité de l'osmie et du bourdon devient limitée par le nid → dérive **localisée à ces deux champs** (et à ce
qui lit leurs densités : pollen reçu, nouaison). Toute autre guilde doit rester **bit-identique** (le vérifier :
comparer les champs des autres guildes avant/après sur un run court).

## Objectif
L'osmie et le bourdon ne prospèrent que là où ils peuvent nicher : `capacité = min(capacité nourriture, nid)`.
L'osmie garde sa génération dans les cavités tout l'hiver.

## À faire
1. **Spec de guilde** (`fields/population/spec.py`, `PollinatorSpec` / `TrophicSpec`) : un `nid_fn` **optionnel**
   (défaut `None`). Dans `fields/population/field.py`, si `nid_fn` est donné :
   `capacite = min(capacite, nid[r][c])` APRÈS l'expression actuelle. Sans `nid_fn`, ne rien évaluer de plus dans la
   boucle chaude (garder les expressions et l'ordre flottant des autres guildes **à l'identique**).
2. **Grille NID de l'osmie** (nouveau fichier `fields/population/nid.py`) : somme bornée [0,1], diffusée
   dégressivement sur ~300 cm autour de chaque source (patron de `fields/population/nichoirs.py`) :
   cavités LIBRES des hampes (①) ; structures `pile` (`eco.structures`) ; bûches de l'Atelier (`Tile.nichoirs`) ;
   plancher de lisière (`eco.lisiere`, s'il existe, poids faible). Poids = placeholders commentés.
   Les bumps additifs actuels `avec_nichoirs` et la part `pile` de `_osmie_habitat_grid` **migrent** dans le NID
   (habitat osmie = rondelle seule, comme les autres pollinisateurs). Le nichoir en cannes s'ajoutera au ④.
3. **Grille NID du bourdon** : anciens terriers = densité `mulot` (`eco.populations.get("mulot")`, grille nulle s'il
   n'existe pas) + touffes vivantes de `dactyle`/`fetuque` au plot + (1 − perturbation). Pondérations placeholders.
4. **Cache** : la grille NID ne se recalcule qu'une fois par semaine simulée (ou à la pose/retrait d'une source).
   Attention au sens des imports (`plants ← fields ← sim ← engine`) : le NID vit en `fields`, il lit l'`eco` et la
   tuile, jamais `sim`.
5. **Couvain d'osmie** (option B) :
   - **fin de nidification** (sortie de la fenêtre photopériodique de l'osmie, `daylen_*` de sa spec) : la densité
     locale d'osmies remplit les cavités libres autour d'elle → `hampe.couvain["osmie"]` (et sur les nichoirs) ;
     cavité occupée = plus libre ;
   - **émergence** (entrée dans la fenêtre au printemps suivant) : le couvain **émerge sur place** ; tant que la
     saison démarre, la capacité de l'osmie est aussi bornée par `émergence locale + immigration de lisière`
     (petit plancher). Le couvain se vide, les cavités se libèrent ;
   - **pertes** : hampe retirée avant émergence → couvain perdu ; hampe tombée en litière avant émergence → perte
     partielle (placeholder). Le geste `couper` viendra au ③ ;
   - le pont expose `occupee` sur les hampes (déjà prévu au ①).
6. **Tests** : nouveau `tests/test_nid_pollinisateurs.py` — jardin fleuri SANS cavité → osmie bornée bas ; même
   jardin avec hampes/pile/bûches → osmie haute (D177 résolu : le banc
   `sprints/joueur/outils/sprint_atelier_batiment/mesures/banc_effets.py` doit maintenant montrer un écart au pied
   des bûches) ; bourdon : terriers de mulot → nid ; couvain : hampe gardée l'hiver → osmies au printemps,
   hampe retirée → moins ; autres guildes inchangées au bit près ; déterminisme.

## Ne PAS faire
- Ne pas toucher la rondelle pollinisateur ni `sim/reproduction.py`. Pas de couvain pour le bourdon (colonie annuelle).
- Pas de chrysalides ni de contre-coûts (③). Pas de C#. Ne pas lancer `test_epaisseur_500ans`.

## Vérifier
- `python3 -m tests.test_golden` : nouveau hash, dérive expliquée dans `00_etat.md` (osmie/bourdon + lecteurs).
- Relancer `banc_effets.py` : écart osmie au pied des bûches > 0, consigner `[VM, n=1 seed 42]`.
- Perf `tools/profile_tick.py` `[VM, n=…]`, budget ≤ +3 % cumulé avec ①. Mettre à jour `00_etat.md`.
