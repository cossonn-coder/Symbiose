# ① Moteur — la main pince et tire, la force contre la résistance

Conception : `docs/joueur/outils/conception_bornes_outils.md` §3. Python seul (`data/code/`).
Golden **intact** (`python3 -m tests.test_golden`, hash consigné dans le `00_etat.md` du
sprint A à sa clôture). Pas de DeepSeek. Ne JAMAIS lancer `test_epaisseur_500ans`. Ne rien
supprimer : les anciennes façades restent (automate, bancs), on ajoute et on redirige.

## Contexte vérifié au code (2026-12-18)
- Façades actuelles (`sim/actions/gestes.py`) : `deraciner` l.283 (BINAIRE, sans borne, coût
  ÉLEVÉ, tue + couche la plante via `deposer_mort`), `pincer` l.~413 (`atteindre_segment` DOUX
  `PINCER_INTENSITE 0.5`), `arracher` l.445 (NET + `erode`). `ecraser_plante` montre le patron
  DOUX/NET modulé (`intensite` vs `COUPE_NETTE = 0.8`, `sim/growth/constantes.py:96`).
- Seam : `atteindre_segment(plant, seg, intensite)` (`sim/growth/seam.py:26`) ; souche :
  `noter_perte_couronne` (`sim/souche.py:114`) → rejet émergent.
- Sol : `eco.humidite` (échelle [0,3]) et `eco.structure_sol` (GridField, `at_plot(r,c)`).
  Racines : `root_radius` (classe d'espèce). Diamètre : `segment.thickness_cm`, âge
  `segment.age_weeks` (lignification : voir `f_lignification` utilisé par `ecraser_plante`).
- Le refus de borne (code + raison, sans dépense) existe depuis le sprint A : RÉUTILISER.

## À faire (intention)
1. **Bornes de la main** dans le registre générique du sprint A (une entrée « main » ou
   équivalent) : force max, pointe « tendre » (critère d'âge/lignification) pour pincer.
2. **`pincer` aimanté** : cible = position (x, y) ou segment ; le moteur choisit l'apex TENDRE
   le plus proche dans un petit rayon (déterministe, départage stable). Pointe ligneuse ou
   aucune pointe tendre → refus `borne`.
3. **`tirer(gs, player, plant, eco, *, segment_id, force)`** : `force` ∈ [0,1] (entrée joueur).
   Collet (segment 0 / pas de segment) → tirer la PLANTE ; sinon la BRANCHE.
   - Résistances (constantes placeholders F5, commentées) : branche ∝ thickness² ×
     lignification ; ancrage ∝ étendue racinaire et taille × cohésion du sol au plot-foyer
     (sec et structure compacte tiennent ; humide et meuble lâchent) ; tige ∝ diamètre du collet.
   - Issues : F < seuil d'effet → **indemne** ; zone faible → **plie et se déforme** (seam DOUX,
     comme `ecraser_plante`) ; F ≥ R branche → **arrachée** (effet d'`arracher` : NET + érosion
     + bois au sol) ; F ≥ ancrage → **déracinée** (effet de `deraciner`) ; tige < ancrage et
     F ≥ tige → **casse au collet** (tout retirer au-dessus du collet, `noter_perte_couronne`,
     la racine vit et rejette si l'espèce le peut — émergent, rien de codé « rejette ») ;
     R hors portée même à F max → refus `borne` AVANT dépense.
   - Coût ∝ F (de FAIBLE à ÉLEVÉ), allégé par la maîtrise comme les autres gestes.
   - Nom du résultat renvoyé (indemne / plié / arraché / déraciné / cassé au collet) ;
     consigner l'action sous le verbe existant correspondant (`arracher`, `deraciner`, `pincer`)
     pour garder carnet, maîtrise et déblocages.
4. **Tests** `tests/test_gestes_de_main.py` : pissenlit sol humide vs sol sec (même F → issues
   différentes) ; chêne mûr → refus sans dépense ; F faible → indemne puis déformé ; casse au
   collet sur une espèce à racine forte et tige fine ; pincer aimanté sur l'apex tendre ;
   déterminisme (deux appels identiques → même état).

## Ne PAS faire
Toucher au pont (②) ou au C#. Changer les lames (sprint A). Introduire du hasard (philo #3).

## Fin de tronçon
Golden identique, suites vertes, `tools/compte_ldc.py` (scinder `gestes.py` si > 400),
`00_etat.md` (signatures exactes pour ②), commit.
