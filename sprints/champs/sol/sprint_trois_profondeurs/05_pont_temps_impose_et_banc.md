# 05 — Le pont, le temps imposé et le banc des deux terres (golden INCHANGÉ)
**But** : tout ce qu'observent EX-3 et EX-9 à EX-18 existe dans le pont.
## À faire (`data/code/tools/simserver/`, version du pont incrémentée)
- `fields` : `eau_haut`, `eau_milieu`, `eau_fond`, 1 = réserve pleine (au-delà de 1 : gorgé).
- `world.tiles[].profil` : `[surface, milieu, fond]`.
- `plants[].eau_recue` (0 à 1) et `plants[].bilan` (sucres gagnés dans la semaine).
- Option `temps_impose` de `init` : liste de tranches `{de, a, temps}` en semaines de l'année, `temps` parmi `sec`, `pluie`, `gel`. Hors tranche, la météo du jeu. Elle passe par le même chemin que `pluie_forcee`
  (`sim/weather.weather_state`), clé absente = météo inchangée au bit près. `gel` = une semaine de gel tardif : il servira au sprint de la relève.
- Banc **`deux_terres`** (`data/code/bancs/`) : trois tuiles, sable, terre et argile sur toute la profondeur, neuf plantains du même âge sur chacune, sans herbes sauvages, relief plat.
## Preuve
Golden inchangé, `test_sim_server` et `test_fenetre_meteo` verts (la fenêtre météo du jeu ne doit pas annoncer autre chose que le temps imposé). Jouer EX-9 à EX-18 par le pont, noter les chiffres dans `00_etat.md`.
Une exigence manquée : la dire, avec la mesure ; ne pas déplacer le seuil.
