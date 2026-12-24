# 03 — Le pont, drainer, dériver, et ce que le jeu en dit (golden inchangé)
**But** : tout se voit et se mesure de l'extérieur ; les gestes et les textes disent vrai. EX-46, 47 et 50. DEC-41.

## À faire
1. **Temps imposé** (`sim/temps_impose.py`, `GENRES`) : trois genres de plus, `beau` (Beau temps, 0), `canicule` (Canicule, 1,0), `vent` (Tempête, 0,5). Vérifier que `lire_option`, la fenêtre météo et les signes du ciel les disent juste. Son commentaire dit « sous le seuil des coups durs » :
   la canicule, comme le gel, est au-dessus (`sim/ciel.SEUIL_SEVERE` 0,8), et deux semaines de suite font le signe du grand danger (`COMPOSE_SEUIL` 1,8). L'écrire, garder 1,0.
2. **Option `sans_abri` d'`init`** : contrôle et refus comme `sans_riviere` (`tools/simserver/commands.py` l. 137 à 140 et 326 à 330, `tests/test_sans_riviere.py`), mais la marque va dans `game_state`, pas dans la ceinture. Pour ce qui est de SÉCHER, terre et plantes, le vent vaut partout celui de la masse d'air.
   Elle touche les DEUX lectures de `vent_seche` posées au 01, `semaine_tuile` et `boire`, et rien d'autre. Le champ `vent` (que l'exigence relit au pont) et ses autres lecteurs ne changent pas : froid, casse, abeilles, pollen, litière, mouillage des feuilles, `WIND_TRANSPI_COEF`.
3. **`drainer`** (`sim/actions/gestes.py`) : vide aussi ce qui dépasse la réserve, en haut (`capacite_champ`) et au milieu (`etages_dessous(eco.profil)[0]`) de la parcelle ; la réserve reste. Coût, flaque et mémoire de marais inchangés. À la mare ou sur une rive poussée, la nappe remplit de nouveau la semaine suivante : normal.
   Message du pont (`tools/simserver/actions.py` l. 476 à 480, lire l'eau AVANT le geste), trois cas : une flaque → la phrase d'aujourd'hui, « drainé : la flaque s'écoule, le marais recule », gardée ; pas de flaque mais de l'eau en trop → « drainé : l'eau en trop s'en va, l'air revient » ; ni l'une ni l'autre → « la terre n'avait pas d'eau en trop ».
4. **`deriver`** : si la ligne d'eau est déjà sous le terrain (`ligne_eau` < 0, lue AVANT le geste), le geste passe quand même et le message dit que l'eau coulait déjà plus bas que la terre : les rangs ne sècheront pas davantage. « L'eau », pas « la rivière » : le geste vaut aussi pour une mare creusée au bord.
   Le message se fait dans `route_peripherie` (`tools/simserver/peripherie_route.py` l. 164), pas dans la façade (`sim/actions/paysage.py`, dont le commentaire de `deriver` est à corriger).
   Fiche (`sim/geste_corpus.py` l. 610, les trois niveaux ; « il APPELLE à lui l'eau des plots voisins » est faux depuis DEC-11) et carnet (`sim/carnet.py` l. 374 et 375) : le bord se RESSUIE s'il était gorgé ; la rivière ne prend que l'eau en trop. Garder ce qui reste vrai : l'ouvrage fragile, l'eau qu'on déplace.
   Relire aussi la fiche de `drainer` (l. 528, « fait deux choses » : trois maintenant), celle du signe `asphyxie` (`sim/signes_corpus.py` l. 80 et 81), l'anémomètre (`sim/outil_corpus.py` l. 476, redevenu vrai au 01) et la fiche du paillage (l. 135).
   Le carnet ne connaît pas l'état du bord : une phrase vraie dans les deux cas, pas un branchement.
5. **Version du pont** : 0.6.54, en-tête du protocole mis à jour (options, genres) dans `tools/simserver/version.py` ; deux tests portent le numéro en dur, `tests/simserver/structures.py` l. 17 et `tests/simserver/delta.py` l. 97.
6. **`git grep`** sur « évapor », « dessèch », « assèch », « vent » dans `sim/*corpus*.py`, `sim/carnet.py`, `sim/signes_corpus.py` : tout texte qui contredit le calcul se corrige, ou se note ici.

## Preuve
- Golden, population et vigueur INCHANGÉS depuis le 02. `test_sim_server` (fonctions neuves : options, genres, drainer, dériver), `test_marais`, `test_temps_impose`, `test_sans_riviere`, `test_peripherie_voix`, et ceux que `git grep -l "drainer\|deriver" tests` donne (onze fichiers, dont `test_peripherie_eau_roche` et `test_gestes_lisibles`).
- `sans_abri` : même partie avec et sans, seules l'eau et ce qui en découle changent ; la carte `vent` est identique la première semaine.
- Drainer sur une argile gorgée sans flaque : `eau_haut` à 1,00 au plus juste après ; une semaine plus tard, plus bas que sans le geste.
