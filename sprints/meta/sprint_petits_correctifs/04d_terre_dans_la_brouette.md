# 04d — La terre dans la brouette (golden INCHANGÉ)
À faire après le 04c et avant le 06. Demande de Nico (2026-12-31), à propos de la terre prise à la bêche : « par exemple pour la mettre dans la brouette ». Moteur, pont, vue. Lire `data/code/sim/brouette.py` et `world/WorldView.Brouette.cs` en entier.
## Choix de conception, acceptés par Nico le 2026-12-31 (« ça part comme ça »)
- **Même geste que le 04c, une source et une arrivée de plus.** Bêche en main : clic sur un tas, puis clic sur la brouette = chargée. Clic sur la brouette, puis clic sur une parcelle = une pelletée reposée. Pas de verbe neuf côté joueur.
- **Elle tient 3 pelletées**, 45 cm de terre sur une parcelle, soit ~110 L [calcul : 50 × 50 × 45 cm]. Pleine : refus en clair, sans Vigueur.
- **C'est par elle que la terre change de tuile.** À la bêche seule, on reste sur la même tuile. Le total se conserve donc sur le monde entier, brouette comprise, et non plus tuile par tuile.
- Elle garde sa terre quand on la laisse, qu'on la range ou que le temps passe. Brancards cassés : on peut encore la vider sur place.
- **« On peut la charger comme on veut »** (Nico, 2026-12-31, après coup) : rien n'exclut rien, seule la PLACE compte. **« Une brouette a dix places »** (Nico, même jour) : `BONUS_CAPACITE` passe de 3 à 10. Une pelletée entamée prend 3 places [choix dit à Nico, pour garder 3 pelletées au plus, ~110 L], le broyeur 2, un outil 1. Donc `bonus_capacite` baisse de 3 places par pelletée portée. Plus assez de place pour ce qui est déjà chargé : la pelletée est refusée, en clair. Cette règle remplace « terre et broyeur ne vont pas ensemble ».
## À faire
1. **État** : les cm de terre portés, sur l'objet brouette, absents tant qu'elle n'en a jamais porté. Rien si le joueur n'a pas de brouette ou joue sans outils incarnés.
2. **Geste** du 04c étendu : la source ou l'arrivée peut être la brouette. Mêmes refus avant la Vigueur. Portée : `PORTEE_CM` pour une brouette laissée au jardin ; aucune condition quand elle suit. Chaque pelletée fatigue les brancards comme un glanage, si `brouette.py` le permet sans détour.
3. **Graines et plantes** : la terre qui passe par la brouette n'emporte pas de graine. Celles du tas restent sur place si le tas y reste, sinon elles tombent avec le reste sur la parcelle.
4. **Pont** : la terre portée dans l'objet du snapshot, `version.py`.
5. **Vue** : bêche en main, la brouette est cliquable comme source et comme arrivée ; mains libres, le clic d'aujourd'hui (elle suit, on la laisse) ne change pas. La caisse montre de la terre, plus ou moins haute selon la charge. **L'inventaire peut monter à 13 cases** (2 + 1 panier + 10) au lieu de 6 : vérifier qu'elles tiennent à l'écran, et que les outils se voient dans la caisse au-delà de trois.
6. **Voix** : le niveau 2 ou 3 de la fiche du geste dit que la brouette porte la terre plus loin.
## Preuve
Tests : charger 3 fois, refus à la 4e ; vider sur une autre tuile ; total du monde constant ; broyeur et deux pelletées ensemble, refus à la troisième, et le broyeur refusé si trois pelletées sont déjà là et les bras pleins ; laissée, rangée, brancards cassés ; joueur sans brouette identique. Vue : `dotnet build` propre, `BancBrouette` et `--clic` verts, capture de la caisse vide, à moitié, pleine.
