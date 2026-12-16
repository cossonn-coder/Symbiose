# Étude — géologie et érosion : d'où viennent la vallée, la falaise et les vallons (D158)

> Étude préparatoire (2026-12-16) à lire avant d'arbitrer la conception D158.
> Rien n'est figé ici : c'est le socle de connaissance, avec une recommandation.

## 1. Le principe en une phrase : l'érosion différentielle

Une rivière creuse toujours vers le bas. Ce qui décide de la **forme** de la vallée,
ce n'est pas la rivière, c'est **la roche qu'elle traverse** :

- **roche dure** (calcaire massif, grès) : elle ne s'effrite pas, elle se casse en
  dalles. La rivière l'entaille comme une scie → **paroi verticale**, parfois en
  **surplomb** (la base, plus humide, recule plus vite que le haut) ;
- **roche tendre** (marne, argile, craie altérée) : elle s'effondre, glisse, s'étale
  → **versant doux** (20 à 30°), couvert de sol et de forêt ;
- **au fond** : la rivière dépose ce qu'elle a arraché → **alluvions** (limon,
  sable, galets), un fond plat et fertile, souvent en **terrasses** étagées
  (les anciens fonds, quand la rivière coulait plus haut).

Conséquence : **une même graine de roche donne une même forme de vallée**. On
n'a pas besoin de simuler dix mille ans de pluie pour obtenir la bonne forme : on
connaît la forme d'équilibre de chaque roche. C'est ce qu'on appelle un **profil
d'équilibre** — et c'est ce que je recommande de calculer (§5).

## 2. Buoux (vallon de l'Aiguebrun) : pourquoi ça ne ressemble pas à des briques

Buoux, c'est un plateau de **calcaire urgonien** (dur, massif, en bancs épais de 1 à
5 m) entaillé par une petite rivière. Ce qui fait son allure :

| Trait | Origine | Ce que la vue doit montrer |
|---|---|---|
| Bancs horizontaux épais, mal réguliers | sédimentation marine | des **strates** d'épaisseur VARIABLE, pas des rangs égaux |
| Fissures verticales espacées (diaclases) | refroidissement, tectonique | **colonnes** et **dalles**, pas une grille de joints |
| Surplombs, toits, « baumes » (abris) | le pied recule plus vite | la paroi **avance** vers le haut par endroits |
| Couleur crème-ocre, **coulées grises/noires** | ruissellement, lichens | taches verticales sous les fissures |
| Pied en **éboulis** (cône de dalles) | chutes de blocs | cône triangulaire, gros blocs en bas |
| Végétation rupicole : chêne vert, buis, lierre | fentes humides | touffes accrochées aux **vires** (replats) |

La falaise actuelle a l'air en briques parce qu'elle a des **joints réguliers en
grille** : de vraies roches ont des bancs **inégaux** et des fissures **rares**.

> ⚠️ **Le jeu est en Normandie** (maison normande, climat normand). Buoux est en
> Provence. La Normandie a ses propres falaises de vallée : **craie** de la vallée
> de la Seine (Les Andelys, Château-Gaillard), calcaire de la vallée de l'Orne,
> **grès et schiste** de la Suisse normande (Roche d'Oëtre). Le *modèle* de Buoux
> (banc dur sur roche tendre) vaut pour toutes ; seule la **teinte** change
> (craie blanche à silex noirs, calcaire crème, grès roux). Ça prépare aussi
> « Climats et lieux » (BACKLOG : choisir son lieu à l'écran de sélection).

## 3. Les vallons : les petites sœurs de la vallée

Un **vallon** (ou une **combe**) est une petite vallée latérale qui descend du
plateau vers la rivière. Deux cas fréquents :

- **vallon humide** : un ruisseau y coule toute l'année ;
- **vallée sèche** : creusée autrefois (fonte des glaces), sans eau aujourd'hui —
  **très fréquent en pays de craie normand**. Fond plat herbeux, versants doux.

C'est ce qui fait un « côté vallonné » : le plateau est entaillé de combes qui
rejoignent la vallée principale. Même règle de roche : une combe qui traverse le
banc dur fait un **petit défilé rocheux**, sinon un creux doux.

## 4. Ce que le relief changerait dans le jeu (couplages)

| Acteur | Effet du relief | Existant à réutiliser |
|---|---|---|
| **Lumière** | le fond de vallée voit le soleil **plus tard et moins longtemps**, surtout l'hiver (soleil bas) ; un versant sud chauffe | `occulteurs` de la ceinture (masque d'horizon au lieu d'un mur par côté) |
| **Eau** | la pente du jardin envoie l'eau vers la rivière ; la nappe de berge existe déjà | `altitude` + ruissellement, `ligne_eau` |
| **Sol** | le **type de sol découle de la place** : alluvions limoneuses fertiles au fond, colluvions au pied des versants, sol mince caillouteux et calcaire en haut (pH > 7,5) | `soil_type` / `PH_PAR_SOL` (héritage roche-mère) |
| **Vent** | la vallée canalise le vent dans son axe, la falaise abrite | `obstacles_abri` |
| **Végétation de ceinture** | forêt sur les versants, ripisylve au fond, pelouse sèche sur le plateau, rupicoles sur la paroi | types et essences de secteur |
| **Froid** (plus tard) | l'air froid coule et stagne au fond : **gelées plus fréquentes en bas** | météo (hors périmètre, à noter) |

Le jardin, lui, est **sur une terrasse alluviale** : c'est là que l'humain a
toujours cultivé dans ces vallées (sol profond, eau proche, plat). Ce n'est pas un
compromis de jeu, c'est la géographie réelle.

## 5. Comment le calculer : deux familles de méthodes

| | **A. Simulation d'érosion** (gouttes qui ruissellent, des milliers d'itérations) | **B. Profil d'équilibre construit** (recommandé) |
|---|---|---|
| Principe | on part d'un bloc et on laisse l'eau creuser | on trace la rivière, puis on calcule la coupe de la vallée selon les strates traversées |
| Réalisme de forme | réseaux de ravines « naturels » | formes de manuel de géologie, lisibles |
| Contrôle | faible : la rivière peut finir dans le jardin | total : la rivière reste HORS du jardin par construction |
| Coût | secondes à minutes en Python pur | ~0,3 s sur 120×120 m [estimation, non mesuré] |
| Falaise | mal rendue (l'érosion par gouttes arrondit tout) | exacte : la strate dure donne la paroi |
| Déterminisme | oui, mais très sensible (un bit change tout) | oui, et stable |

Recommandation **B**, avec une petite passe de **talus** (relâchement des pentes
trop raides en roche tendre, qui fabrique au passage les cônes d'éboulis).

Recette B, en 6 étapes, une seule fois à la génération :

1. **Pile de strates** tirée de la graine : ex. calcaire dur 6-15 m sur marne 5-20 m,
   alluvions au fond.
2. **Plateau** : altitude haute, ondulée par un bruit très lent.
3. **Tracé de la rivière** : une courbe qui méandre, contrainte à passer **hors du
   jardin** (bordure ou ceinture).
4. **Incision** : chaque point du terrain prend la profondeur donnée par sa
   distance à la rivière et par la strate qu'il traverse (raide dans le dur,
   doux dans le tendre, plat au fond) → falaise + versant + fond.
5. **Vallons** : 1 à 3 combes latérales, même règle, plus petites.
6. **Talus et éboulis** : on adoucit ce qui est trop raide en roche tendre, on
   empile des blocs au pied de la paroi.

## 6. Ma recommandation

- Méthode **B** (profil d'équilibre), calculée en Python (vérité), à l'init des
  mondes de jeu seulement → **zéro coût au tick**, golden **intact** (le golden
  ne construit pas de monde de jeu).
- Jardin sur une **terrasse en pente douce** (dénivelé ~0,5 à 1,5 m sur 20 m, plus le
  micro-relief actuel), relief fort dans la ceinture.
- La **graine tire la géologie** : falaise quand la pile a un banc dur, versants
  doux sinon ; vallée sèche possible → deux terrains ne se ressemblent jamais (#7).
- La ceinture des 4 secteurs **devient une lecture du relief** (on garde ses
  scalaires pour ne rien casser : ombre, abri, graines, nappe, gestes).
