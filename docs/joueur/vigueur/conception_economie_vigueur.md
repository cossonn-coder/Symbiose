# Conception — Économie de la Vigueur : le corps du jardinier (D192)

> Figée le 2026-12-22 avec Nico. Complète `conception_vigueur.md` (§2 : cycle et sources du joueur), qu'elle remplace pour la
> recharge hebdomadaire et pour ce que rend la nourriture. Absorbe D85. Sprint : `sprints/joueur/vigueur/sprint_economie_vigueur/`.

## 1. L'idée
La Vigueur est du travail × du temps × de l'énergie (Nico). Le jardinier a un **corps** : il s'entraîne en travaillant, récupère
en se reposant, et se nourrit de ce que le jardin donne. Un fruit est de la Vigueur mise de côté.

## 2. Décisions de Nico (2026-12-22)
1. Cueillir coûte et ne rend rien : la Vigueur revient en mangeant ou en troquant. *(bascule de `recolter` : faite par D137)*
2. Le plein gratuit au début de chaque saison reste.
3. Ce que manger rend dépend de la faim.
4. Le repos recharge aussi, automatiquement : une semaine calme rend plus, une semaine chargée garde la recharge normale.
5. À force de dépenser beaucoup, on s'habitue : la recharge augmente (endurance).
6. L'endurance se perd lentement à l'arrêt, jamais sous la base ; ce qui a été gagné se récupère plus vite que la première fois.
7. Un panier troqué vaut autant de travail que ce qu'il aurait rendu mangé avec faim. *(utilisé par D137)*
8. « Vigueur infinie » reste ON par défaut, réglable dans les Paramètres.

## 3. Modèle
> Nombres passés au banc le 2026-12-23 (`tools/banc_vigueur.py`, tronçon ③) : **aucun changé**, le corps et la faim tiennent leurs
> critères, gardés par `tests/test_corps.py`. La fiche des fruits reste un placeholder : elle tient sur le papier, pas toujours en jeu
> (mesures et cause : `00_etat.md` du sprint). Le ressenti reste à juger au F5.

État du joueur, à côté de `courante` et `max_base` : `corps = {effort, forme, forme_record, faim}`, valeurs de départ `0, 0, 0, 1`.

**Effort** : Vigueur réellement débitée par les GESTES du joueur depuis le dernier passage de semaine. Ne comptent pas : les
achats, un organe toxique ou un champignon vénéneux (c'est un malaise), les gestes de l'automate, tout ce qui se fait sous
« Vigueur infinie » (rien n'est débité).

**Au passage de semaine**, dans cet ordre :
```
charge = min(1, effort / 30)
repos  = max(0, 1 − effort / 15)
pas    = 1/13 si charge < forme ; 1/8 si charge ≥ forme ; 1/4 si charge ≥ forme et forme < forme_record
forme += pas × (charge − forme)          # la montée rapide s'arrête à forme_record
forme_record = max(forme_record, forme)
recharge = (10 + 10 × forme + 10 × repos) × palier_bonus
faim   = min(1, faim + 0,6)
effort = 0
```
Au début d'une saison, le plein remplace la recharge, mais forme, faim et effort avancent comme les autres semaines.

*Pourquoi un filtre lent ?* Un gros effort isolé ne muscle pas, un effort régulier oui. *Pourquoi une addition ?* Chaque part est
bornée : la recharge ne peut pas dépasser 30 × maîtrise, donc pas d'emballement « plus je dépense, plus je peux dépenser ».

**La faim** : `v` = ce que nourrit l'aliment, `R = 20` = ce qu'un ventre vide peut rendre au plus.
```
faim' = faim × exp(−v / R)        rendu = R × (faim − faim')
```
Propriété voulue : manger dix cerises une par une ou d'un coup rend exactement la même chose. Avec faim, une petite bouchée
rend presque `v` ; rassasié, presque rien.

**Ce que nourrit un aliment**
- Fruit : `nourrit(espèce) × santé × maturité du fruit × Qi local × gène vigueur × taille_fruit`, puis le goût (`sim/gout.py`).
- Feuille : `1,5 × vigueur_plante`, puis le goût.
- Champignon comestible : `4 × densité` (bornée à 1). Miel : `6 × quantité`, inchangé.
- Les quatre passent par la même faim. Les poisons gardent leur perte d'avant, faim ou pas, et ne rassasient pas.

**Fiche par espèce fruitière** (« effort » servira à D137, pour le coût de cueillette de chaque fruit)

| Espèce | effort par fruit | nourrit |
|---|---|---|
| pomme | 0,20 | 2,0 |
| courgette | 0,20 | 1,2 |
| tomate | 0,15 | 1,2 |
| figue | 0,08 | 0,8 |
| noix | 0,05 | 0,6 |
| fraise | 0,05 | 0,4 |
| gland | 0,03 | 0,3 |
| framboise | 0,02 | 0,15 |
| noisette | 0,02 | 0,15 |
| cerise | 0,02 | 0,10 |
| faîne | 0,01 | 0,08 |

`Fruit.masse` ne peut pas servir : c'est une masse de litière, provisoire pour les herbacées (une fraise y pèse plus qu'une pomme).

## 4. À l'écran
En mots, sans nouveau chiffre ni barre (philo #5) : la faim, la forme, le repos, à la suite de la Vigueur. Le retour de « manger » dit
aussi quand le ventre est plein.

## 5. Philosophie et couplages
- Aucun effet sur une plante : tout est dans l'état du joueur (philo #2). Zéro hasard (#3). Pas de punition : la recharge ne passe
  jamais sous celle d'aujourd'hui.
- Le jardin nourrit le jardinier : la valeur d'un fruit dépend déjà de la santé de la plante et du sol.
- État créé par le serveur seulement → golden `bce813af…` et hash joueur `tests/vigueur_hash.txt` inchangés. Coût en calcul ~0.

## 6. Hors périmètre
Réserve, coût de cueillette, fruit et feuille retirés de la plante, troc → **D137**. D'ici là `recolter` garde son gain d'aujourd'hui
(le retirer avant la réserve ferait cueillir pour rien), et une feuille mangée ne disparaît pas (la faim borne l'abus).
Foyer → D54. Coût de `tailler` et force du bonus de maîtrise (D85 b) : mesurés au banc, non modifiés sans Nico.
