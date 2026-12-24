# 03 — Le pont, drainer, dériver, et ce que le jeu en dit (golden inchangé)
**But** : tout se voit et se mesure de l'extérieur ; les gestes et les textes disent vrai. EX-46, 47 et 50. DEC-41.

## À faire
1. **Temps imposé** (`sim/temps_impose.py`) : trois genres de plus, `beau` (Beau temps, 0), `canicule` (Canicule, 1,0), `vent` (Tempête, 0,5). Vérifier que `lire_option`, la fenêtre météo et les signes du ciel les disent juste.
2. **Option `sans_abri` d'`init`** : comme `sans_riviere` (`fields/peripherie.couper_eau_rivieres`, `tools/simserver/commands.py`, `tests/test_sans_riviere.py`). Pour ce qui est de SÉCHER, terre et plantes, le vent vaut partout celui de la masse d'air. Le champ `vent` et ses autres lecteurs (froid, casse, abeilles) ne changent pas.
3. **`drainer`** (`sim/actions/gestes.py`) : vide aussi ce qui dépasse la réserve, en haut et au milieu de la parcelle ; la réserve reste. Coût, flaque et mémoire de marais inchangés. Message du pont : « drainé : l'eau en trop s'en va, l'air revient » s'il y avait de l'eau en trop, « la terre n'avait pas d'eau en trop » sinon.
4. **`deriver`** : si la ligne d'eau est déjà sous le terrain, le geste passe quand même et le message dit que la rivière coulait déjà plus bas que la terre : les rangs ne sècheront pas davantage.
   Fiche (`sim/geste_corpus.py`, `deriver`) et carnet (`sim/carnet.py`, `terrassement/deriver`) : le bord se RESSUIE s'il était gorgé ; la rivière ne prend que l'eau en trop. Relire aussi la fiche de `drainer`, celle du signe `asphyxie` (`sim/signes_corpus.py`), l'anémomètre (`sim/outil_corpus.py`) et la fiche du paillage.
   Le carnet ne connaît pas l'état du bord : une phrase vraie dans les deux cas, pas un branchement.
5. **Version du pont** : 0.6.54, en-tête du protocole mis à jour (options, genres).
6. **`git grep`** sur « évapor », « dessèch », « s'assèch », « vent » dans `sim/*corpus*.py`, `sim/carnet.py`, `sim/signes_corpus.py` : tout texte qui contredit le calcul se corrige, ou se note ici.

## Preuve
- Golden, population et vigueur INCHANGÉS depuis le 02. `test_sim_server` (fonctions neuves : options, genres, drainer, dériver), `test_marais`, `test_temps_impose`, `test_peripherie_voix`, et ceux que `git grep -l "drainer\|deriver" tests` donne.
- Drainer sur une argile gorgée sans flaque : `eau_haut` à 1,00 au plus juste après ; une semaine plus tard, plus bas que sans le geste.
