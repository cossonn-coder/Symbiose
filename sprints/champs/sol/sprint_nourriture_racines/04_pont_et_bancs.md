# 04 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-8 et EX-19 à EX-22 existe dans le pont.
## À faire (version du pont incrémentée)
- `fields` : `n_milieu`, `n_fond`, et de même `p_` et `k_`. `plants[].racines_etages` : trois parts, somme 1. `profondeur_racines` arrive dans `plants[].genes` avec les autres gènes.
- Bancs (`data/code/bancs/`), chacun avec la graine de monde, sans herbes sauvages :
  **`lignees_racines`** : deux lignées de plantain, profondeur basse et haute, sur sable sec et en terre arrosée ; **`phosphore`** : plantains en terre riche et en terre pauvre en phosphore, ouvert semaine 1 ;
  **`arrosages`** : deux carrés de plantain en mai, sans pluie ; les deux arrosages se font par le geste du pont.
- `pied_arbre` (sprint 1) sert à EX-8 : il tient 30 semaines, le vérifier de nouveau.
  **EX-8 part à l'envers** (tri du sprint 1, 2026-12-24) : 100 % de survie sous l'arbre contre 63, 34 et 67 % en terre libre [graines 42, 7, 2026, 1 partie chacune].
  - Ce n'est PAS la grêle, comme le dit le carnet du sprint 1 : sans elle, encore 100 % contre 65, 42 et 67 % [mêmes graines]. La couronne n'en protège pas ; `sim/weather.patch_local` frappe un coin de la tuile, tombé côté terre libre.
  - Cause probable, l'eau d'abord : en semaine 25, humidité 0,21, 0,18 et 0,32 en terre libre contre 0,56, 0,43 et 0,77 sous l'arbre [mêmes parties]. Le phosphore reçu y est aussi plus bas, 0,17, 0,17 et 0,14 contre 0,64, 0,28 et 0,55 :
    l'arbre en prend peu (`BESOIN`, stade 0 : N 0,01, P 0,02, K 0,01).
  - L'essai à trois profondeurs allait dans le bon sens : 79, 43 et 58 % sous l'arbre contre 100 % [mêmes graines, une saison, copie du moteur, autre banc].
  - À relever ici : survie, eau et nourriture reçues, de chaque côté. Encore à l'envers : le dire dans `00_etat.md` et s'arrêter, la question va à Nico. Ne déplacer ni le banc ni le seuil.
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Jouer les cinq exigences par le pont, chiffres dans `00_etat.md`. Rejouer aussi EX-5, EX-7, EX-10 et EX-18 : la nourriture a pu les déplacer.
