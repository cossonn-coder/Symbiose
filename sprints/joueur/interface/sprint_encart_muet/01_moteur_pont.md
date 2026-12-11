# ① Moteur + pont — `ciel.lisible` (sprint ENCART MUET, D151)

À lire avant : `CLAUDE.md`, `00_etat.md` de ce dossier, `docs/joueur/interface/conception_encart_muet.md`
(décisions E1-E6). Lancement depuis `data/code/`. **Ne pas lancer `test_epaisseur_500ans`.** Pas de DeepSeek.

## Objectif
Le moteur dit à la vue si le joueur sait LIRE le ciel en mots : `lisible = palier météo ≥ 3`.
C'est le même modèle que `nom_compose` (gaté au palier 4, côté moteur) : la vue reste bête.

## À faire
1. `sim/ciel.py` : constante `LECTURE_PALIER = 3` (commentaire pédagogique : palier « maîtrise », celui
   où le carnet bascule en interprétatif ; sous ce palier, l'encart est MUET, le préavis passe par l'image).
   Champ `lisible: bool` dans `CielSemaine`, calculé dans `ciel_semaine` à partir de `palier_climat`.
   **Ne pas vider `signe_compose`** sous le palier : la vue s'en sert pour allumer le liseré rouge
   (`compose.Count > 0` dans `world/SkyPanel.cs`). Mettre à jour la docstring (le libellé du composé
   n'est plus « montré pour tous » : seul son effet visuel l'est).
2. Pont `tools/simserver/serialize.py` (bloc `ciel`) : clé `"lisible": cs.lisible`. Commentaire voisin à jour.
3. Version du pont → **0.6.29** (`tools/simserver/version.py` : constante + entrée d'historique sur le
   modèle des précédentes : « `ciel` gagne `lisible` (bool, palier météo ≥ 3), ajout rétro-compatible »).
   Les suites qui attendent la version en dur doivent passer à 0.6.29 : les trouver au `grep -rn "0\.6\.28"
   tests` (plusieurs fichiers), ne changer que l'attendu de version.
4. Tests (`tests/test_ciel_compose.py`, ou suite voisine si plus logique) : `lisible` faux aux paliers 0, 1, 2,
   vrai à 3 et 4 ; `signe_compose` présent quel que soit le palier quand un composé approche ; `nom_compose`
   inchangé (palier 4). Un test au pont si une suite simserver teste déjà le bloc `ciel` (sinon, s'en tenir à
   `ciel_semaine`).

## Golden
**Inchangé** `bce813af…` (`python3 -m tests.test_golden`) : `ciel_semaine` est une lecture pure hors tick.
S'il bouge, c'est une erreur — annuler, ne jamais re-figer.

## Vérifier
Golden, suites ciel/pont touchées vertes (`python3 -m tests.test_sim_server` et les suites dont la version
attendue a changé). Snapshot du pont : seule la clé `ciel.lisible` est neuve.

## Ne PAS faire
Aucun C# (c'est ②). Ne pas toucher aux seuils du composé, à `NOMMAGE_PALIER`, ni au calcul de la maîtrise.

## Fin
Mettre à jour `00_etat.md` (ligne ① + §Mesures : tests passés, version du pont).
