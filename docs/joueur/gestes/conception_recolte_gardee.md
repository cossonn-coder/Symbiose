# Conception — La récolte gardée, le troc du village, le coup de main (D137)

> Figée le 2026-12-22 avec Nico. Suppose D192 (`docs/joueur/vigueur/conception_economie_vigueur.md`) implémentée : fiches par
> fruit, faim, effort. Nombres du §3 réglés au banc le 2026-12-31 [2 seeds, 1 an, sans F5] ; les autres sont des placeholders. Carnet des décisions : `sprints/joueur/gestes/sprint_recolte_gardee/00_etat.md`.

## 1. L'idée
Aujourd'hui `recolter` rend de la Vigueur et ne prend rien : le fruit reste sur l'arbre. Demain, ce qu'on cueille quitte la plante, entre
dans une réserve, se garde un temps, se mange, se sèche, se sème, ou se troque avec un voisin contre un coup de main.

## 2. Trois sprints en série
1. **Récolte gardée** (`sprint_recolte_gardee`) : prendre, réserve, perte, séchage, graines, étagères. Détaillé au §3, kickoffs écrits.
2. **Troc du village** : panier à la boîte aux lettres, colis en retour, récoltes venues d'ailleurs. §4, kickoffs à écrire après le 1.
3. **Coup de main** : une tâche confiée, un budget de travail, l'automate l'exécute ; chantier de l'Atelier en travail. §5, idem.

## 3. Sprint 1 — récolte gardée

### 3.1 Ce qu'on prend, selon l'espèce
| Organe | Espèces | Un clic prend | La plante |
|---|---|---|---|
| fruit | les 11 espèces `fruitier` du catalogue | des fruits mûrs, celui cliqué d'abord | perd ces fruits, au moteur et au dessin |
| brin | feuilles, aromates, fleurs à cueillir ; et, faute de fruits comptés, poivron, haricot, myrtille | des brins, celui cliqué d'abord | garde les autres ; un brin repousse en 8 semaines ÷ gène `repousse` |
| pied entier | carotte, ail | la plante | disparaît |
| moisson | blé, seigle | la plante | disparaît ; les grains vont à la réserve, la paille au stock de paillis |
| rien | tout le reste | refus sans dépense, dit en mots | intacte |

- Poivron, haricot et myrtille n'ont pas de fruits comptés au moteur (le poivron n'a même pas de squelette pour les porter). On les cueille
  par « brins » nommés poivrons, gousses, baies : même geste, golden intact. Les vrais fruits comptés sont une dette séparée.
- Le trèfle à quatre feuilles garde son bonus.

### 3.2 Combien, et à quel prix
- **Nombre par clic** selon le palier de la technique `récolte` (0-1 → 1, 2 → 3, 3 → 10, 4 → 30, 5 → toute la plante).
- **Efforts** : fruits, fiches de D192 · brin 0,05 · poivron 0,15 · haricot, myrtille 0,02 · carotte, ail 0,15 · blé, seigle 0,3.
- **Ce que nourrit une pièce**, belle plante et bonne terre, ventre vide : fruits, D192 · brin 1,5 · poivron 1,2 · haricot 0,3 · myrtille 0,15 · carotte 2 ·
  ail 1 · grains 3. Dans la terre du jardin, compter le quart.
- **Prix** : effort de la fiche × nombre pris. La maîtrise fait gagner des clics, pas de la Vigueur : aucune réduction de maîtrise ici.
- Pas assez de Vigueur → on prend ce qu'on peut payer ; même pas un → refus sans dépense.
- **Cueillir ne rend plus de Vigueur.** Elle revient en mangeant ou, au sprint 3, par le troc.
- **Sol** : un fruit pris n'est plus là pour tomber, donc rien à déposer. Pour les autres organes, le résidu est proportionnel à ce qui est pris.
- Fruits laissés : merle, geai, écureuil et litière continuent comme avant. Cueillir ou laisser est un vrai choix.

### 3.3 La réserve
Un **lot** = même espèce, même organe, même pied d'origine, même semaine, même état. Il garde le nombre, l'âge, ce que nourrit une pièce
au moment de la cueillette, le goût, la masse de matière et, pour un fruit, ses graines.
- **Garde** en semaines : fraise, framboise 1 · brins 1 · cerise, figue 2 · tomate, poivron, haricot, myrtille 3 · courgette 4 · carotte 12 ·
  pomme 20 · ail 26 · noix, noisette, gland, faîne 40 · grains 52.
- **Fraîcheur** = 1 pendant la première moitié de la garde, puis baisse jusqu'à 0,5 ; elle multiplie ce que la pièce nourrit.
- **Gâté** au bout de la garde : le lot reste sur l'étagère, ne se mange plus ; un clic le porte dans un bac à compost. Sans bac, on le dit. Un an plus tard, il a pourri sur place et disparaît, sans rien rendre au sol (DEC-33, 2027-01-02).
- **Sécher** (à l'appentis) : fruits charnus, brins. 3 semaines, puis garde 40 et nourrit × 0,8. Un lot gâté ne sèche pas.
- **Manger** depuis la réserve : même faim, mêmes fiches, même goût que sur la plante, × fraîcheur.
- **Extraire les graines** d'un fruit choisi : une pièce donne 2 graines à la banque, puis sa chair part au compost comme un gâté. Les graines
  sont tirées **à la cueillette**, tant que la mère est là. Fruit stérile : pas de graine, on le dit.

- **Prix** : sécher, prendre les graines, porter au compost : 0,2 par lot, quel que soit le nombre de pièces. Manger : gratuit.
- **À l'écran**, les lots de même espèce et de même état sont réunis en un seul contenant ; sécher et porter au compost agissent sur tout le contenant.

**Le don automatique de graines à l'automne reste** (Nico). Extraire est un plus : choisir sa lignée, et au sprint 2 semer ce qui vient d'ailleurs.

### 3.4 À l'écran
- Le fruit ou le brin cliqué disparaît. Le retour du geste dit ce qui est pris et où cela va.
- **Étagères sur le mur nu de l'appentis** : un contenant par sorte de récolte, niveau de remplissage lisible, gâté reconnaissable. Bulle en mots
  (« des pommes, une bonne dizaine, encore fermes »), menu : manger, faire sécher, prendre les graines, porter au compost.

### 3.5 L'automate
Il connaît tout le circuit, avec les mêmes règles et les mêmes prix que le joueur : il cueille ce qui est mûr dans les zones cultivées, porte le gâté au
compost, fait sécher ce qui va se perdre, garde une graine quand la banque n'en a plus. Quand il dépense la Vigueur du joueur, il mange aussi
dans la réserve, en commençant par ce qui va se gâter. Il laisse au joueur le trèfle à quatre feuilles.

## 4. Sprint 2 — troc du village (direction)
- Panier déposé à la boîte aux lettres pour UN voisin ; réponse par colis la semaine suivante. Pas d'argent, pas d'étal, personne à l'écran.
- Valeur = somme de ce que nourrissent les pièces, sans rassasiement, jusqu'à 60 par panier. Ce voisin est ensuite servi 4 semaines.
  Accord « pour l'instant » de Nico : à revoir au F5.
- Contre : du travail (sprint 3), des outils, ou des récoltes qui ne poussent pas au jardin. Leurs graines se sèment si elles peuvent germer.
- Les lettres existantes qui parlent d'échange (cageot de tomates, basilic) deviennent de vrais dons de la réserve.

## 5. Sprint 3 — coup de main (direction)
- Budget de travail = valeur du panier, dépensé aux mêmes coûts de gestes que le joueur, sur UNE tâche. Un seul coup de main à la fois.
- On voit l'automate et ses icônes, jamais le voisin.
- Métiers : Gaston construire, outils, osier · Augustin tailler, greffer · Bertrand ruches · Amélie aromates, pots · Odette compost, paillage ·
  Marcel potager, arrosage · Léa petits travaux.
- Le chantier de l'Atelier demande du travail au lieu de 3 semaines fixes ; on peut le finir seul, en plusieurs fois.
- À concevoir là-bas : filtre de tâche et budget propre pour l'automate, qui dépense aujourd'hui la Vigueur du joueur.

## 6. Philosophie et coût
Aucun bonus ni malus sur une plante. Zéro hasard : les graines passent par l'hérédité existante. Couche joueur seulement, hors boucle des plantes :
golden `bce813af…` intact, coût en calcul ~0. Rien n'est perdu pour le cycle : le gâté devient compost.
