# 02 — Mesurer ce que l'epic Sous-sol promet (Python, golden INCHANGÉ)
**Pourquoi** (Nico, 2026-12-30, accordé) : « il faut que les outils permettent de mesurer les résultats de l'epic sous-sol surtout, car il y aura forcément des choses à retravailler ». Le rapport dit quelles espèces vivent et meurent, rien de la terre. Use cases : `sprints/champs/sol/epic_sous_sol/01_cahier_des_charges.md`.
Tout se lit APRÈS le tick, dans `data/code/tools/simserver/`, dans un fichier neuf (`chronique.py` est déjà à 238 lignes). **N'écris rien dans `verif/` de l'epic**, et ne reprends pas ses scripts : le testeur doit rester indépendant.
## 1. La page « sous-sol »
Un relevé par saison, gardé par année ; texte de **4 Ko au plus**, aux années 1, 5, 10, puis tous les dix ans, et la dernière. Une clé à elle dans la réponse de `cmd_perf_report`, texte et brut, comme `chronique`.
- **Relève (UC-7)** : par vivace et par arbre, pieds posés à l'ouverture encore vivants, jeunes (`age_years` < 1), âge du plus vieux ; part de l'espèce la plus nombreuse.
- **Eau (UC-3, 4, 9)** : par tuile, avec la nature de sa terre, part de réserve du haut, du milieu et du fond (les champs `CHAMPS_EAU` de `cmd_fields` la calculent déjà) ; part des plantes qui ont soif et qui étouffent (`sim/semiologie.secheresse`, `asphyxie`, pures), moyenne de la saison et pire semaine.
- **Réseaux (UC-5, 6)** : pour `racines`, `bois`, `humus`, `parasite` (`CHAMPS_RESEAUX`, `reseaux_pont.py`), part des parcelles occupées et densité moyenne ; la même chose sur les parcelles bêchées, selon le temps passé depuis la bêche (`eco.coupes`, sens exact à vérifier).
- **Nourriture (UC-6)** : part des plantes pourpres, part de celles dont le signe dépasse 0,9 (Nico voit des plantes toutes violettes : le signe sature-t-il ?), cause `froid` ou `pauvre` (`semiologie.cause_pourpre`) ; azote et phosphore moyens par étage.
- **Arbres du bord (UC-1)** : par arbre, part des racines sous l'allée ou chez la tuile voisine, et ce qui le freine (`cause_bilan`).
- **En tête** : graine, monde, commit (point 3 du 01), et le nombre de semaines jouées avec l'automate sur le total. UC-7 se juge SANS jardinier : si l'automate a joué, la page le dit.
Un chiffre à fiabilité limitée porte sa limite entre crochets, collée à lui.
## 2. La même page sur la VM
`tools/chronique_run.py` passe déjà par `cmd_step_week` : il écrit aussi la page et son brut. Il tourne sans automate.
## 3. Comparer deux parties
`tools/comparer_parties.py --avant A.json [...] --apres B.json [...]` : lit les bruts du PC ou de la VM et rend un tableau Markdown, aux années communes, moyenne et étendue quand il y a plusieurs graines. Dit les écarts de conditions (graine, monde, automate, commit). Il compte, il ne juge pas.
Le brut doit donc suffire à lui seul : conditions, chronique, page sous-sol.
## Pièges à vérifier d'abord
- **Lire sans écrire.** `SousSol.cellule()` peut AJOUTER une cellule (`_ajouter`), `connue()` non ; mêmes doutes pour `racines_de` et ses caches. Une lecture qui change le monde fausse la partie sans toucher au golden, qui tourne hors serveur.
- **Coût** : mesuré sur `full` à dix ans, 3 % du pas au plus. Sinon, espacer les relevés, et le dire dans la page.
- Mondes sans sous-sol, pots, plantes sans mémoire de phosphore : ne jamais échouer.
## Preuve
Golden, population et vigueur inchangés. Deux ans de `full`, graine 42, avec et sans la page : mêmes plantes, mêmes champs, bit à bit. Page sous 4 Ko pour 160 ans fabriqués. Une plante assoiffée, une pourpre, une parcelle bêchée posées à la main sont comptées. `comparer_parties` rejoué sur deux petites parties de la VM.
Puis la première vraie mesure, trois parties en parallèle : `full`, 25 ans, graines 42, 7 et 2026, sans automate. Bruts et pages rangés dans `sprints/champs/sol/epic_sous_sol/mesures/resultats/`. C'est le point de départ de ce qui sera retravaillé.
