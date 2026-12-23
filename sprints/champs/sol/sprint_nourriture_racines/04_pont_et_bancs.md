# 04 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-8 et EX-19 à EX-22 existe dans le pont.
## À faire (version du pont incrémentée)
- `fields` : `n_milieu`, `n_fond`, et de même `p_` et `k_`. `plants[].racines_etages` : trois parts, somme 1. `profondeur_racines` arrive dans `plants[].genes` avec les autres gènes.
- Bancs (`data/code/bancs/`), chacun avec la graine de monde, sans herbes sauvages :
  **`lignees_racines`** : deux lignées de plantain, profondeur basse et haute, sur sable sec et en terre arrosée ; **`phosphore`** : plantains en terre riche et en terre pauvre en phosphore, ouvert semaine 1 ;
  **`arrosages`** : deux carrés de plantain en mai, sans pluie ; les deux arrosages se font par le geste du pont.
- `pied_arbre` (sprint 1) sert à EX-8 : vérifier qu'il tient 30 semaines.
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Jouer les cinq exigences par le pont, chiffres dans `00_etat.md`. Rejouer aussi EX-5, EX-7, EX-10 et EX-18 : la nourriture a pu les déplacer.
