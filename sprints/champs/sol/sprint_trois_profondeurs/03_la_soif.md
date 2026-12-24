# 03 — Boire à trois étages, et avoir soif (golden re-figé, annoncé)
**But** : l'herbe a soif avant l'arbre, et se redresse à la pluie. EX-10, EX-11, EX-18.
- EX-10, sans pluie des semaines 12 à 24 : la moitié des racines courtes (achillée, fraisier, pissenlit, violette, menthe, thym) porte le signe `secheresse` au moins 2 semaines avant la moitié des arbres ; la consoude jamais avant les arbres.
- EX-11 : après ce sec, deux semaines de pluie : au moins 80 % des herbacées flétries et vivantes ne le sont plus.
- EX-18, banc du 05 : sucres gagnés par neuf plantains, sable ≥ 1,1 × argile au printemps très pluvieux, argile ≥ 1,1 × sable l'été sans pluie.

## D'abord : trois restes du 02
1. **Marais d'argile** : dans `fields/sous_sol/eau.py` (`semaine_tuile`), un marais ne compte dans la nappe que si la tuile a une source (`eco.sources`). Reprendre `test_eau_etages` (l. 170). Mesurer les parcelles en marais hors tuile de la mare, avant et après, trois graines, trois ans.
   Relever aussi, sans rien régler : une cuvette creusée par le joueur (`creuser`) dans l'argile, loin de la mare, garde-t-elle son eau l'été ?
2. **Scène `HYDRAULIQUE`** de `test_banc_stress_au_bilan`, rouge depuis le 02 : le chêne sensible doit mourir de dessèchement, or une pluie ordinaire remouille le sable. Changer la mise en scène (étages secs, temps sec), jamais l'attente.
3. **Argile pleine et « excès d'eau »** : sa réserve pleine vaut 2,2 à 2,5, `HUM_EXCES` 2,3. Regarder ce que faisait l'essai (`epic_sous_sol/mesures/proto_sol.py`, `essai_moteur.md`). Il gardait ce seuil : ne rien changer, le noter. Il le déplaçait : faire pareil.
   Ni l'un ni l'autre : mesurer si des plantes en souffrent vraiment sur l'argile, le noter, et ne pas régler.

## À faire
1. **Racines par étage** : attribut de classe `racines_etages` (trois parts, somme 1) dans `plants/`, avec sa source en commentaire (la recopier de `docs/champs/sol/etude_sous_sol_racines_mycelium.md` §6, seul endroit à ouvrir). En % :
   ```
   79 21 0 ail | 69 28 3 carotte poivron courgette | 68 29 3 tomate tournesol moutarde | 69 31 0 haricot | 83 17 0 fraisier | 69 30 1 menthe | 68 28 4 ble seigle plantain | 69 29 2 trefle minette
   96 4 0 achillee | 74 26 0 pissenlit myrtille | 76 24 0 bambou | 40 41 19 framboisier | 49 51 0 noisetier | 50 38 12 pommier cerisier chene hetre sapin | 54 42 4 charme | 52 41 7 bouleau | 40 35 25 consoude
   ```
   Les 24 autres espèces : arbres et lianes (`procedural_growth` : figuier, noyer, aulne, saule, frêne, lierre, jasmin) 50 38 12 ; petits ligneux (thym, lavande) 40 41 19 ; herbes 69 28 3. Le commentaire dit « estimé, d'après … ».
   Ce sont les valeurs de l'essai, qui a donné les semaines du carnet. Un test vérifie que chaque espèce du catalogue en a une.
2. **Demande** (`sim/engine/prelevement.py`, `Partage` et `_apply_uptake`), en mm :
   ```
   V = etp(semaine)·RYTHME·0,85 · feuillage_present·COEF_FEUILLAGE·plant.feuillage·lumière_reçue · aire · part
   aire = min(max(1, nombre de foliar_plots), π·canopy_radius_at²/2500)       # surface de la couronne, en parcelles : à ne PAS oublier
   part = moyenne, sur ses foliar_plots, de 1/max(1, densité)                 # densité d'une cellule du monde = Σ, sur tout le jardin, de (feuillage·lumière·aire de la plante / nombre de ses foliar_plots)
   ```
   `feuillage_present` et `COEF_FEUILLAGE` : `sim/engine/transpiration.py` ; lumière : `eco.lumiere.light_received(plante)` (déjà calculée à l'étape 2) ; `etp` et `RYTHME` : `fields/sous_sol/eau.py`.
3. **Offre et eau reçue** :
   ```
   offre d'un étage dans une cellule = min(1, 2·eau/réserve)
   g = parts de racines ; ni la roche ni ce qui est dessous n'en porte ; ramener la somme à 1
   étage milieu ou fond gorgé (au-dessus de (réserve + plafond)/2) : n'offre rien si asphyxie_tolerance_base × gène tolerance_asphyxie < 2
   so = Σ étages g · Σ cellules poids·offre
   reste = facteur_racinaire(racines rongées) · (1 - pourriture_memory)
   satis = min(1, so·reste/0,5) ; elle prend V·satis, réparti au prorata de g·poids·offre
   ```
   Service (`fields/sous_sol/service.py`) : toutes les demandes sur un sol figé, puis au prorata, par étage, une écriture par cellule ; s'il en manque, `satis` baisse d'autant. **`eau_recue` = `satis`**, gardée sur la plante (`plants/base/instance.py`), `None` au départ.
   L'eau sort de `RESSOURCES` (échelle 0-3) et passe en mm ; vie du sol, N, P et K restent puisés en haut seulement, calcul du sprint 1 inchangé. Terre hors tuile : mêmes trois étages (tronçon 02).
4. **`eau_percue`** (`sim/engine/racines.py`) rend `0,5 × eau_recue`. Les racines perdues sont DÉJÀ dans `reste` : ne pas les compter une seconde fois. `eau_recue` à `None` (avant le premier service, pots, tests) : ancien calcul, au pied.
   Ses lecteurs ne changent pas : `croissance.py` (l. 172, étape 6, avant le service : il lit la semaine d'avant ; l. 258, après), `feuille.py`. L'excès d'eau continue de lire l'humidité du haut.
5. **Flétrissement** : dans `sim/semiologie.secheresse`, `_ramp(drought_memory, …)` devient `_ramp(1 - eau_recue, 0,4, 0,7)` : le signe naît sous 0,6 et il est plein à 0,3, les seuils de « en soif » de l'essai. L'embolie reste dans le maximum.
   `eau_recue` à `None` : ancienne lecture. `drought_memory` continue de vivre, pour l'adaptation.
6. **Les pots** gardent `plant_uptake` et l'ancienne lecture au pied : `eau_recue` y reste à `None`, et une plante repiquée du pot vers la terre la reçoit à son premier service.
7. **Banc `secheresse_sable`** (`bancs/climatique.py`) : il montrait le signe en pré-chargeant `drought_memory`, ce qui ne montre plus rien, et son milieu s'ouvre plein. L'ouvrir sec aux trois étages, puis choisir la semaine de départ en balayant les 52.
   L'attente du test (`plante vivante`, signe `secheresse` après 6 semaines) ne change pas. Même vérification pour `acclimatation`, qui ne doit montrer aucun dégât.

## Golden
Il BOUGE. Re-figeage annoncé. Population et vigueur aussi si elles bougent.

## Preuve
- Été imposé sans pluie (remplacer `weather_state` dans `sim.engine.boucle`, patron `_meteo_labo` de `tests/test_stress_chronique.py`), `full`, graines 42, 7, 2026 : l'ordre et les semaines du carnet (« Ce que l'essai a donné »), plus EX-9, EX-10, EX-11.
- `test_sous_sol`, `test_racines_donnent` (tuiles à l'envers, même jardin), `test_embolie`, `test_bilan`, `test_couplage`, `test_campagnol_uptake`, `test_signes`, `test_plasticite`, `test_parasite` et `test_maladies_racines` (appellent `eau_percue` en direct),
  `bancs.test_climatique` verts, ou écart expliqué. Rejouer EX-5 (banc `allee`) et EX-7 (`pied_arbre`).
- Relever, sans juger, la survie au banc `pied_arbre` (EX-8, jugée au sprint 3) : aujourd'hui à l'envers, sans doute parce que la terre libre sèche plus que l'ombre de l'arbre.
- Cinq ans, trois graines : arbres tous vivants, tick au plus +8 % contre le début du sprint (mesure : `00_etat.md`).
