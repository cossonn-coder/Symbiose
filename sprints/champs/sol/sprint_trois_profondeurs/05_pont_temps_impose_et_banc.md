# 05 — Le pont, le temps imposé et le banc des deux terres (golden INCHANGÉ)
**But** : tout ce qu'observent EX-3 et EX-9 à EX-18 existe dans le pont. Le testeur ne lit que lui : les noms ci-dessous sont ceux de `epic_sous_sol/verif/`, au caractère près.

## Le pont (`data/code/tools/simserver/`)
Le neuf va dans un fichier à part (patron `racines_pont.py`) : `serialize.py` est à 376 lignes de code. Version suivante dans `version.py`, avec son en-tête ; la citent en dur `tests/simserver/emission.py`, `delta.py`, `voix.py`, `structures.py`, `conteneurs.py`.

| Clé | Contenu | Sert à |
|---|---|---|
| `fields` → `eau_haut`, `eau_milieu`, `eau_fond` | part de la réserve pleine : 1 = pleine, au-delà = gorgé. Calculés du moment, comme `vitalite` dans `cmd_fields` (`commands.py`) : un cas à part ET une entrée au registre | EX-9, 12, 13, 14, 16 |
| `world.tiles[].profil` | `[surface, milieu, fond]`, natures de sol (`_world_static`) | EX-3, 13 |
| `plants[].eau_recue` | 0 à 1, 3 décimales ; `null` avant le premier service et en pot | EX-10 |
| `plants[].bilan` | sucres gagnés dans la semaine = `plant.bilan_net`, pleine terre et pots | EX-18 |
| `plants[].soif_fond` | vrai si la plante a soif (`eau_recue` < 0,6) alors que le fond offre moins de la moitié sous ses racines ; absent sinon | info-bulle du 06 |
| snapshot `eau_haut` | la même part, par tuile, grille dense à 2 décimales, dans `cartes_sol_pont.py` (`CLES_CARTES_SOL`) | la vue du 06, qui ne lit que le snapshot |

- Existent déjà, à ne pas renommer : `leaf_symptoms` (EX-10, 11), `altitude` (EX-3), `eau_surface` (EX-17), `world.tiles[].soil`, `plants[].name`, `week_in_year`.
- `sol_sec` (`sol_canvas_pont.py`) compte encore sec tout plot sous 0,5 d'humidité brute, l'ancien seuil de la soif : le lire sur `eau_haut` sous 0,5, et rendre cette part. `test_gestes_lisibles` (l. 205) suit.
- La phrase de `soif_fond` vient de Python, à côté de `VOIX_CAUSE` (`sim/signes_corpus.py`), livrée par la commande `legende` : la vue n'écrit aucun texte. Ex. « la terre est sèche jusqu'au fond ».

## Le temps imposé
- Option `temps_impose` de `init` : un dictionnaire `{"12": "sec", "13": "sec", "25": "pluie", …}`, semaine de l'année (texte) → `sec`, `pluie` ou `gel`. C'est la forme qu'envoie `temps()` de `verif/commun.py`. Semaine absente = météo du jeu. Tous les ans.
- **Quelle semaine ?** Celle du snapshot qui MONTRE ce temps : `week_in_year` et `weather` du même snapshot. Le snapshot de la semaine 12 montre la météo de la semaine que le moteur vient de simuler, la 11 : la clé `"12"` s'applique donc à la
  semaine 11 du moteur. Tous les tests du testeur comptent ainsi (`temps_tenu`) ; décalé d'une semaine, ils se déclarent « non observables ». L'écrire dans l'en-tête de `version.py`.
- `sec` = « Sécheresse » (0 mm ; « Beau temps » en laisse tomber 3,5 avec le rythme moitié). `pluie` = « Pluie prolongée ». `gel` = « Gelée tardive », qui doit vraiment geler (il servira au sprint de la relève).
- **Un seul point de vérité.** Tous ces lecteurs doivent voir le temps imposé, et la plupart n'y passent pas par la même porte : `boucle.py` (l. 107 à 110), `serialize.py` (l. 509, et `weather_signs`), `sim/ciel.py` (132), `sim/wind.py` (139 et 189),
  `sim/weather.py` (`forecast` 364, `weather_signs` 466), `sim/tonne.py` (192), `sim/eau_arrosoir.py` (80), `sim/champignon_role.py` (97), `tools/jardinier_auto/repiquage.py` (86), `perf.py` (200).
  Cinq tests remplacent `weather_state(seed, week, pluie_forcee=False)` : garder cette signature. Piste, non essayée : le troisième argument accepte aussi un événement, tiré de la partie par une petite fonction.
- Option absente : météo inchangée au bit près.

## Le banc `deux_terres` (`data/code/bancs/`, registre `BANCS` dans `__init__.py`)
Trois tuiles de même taille, sable, terre et argile, profil uniforme, neuf « Plantain lancéolé » (`PlantainLanceole`) du même âge sur chacune, aux mêmes places. Sans herbes sauvages (`feral_off`, posé dans `BANC_POST_INIT`), sans ceinture.
- Relief plat : `init_eco` bosselle le terrain, remettre `altitude` à `ALT_BASE` partout. Même N, P, K et même vie du sol sur les trois, sinon EX-18 mesure la nourriture. Même soleil : trois tuiles alignées au sud de la maison, origines multiples de 50 cm.
- Haut plein à l'ouverture sur chaque terre. Départ en semaine 1 (défaut) : EX-18 compte le printemps jusqu'à la semaine 13, puis l'été.
- Plantains bien installés (patron `_installee` de `bancs/sous_sol.py`, qui leur donne l'hiver vécu) : ils doivent tenir 26 semaines. Tuiles assez grandes pour qu'il reste du sol nu : EX-14 lit la moyenne de toute la tuile.

## Preuve
Golden inchangé. `test_sim_server` et `test_fenetre_meteo` verts (la fenêtre météo du jeu n'annonce pas autre chose que le temps imposé), un test pour le banc, un pour `temps_impose` (chaque lecteur de la liste, et la bonne semaine).
Jouer EX-3 et EX-9 à EX-18 par le pont, graines 42, 7, 2026, noter les chiffres dans `00_etat.md`. Une exigence manquée : la dire, avec la mesure ; ne pas déplacer le seuil.
- EX-9, 10, 11 : `sec` des semaines 12 à 24, puis `pluie` en 25 et 26. EX-12 : un arrosoir en semaine 20. EX-13, 16, 17 : `full` sans temps imposé, 156 semaines.
- EX-14 : quatre semaines de `pluie`, puis huit de `sec`. EX-18 : treize de `pluie`, puis treize de `sec`.
- EX-14 est serrée : l'argile repasse sous 1 une à deux semaines après la pluie, le sable et la terre en une [calcul d'une parcelle, hors moteur]. Et le test actuel la dira sans doute « non observable » à cause du sable : voir `00_etat.md`, ne rien tordre.
