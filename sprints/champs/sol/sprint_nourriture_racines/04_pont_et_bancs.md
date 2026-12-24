# 04 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-8 et EX-19 à EX-22 existe dans le pont.
## À faire (version du pont incrémentée)
- `fields` : `n_milieu`, `n_fond`, et de même `p_` et `k_`. `plants[].racines_etages` : trois parts, somme 1. `profondeur_racines` arrive dans `plants[].genes` avec les autres gènes.
- Bancs (`data/code/bancs/`), chacun avec la graine de monde, sans herbes sauvages :
  **`lignees_racines`** : deux lignées de plantain, profondeur basse et haute, sur sable sec et en terre arrosée ; **`phosphore`** : plantains en terre riche et en terre pauvre en phosphore, ouvert semaine 1 ;
  **`arrosages`** : deux carrés de plantain en mai, sans pluie ; les deux arrosages se font par le geste du pont.
- `pied_arbre` (sprint 1) sert à EX-8 : il tient 30 semaines, le vérifier de nouveau.
  **EX-8 va dans le bon sens depuis `sprint_trois_profondeurs` 03** (tri du sprint 2) : 66, 58 et 80 % de survie sous l'arbre contre 98, 100 et 100 % en terre libre [30 semaines, graines 42, 7, 2026, 1 partie chacune, relevé du codeur].
  Au ras d'un pommier de 12 ans, le haut tombe à zéro en deux semaines de printemps [banc de test, une tuile]. La nourriture peut encore déplacer ces chiffres ; plancher d'EX-8 : 25 %.
  **Avant l'eau neuve elle partait à l'envers** (tri du sprint 1, 2026-12-24) : 100 % de survie sous l'arbre contre 63, 34 et 67 % en terre libre [graines 42, 7, 2026, 1 partie chacune].
  - Ce n'est PAS la grêle, comme le dit le carnet du sprint 1 : sans elle, encore 100 % contre 65, 42 et 67 % [mêmes graines]. La couronne n'en protège pas ; `sim/weather.patch_local` frappe un coin de la tuile, tombé côté terre libre.
  - Cause probable, l'eau d'abord : en semaine 25, humidité 0,21, 0,18 et 0,32 en terre libre contre 0,56, 0,43 et 0,77 sous l'arbre [mêmes parties]. Le phosphore reçu y est aussi plus bas, 0,17, 0,17 et 0,14 contre 0,64, 0,28 et 0,55 :
    l'arbre en prend peu (`BESOIN`, stade 0 : N 0,01, P 0,02, K 0,01).
  - L'essai à trois profondeurs allait dans le bon sens : 79, 43 et 58 % sous l'arbre contre 100 % [mêmes graines, une saison, copie du moteur, autre banc].
  - À relever ici : survie, eau et nourriture reçues, de chaque côté. Encore à l'envers : le dire dans `00_etat.md` et s'arrêter, la question va à Nico. Ne déplacer ni le banc ni le seuil.
- **Trois graines, ou une seule mesure ?** (tri du sprint 2) Au banc `deux_terres`, les trois graines donnent la même courbe d'eau (EX-14) : cela vaut une mesure. Dire pour chaque banc neuf ce que la graine y change (EX-19, EX-20, EX-22) ;
  si c'est rien, écrire `[une seule mesure]` à côté du chiffre.
- `bancs/base.sans_herbivorie` ne coupe plus les morsures (D199) : ne pas compter dessus pour isoler un banc.
- `serialize.py` est à 383 lignes de code sur 400 : le neuf va dans un fichier à part (patron `eau_pont.py`).
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Jouer les cinq exigences par le pont, chiffres dans `00_etat.md`. Rejouer aussi EX-5, EX-7, EX-10 et EX-18 : la nourriture a pu les déplacer.
- **EX-18** tient parce que l'azote du banc part au plafond (3,0). À 1,1 le sable perd au printemps, 0,82, 0,82 et 0,81 fois l'argile [graines 42, 7, 2026] : la pluie emporte son azote. Le lessivage le garde maintenant au milieu :
  relever les deux départs, sans changer le banc.
- **EX-10**, graine 5, hors exigence : la consoude flétrit en semaine 16, les arbres en 19 [1 partie]. Cause probable, non mesurée : sa tuile N y est en terre sur roche dès 20 cm (`tirer_profil`), donc toutes ses racines restent en haut.
  C'est ce que veut DEC-5 : rien à régler, et rien à conclure si une autre graine fait pareil sur la roche.
