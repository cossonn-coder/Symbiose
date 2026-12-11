# Conception — l'encart météo muet (D151)

> Figée le 2026-12-11 avec Nico (`/conception D151`). Sources : D151 (a)(b), retours F5
> de `sprint_beau_temps_toit` ; rattachée à D54 (a) HUD diégétique. Prolonge
> `conception_fenetre_meteo_rose.md`. Sprint : `sprints/joueur/interface/sprint_encart_muet/`.
> Golden intact partout (rien dans le tick).

## 1. Constat (lu au code le 2026-12-11)

- `world/SkyPanel.cs` pose **deux libellés** sous la vignette :
  - ligne **de lecture**, montrée **toujours** : le libellé médian de `SIGNE_COMPOSE`
    (`sim/ciel.py`) si un composé approche, sinon `SkyRead(neb)` (4 crans sur la nébulosité
    BRUTE : < 0,20 « ciel dégagé », < 0,45 voilé, < 0,70 couvert, sinon bas et lourd) ;
  - ligne **du nom** : `nom_compose`, joint par le moteur au palier `météo` ≥ 4
    (`NOMMAGE_PALIER`).
- `world/SkyVignette.cs` peint sur des valeurs **lissées puis quantifiées** (`_nebCur`,
  `_convCur` normalisée par `ConvRef`, crans de 1/8) : ciel nu si
  neb + ½·conv < `BeauTempsSeuil` 0,18 ; halo si 0,18 < neb < 0,72.
- Deux défauts en un : **seuils différents** (0,20 contre 0,18 sur une autre grandeur) ET
  **valeurs différentes** (brute contre lissée) → « ciel dégagé » couvre un ciel nu et un ciel
  avec nuages, et pendant une transition le texte devance le dessin.
- Le pont passe déjà le palier `météo` à `ciel_semaine` (`tools/simserver/serialize.py`).
- Palier 2 `météo` jamais atteint par un joueur passif (banc ③ de la fenêtre météo) ; palier 3
  non mesuré.

## 2. Décisions (Nico, 2026-12-11)

| # | Décision |
|---|---|
| E1 | **Paliers 1-2 `météo` : aucun texte sous l'encart.** Le joueur lit la vignette seule (philo #5, #6). |
| E2 | **Palier 3 (maîtrise) : la ligne de lecture revient** — même seuil que le basculement interprétatif du carnet. Palier 4 : le nom du composé, inchangé. |
| E3 | **Le libellé du composé suit E1/E2** : muet sous le palier 3. Le préavis reste perceptible pour TOUS par le plomb et le liseré rouge (le principe « le ciel se plombe pour tous » de l'effondrement météo tient, par l'image). |
| E4 | **Une seule source** : au palier 3, le texte se déduit de l'état que la vignette **vient de peindre** (crans lissés), jamais de la valeur brute. |
| E5 | **Cinq noms**, sur l'état peint (neb et conv normalisée, en crans) et avec les seuils mêmes de `SkyVignette.Peindre` : « grand ciel bleu » (charge = neb + ½·conv < 0,18 : ni nuage, soleil plein) ; « beau, quelques nuages » (neb < 0,18 mais charge ≥ 0,18 : soleil plein, nuages ramenés par la convergence) ; « ciel voilé » (0,18 ≤ neb < 0,45 : halo) ; « ciel couvert » (0,45 ≤ neb < 0,72) ; « ciel bas et lourd » (neb ≥ 0,72 : plus de halo). Une seule borne par grandeur, partagée par le dessin et le texte (constantes communes, pas recopiées). |
| E6 | **Gate côté moteur** (« Godot bête ») : `ciel_semaine` expose `lisible` (palier ≥ `LECTURE_PALIER` = 3). `signe_compose` reste joint pour tous (la vue en a besoin pour le liseré). |

## 3. Modèle

- `sim/ciel.py` : constante `LECTURE_PALIER = 3`, champ `lisible: bool` dans `CielSemaine`.
- Pont : `ciel.lisible` (ajout rétro-compatible, version 0.6.29).
- Vue : `SkyVignette` expose la lecture de l'état peint (fonction pure des crans). `SkyPanel`
  n'affiche la ligne de lecture (fond OU composé) que si `lisible` ; la ligne du nom reste
  telle quelle (déjà gatée au 4). Clé absente → muet.

## 4. Coût

Tick : nul. Vue : une chaîne recalculée au changement de cran. Aucune cuisson.

## 5. Hors périmètre

Le reste du HUD texte (Vigueur, notifications) reste en D54 (a)(c). Le carnet ne change pas.
L'atteignabilité du palier 3 `météo` n'est pas recalibrée : qu'elle soit rare est voulu.
