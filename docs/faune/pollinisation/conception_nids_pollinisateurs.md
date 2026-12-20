# Conception — NIDS DES POLLINISATEURS (D177)

**FIGÉE le 2026-12-20** (`/conception D177`, Nico). Sprint : `sprints/faune/pollinisation/sprint_nids_pollinisateurs/`
(6 tronçons). Golden **re-figé de façon maîtrisée** aux tronçons ① et ② (③ si dérive), annoncé dans chaque kickoff.

## 1. Le problème

D177 est née d'un constat du sprint ATELIER BÂTI ② : les bûches percées de l'Atelier n'ont **aucun effet** sur l'osmie
en monde `full`. Le trou est plus large que les nichoirs (vérifié au code le 2026-12-20).

1. **Nourriture et nid s'additionnent.** Pour toute guilde, `capacité = clamp(0,80·ressource + 0,45·habitat)`
   (`fields/population/field.py`). Assez de fleurs remplissent donc le jardin d'osmies **sans une seule cavité**.
   Or un nid et une fleur ne se remplacent pas : il faut les deux, et le plus rare des deux fixe la limite
   (loi du minimum de Liebig).
2. **L'« habitat » des pollinisateurs ne contient aucun nid.** C'est `rondelle pollinisateur / 3`
   (`resources._pollinisateur_habitat_grid`). Or cette rondelle est posée par les **floraisons** (effets
   `add_rondelle` des Astéracées, Lamiacées, adventices, aromatiques…), et presque jamais retirée. C'est un cliquet :
   3/3 dès la semaine ~10 en monde `full`, donc un habitat à 1 pour toujours. Les fleurs sont comptées deux fois.
3. **D'où l'écrêtage.** Les nichoirs de l'Atelier (+0,60), la pile de bois (+0,40) et la ruche (+0,40) sont inertes
   dès que le jardin fleurit.

## 2. La biologie

- **Osmie** (*Osmia bicornis / cornuta*), abeille solitaire maçonne. Elle **ne creuse pas** : elle pond dans des
  cavités existantes (tiges creuses ou à moelle, galeries du bois mort, trous de mur). Elle cloisonne avec de la
  terre et ferme l'entrée d'un **bouchon de terre**. Elle butine à quelques centaines de mètres au plus. Les larves
  passent **toute l'année dans la tige** et les adultes sortent au printemps suivant. Dans un verger fleuri,
  **ce sont souvent les cavités qui manquent**. C'est pour ça que les arboriculteurs posent des nichoirs en cannes,
  et ça marche.
- **Bourdon.** La reine fonde au printemps, souvent dans un **ancien terrier de rongeur** ou au pied d'une
  **touffe de graminée**. Il n'a pas de couvain à travers l'hiver dans une tige (la colonie est annuelle).
- **Leçon de permaculture.** Faire place nette à l'automne (couper, brûler les tiges sèches) détruit la génération
  suivante d'osmies et les chrysalides qui hivernent. **Le jardin trop propre se vide.** Mais laisser les tiges
  a aussi un prix : les spores des maladies passent l'hiver sur les débris, et les limaces s'abritent au pied.
  C'est un vrai arbitrage, pas une bonne réponse unique (philo #6 : observer → tester → conclure).

## 3. Décisions (Nico, 2026-12-20)

| # | Décision |
|---|---|
| N1 | Portée : **osmie + bourdon**. Toutes les autres guildes restent **bit-identiques**. |
| N2 | La **rondelle pollinisateur ne change pas** : elle sert aussi au jeu physique et au brassage génétique (`sim/reproduction.py`). Le NID est un terme **distinct**. |
| N3 | Cavités naturelles = **tiges creuses ou à moelle sèches** + **bois mort**. Golden re-figé dès qu'il le faut. |
| N4 | **Hampe sèche debout** créée pour les herbacées à tige creuse ou à moelle, jusqu'à la sortie des osmies (fin de printemps, réglable par espèce), puis litière. |
| N5 | **Couvain dans les tiges (option B)** : les tiges occupées portent la génération suivante ; les couper l'hiver la tue. Le carnet le constate ; l'interprétation vient au palier de maîtrise. |
| N6 | **Bambou** : cavité seulement sur chaume mort ou cassé. Couper du bambou → **cannes** → **nichoir en cannes** construit à l'Atelier, posable. Bûches percées de l'Atelier inchangées. |
| N7 | Usages retenus : osmie, hivernage coccinelle/chrysope, chrysalides du papillon, graines gardées, contre-coûts ; perchoir et ombre **dosés** ; matériau minimal (couper → paillage/carbone). |
| N8 | Hors sprint → **5 dettes de conception** (§8). Les parasites des nids sont en dette. |

## 4. Le modèle

### 4.1 La hampe sèche (entité distincte)

Une hampe sèche est un **objet léger** du monde, distinct de la plante morte. Elle a une position (cm), l'espèce
d'origine, une hauteur, un **nombre de cavités** et un **couvain par guilde** (osmie, papillon). Elle a aussi les
**graines encore accrochées** et son âge.

- **Pourquoi pas `stade_mort == "seche"` ?** Cet état est déjà lu par `fields/light.py` (ombre
  `SILHOUETTE_SECHE` = 0,30 de la canopée) et `sim/caches.py` (repère de cache / perchoir). Une tige de carotte
  ombrerait comme un tronc mort. La hampe a donc ses **propres lecteurs, ajoutés explicitement et dosés**.
- **Naissance** :
  - à la **mort** d'une herbacée à tige creuse ou à moelle. Le point d'entrée unique de la mort est
    `sim/effects/perturbations.deposer_mort` ; la plante est retirée comme avant (`_tick_skeletons`), la hampe
    lui survit ;
  - au **repli d'hiver** d'une vivace herbacée dormante (armoise : ses tiges de l'année sèchent sur pied ; repère
    `retenir_hauteur(repli=…)` dans `sim/engine/croissance.py`), une fois par an ;
  - **framboisier** : cannes mortes ; **bambou** : chaume mort ou cassé.
- **Espèces porteuses (attribut d'espèce, aucun flag de comportement)** : carotte (hampe creuse d'Apiacée),
  molène (hampe à moelle, haute), armoise (tiges à moelle), chanvre (tige creuse), framboisier (cannes à moelle),
  bambou (chaumes creux). Valeurs = placeholders, calibrage au F5.
- **Vie** : debout jusqu'à la **fin du printemps suivant** (sortie des osmies, réglable par espèce), puis elle tombe
  en **litière** (tissu coriace, lent ; couvert pour les carabes via la litière existante).
- **Lecteurs dosés** : ombre **faible** (une hampe n'est pas une canopée) ; perchoir **seulement au-dessus de**
  `HAUTEUR_PERCHOIR_CM` (molène, armoise, bambou).
- **Graines gardées** : à la mort, une part des graines reste sur la hampe et se libère **semaine après semaine
  l'hiver** (vent, secousse), au lieu de tomber d'un coup. Même banque de graines, mêmes origines.

### 4.2 Le terme NID (Liebig)

Pour l'osmie et le bourdon seulement : **`capacité = min(capacité nourriture, nid)`**, où `capacité nourriture` est
l'expression actuelle inchangée et `nid` ∈ [0,1] une grille par tuile. Le terme est **optionnel** dans la spec de
guilde : sans lui, l'expression flottante des autres guildes reste **bit-identique**.

- **Nid de l'osmie** = somme bornée, diffusée sur ~3 m autour de chaque source :
  cavités **libres** des hampes, cannes de framboisier, chaumes morts de bambou ; **pile** de bois ;
  **bûches percées** de l'Atelier (`Tile.nichoirs`) ; **nichoir en cannes** ; **plancher de lisière** (bois mort de
  la ceinture, via `eco.lisiere`).
- **Nid du bourdon** = **anciens terriers** (lecture de la population `mulot`, `eco.populations.get("mulot")`)
  + **touffes** de graminées vivantes (dactyle, fétuque) + sol **non perturbé**.
- Les anciens termes additifs (nichoirs, pile) **migrent** dans le NID : un nichoir sert à nicher, pas à nourrir.
- **Perf** : la grille NID change lentement (naissance ou chute de hampes, poses) → **cache à la semaine**.

### 4.3 Le couvain d'hiver (option B)

- **Fin de la période de nidification** de l'osmie (photopériode de la guilde) : la population locale d'osmies
  **remplit** les cavités libres autour d'elle. Chaque hampe ou nichoir garde son **couvain**. Une cavité occupée
  n'est plus libre.
- **Printemps** : à l'ouverture de la fenêtre de l'osmie, le couvain **émerge** sur place. L'émergence locale
  (+ une petite immigration depuis la lisière) **borne** la capacité de l'osmie tant que la saison démarre. Les
  cavités se libèrent et peuvent être réoccupées.
- **Pertes** : hampe **coupée** ou **arrachée** l'hiver → son couvain est perdu. Hampe **tombée** avant
  l'émergence → perte partielle (tige au sol, humide).
- **Chrysalides du papillon** : même mécanique pour le pont chenille → papillon existant, sur les hampes
  d'**Apiacées** (carotte). Couper l'hiver tue aussi les chrysalides.
- Zéro RNG (philo #3) : tout est flux et quantités, comme les champs de population.

### 4.4 Les autres effets

- **Hivernage des auxiliaires** : coccinelle et chrysope ont un léger **bonus d'habitat** près des hampes **au
  sortir de l'hiver** (ils y ont passé la mauvaise saison). Plus d'auxiliaires au printemps près des planches,
  c'est moins de pucerons.
- **Contre-coûts** :
  - **inoculum** : une hampe issue d'une plante infectée garde ses spores et les rend au printemps pour la
    **même famille** autour d'elle (mémoire `eco.inoculum` existante, par famille) ;
  - **refuge à limaces** au pied des hampes (bonus d'habitat léger pour `limace`).
- **Couper une hampe** (geste `couper` existant, étendu à cette cible) : elle donne du **paillage / carbone** à son
  plot, et son **couvain est perdu**. Coût de Vigueur FAIBLE.

### 4.5 Le bambou et le nichoir en cannes

- **Couper un chaume** de bambou vivant donne des **cannes** au stock de l'appentis (comme le bois et l'osier).
- **Atelier → recette `nichoir_cannes`** (à côté de `manche`, `panier`, `tuteurs`) : des cannes contre Vigueur, un
  nichoir à **poser** au jardin. C'est une structure qui porte des cavités et un couvain, comme une hampe, mais
  qui ne tombe pas.
- **Bouchons de terre** : une canne occupée est fermée de terre. C'est **l'indice visuel honnête** du couvain,
  jamais un chiffre (philo #5).

## 5. Les voix

- **Encyclopédie** : osmie et bourdon (niveau 3 : effets sur l'écosystème, les cavités, les terriers) ; hampe
  sèche nommée dans les fiches des espèces porteuses ; bambou (les cannes).
- **Carnet** : nouveau concept **`nidification`** (`CONCEPT_DE`). Descriptif d'abord (« moins d'osmies ce
  printemps du côté que j'ai nettoyé »), interprétatif au palier de maîtrise (« leurs larves dormaient dans les
  tiges que j'ai coupées »).
- **Page secrète** : un savoir paysan sur les tiges qu'on laisse l'hiver.
- **Événements (ledger)** : naissance et chute d'une hampe, couvain perdu à la coupe, première émergence
  d'osmies d'un nichoir, nichoir en cannes posé.
- **Magazine** : rien de neuf (le bambou y est déjà).

## 6. Coût perf

Quelques dizaines de hampes par tuile au plus. Grille NID : boucle hampes × plots dans le rayon (~3 m), recalculée
**une fois par semaine** (cache). Couvain : deux événements par an. Visé **≤ +3 % de tick**, mesuré au ① et au ②
(`data/code/tools/profile_tick.py`, `[VM, n=…]`).

## 7. Découpage

| # | Kickoff | Golden |
|---|---|---|
| ① | Hampe sèche : entité, naissance, durée, chute, graines gardées, ombre et perchoir dosés | **re-figé** (annoncé) |
| ② | Terme NID (osmie, bourdon), couvain d'osmie, migration des nichoirs/pile | **re-figé** (annoncé) |
| ③ | Chrysalides, hivernage coccinelle/chrysope, contre-coûts, `couper` une hampe | re-figé si dérive |
| ④ | Bambou → cannes → nichoir en cannes (Atelier, pose, pont) | intact |
| ⑤ | Voix (encyclopédie, carnet `nidification`, page secrète, ledger) | intact |
| ⑥ | Vue Godot : hampes, bouchons de terre, nichoir, overlay F6 NID, banc F5 | intact |

## 8. Dettes ouvertes par cette conception

Toute espèce ajoutée plus tard vient avec **toutes ses voix** (règle du 2026-06-29).

- **Faune absente** qui profiterait des cavités et des hampes : cératine, hylée, mégachile (feuilles découpées),
  anthidie (bourre de molène), guêpes solitaires chasseuses de pucerons (Pemphredon, Passaloecus), forficule,
  araignées, punaise Anthocoris, machaon nommé ; **parasites des nids** (Cacoxenus, Monodontomerus,
  acarien Chaetodactylus ; bombyle pour les terricoles) — le nichoir jamais renouvelé qui décline.
- **Flore absente** à tiges creuses ou à moelle : sureau noir, ronce, roseau commun (berges), cardère,
  berce / angélique / fenouil, tournesol ou topinambour, tanaisie, vipérine.
- **Champignons absents** : décomposeurs pionniers des tiges mortes, pathogènes sur débris nommés (*Alternaria
  dauci*, *Botrytis*, *Sclerotinia*), *Beauveria* (insectes hivernants), *Ascosphaera* (couvain des osmies).
- **Neige retenue par les tiges** : la neige existe au moteur (`sim/weather.py`, manteau « igloo ») mais uniforme ;
  aucun piégeage local par hampes ou haies, pas d'abri des rosettes au gel.
- **Reliquats** : oiseaux granivores d'hiver (chardonneret, mésange — qui pique aussi les tiges pour les larves) ;
  tuteur naturel des grimpantes sur les tiges de l'an passé.
