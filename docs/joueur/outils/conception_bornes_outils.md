# Conception — Bornes d'usage des outils et gestes de main (D165)

> Figée le 2026-12-18 en conversation avec Nico (`/conception D165`).
> Deux sprints : **A `sprint_lames_bornees`** (`sprints/joueur/outils/`) puis
> **B `sprint_gestes_de_main`** (`sprints/joueur/gestes/`). Golden intact partout
> (le golden tourne sans joueur).

## 1. Le principe

Avant : un outil ouvrait une **liste de verbes** (`secateur → couper, tailler,
bouturer`) et le joueur choisissait le verbe. Résultat F5 (2026-12-17) : on coupe
un tronc au sécateur.

Désormais :

1. **Le joueur utilise l'outil comme il veut, dans les limites de son usage.** Il
   arme un outil (ou la main) et agit sur une cible ; il ne choisit plus entre
   « couper » et « tailler ».
2. **Chaque objet et chaque geste a ses bornes d'usage**, data-driven dans le
   registre (`sim/outils.py`). Ce sprint ne remplit que la famille COUPE (main,
   sécateur, coupe-branches, scie) ; les bornes des autres outils (bêche, grelinette,
   serpe, hache…) sont une dette séparée.
3. **Hors bornes** → refus sans dépense de Vigueur ; le geste et la cible
   **clignotent une fois en rouge** (vue).
4. **Le moteur juge et NOMME** ce qui a été fait (taillé, coupé, pincé, arraché,
   déraciné…) d'après l'action réelle. Ce nom alimente message, carnet, maîtrise.
5. **Coût ∝ travail** : plus le travail est gros, plus il coûte ; travailler à la
   limite d'un outil coûte cher, le bon outil est économe. Le joueur découvre seul
   qu'il faut le bon outil (philo #6), aucune règle affichée.

Philo #2 respectée : la borne est une limite PHYSIQUE de l'outil, pas un malus sur la
plante ; la réponse de la plante (rejets, débourrement, bois au sol) reste émergente.

## 2. Sprint A — les lames

| Outil | Borne (diamètre du segment) | Acquisition |
|---|---|---|
| sécateur | ≤ 2 cm | au départ, rangé à l'abri (D149, 2026-12-31) |
| coupe-branches (neuf) | ≤ 4,5 cm | catalogue (colis) |
| scie (neuve) | sans plafond (le tronc entier reste `abattre`, hache) | catalogue (colis) |

Valeurs = placeholders de calibrage F5. Diamètre = `segment.thickness_cm`.

- **Un seul geste de lame : `couper`**, au segment près, servi par la lame tenue.
  `tailler` n'est plus un choix du joueur : c'est un NOM de résultat.
- **Nommage** : segment ≤ `DIAM_TAILLE_CM` (2 cm, = borne du sécateur) → « taillé » ;
  au-delà → « coupé ». La maîtrise « taille » est créditée dans les deux cas ; le
  marqueur d'action consigné est le nom (`tailler`/`couper`), pour que carnet et
  chaînes existantes restent lisibles.
- **Coût** = coût de base de la coupe × facteur de travail `diam / capacité_outil`,
  borné entre FAIBLE et TRÈS ÉLEVÉ (`capacité` = borne de l'outil ; scie : diamètre
  de référence d'effort, placeholder 15 cm). Puis allègements existants (maîtrise via
  `cout_action`, usure de l'outil via `outils_usure.facteur_vigueur`).
- **Déblocage** : `couper` est su dès qu'une lame est possédée (« l'outil fait le
  geste », comme le broyeur). Le sécateur garde `bouturer`.
- **Bois** : inchangé (litière `bois` ou fagot `garder_bois`) ; une grosse coupe
  fait rejeter la souche (`sim/souche.py`) — déjà émergent.

## 3. Sprint B — la main

### 3.1 Deux mouvements, une seule main
- **Clic bref sans glisser sur une pointe → `pincé`.** Le bourgeon est invisible
  même à ×32 : la vue allume la **pointe** de la jeune pousse, le moteur s'aimante à
  l'apex TENDRE le plus proche. Pointe déjà ligneuse → hors borne (refus rouge).
- **Clic maintenu + glisser → `tirer`.** La durée du maintien charge la **force**
  F ∈ [0, 1] (plafond = borne de la main). La CIBLE décide de ce qu'on tire :
  une branche → arracher la branche ; le collet → arracher la plante (≡ ancien
  `deraciner`, qui était binaire et sans borne : un chêne s'arrachait).

### 3.2 Force contre résistance
- Branche : R ∝ `thickness_cm²` × lignification (âge du segment).
- Plante : R = ancrage (étendue racinaire `root_radius`, taille de la plante) ×
  cohésion du sol (sec/compacté/argileux tient ; humide/meuble lâche).
- Tige : résistance propre (diamètre du collet).

### 3.3 Issues (arbitrage Nico 2026-12-18)
| Force | Résultat |
|---|---|
| trop faible | la plante est **indemne** (Vigueur dépensée ∝ F) |
| faible | la plante **plie et se déforme sans casser** (régime DOUX du seam) |
| suffisante | la branche est **arrachée** / la plante est **déracinée** (couchée au sol) |
| tige plus faible que l'ancrage | la tige **casse au collet**, la racine reste et **rejette** |
| R hors portée même à F max | **refus rouge dès l'appui**, aucune dépense |

Coût ∝ F (travail fourni). Émergent : on désherbe après la pluie, on arrache jeune.
Déterminisme : F et la cible sont des ENTRÉES joueur ; même entrée → même résultat.

### 3.4 Lisibilité (philo #5 : pas de barre en HUD)
- **La main se crispe en 5 états**, cuits en splats (DA du projet).
- **La plante se tend et plie sous l'effort** pendant le maintien : un certain
  niveau de force la déforme, un certain niveau l'arrache — tout en splats.
  Piste vérifiée à confirmer au tronçon vue : réutiliser les poses de FLEXION au
  vent déjà cuites (`visuals/PlantRenderer.Wind.cs`) comme tension.
- **Arc de force autour du curseur = debug seulement.**

## 4. Dettes ouvertes par cette conception
- Bornes d'usage des AUTRES outils (bêche, grelinette, serpe, hache, pioche…).
- Barre de recherche au catalogue (Nico : catalogue et magazine « c'est pareil »).
