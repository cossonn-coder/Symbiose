# ④ Vue Godot : la terre mouillée fonce puis se ressuie

**Lire** : `CLAUDE.md`, `00_etat.md`, conception §2-3. Dépend de ①-③. Dernier tronçon.

**Objectif** : après une pluie, la terre qui a de l'eau en trop est plus SOMBRE ; elle s'éclaircit en se
ressuyant. Le sable pâlit aussitôt, l'argile reste sombre plusieurs semaines : le joueur lit le caractère de
son sol sans chiffre (philo #5).

**Pont** (`data/code/tools/simserver/sol_canvas_pont.py`, bloc du sol, appelé dans `serialize.py`) : liste creuse
`sol_mouille = {tuile: [[r, c, part], …]}`, `part` = excès au-dessus de la capacité, normalisé jusqu'à
`HUM_CAP`, plots en flaque ou en marais omis (déjà dessinés). Patron : `sol_sec_par_tuile`. Lecture pure, via
`eco.capacite_champ`. Incrémenter `ENGINE_VERSION` (`version.py`, 0.6.48 le 2026-12-23) avec sa note.
Vérifier d'abord que la liste n'est pas presque toujours vide : l'excès est lu APRÈS drainage. Si le sable ne
montre jamais rien, c'est attendu ; si l'argile non plus, abaisser le seuil de lecture et le consigner.

**Vue** : le tapis du sol (`visuals/TapisSol.Eau.cs`, `tapis_eau.gdshaderinc`) a déjà flaque, marais, sec,
berge dans les 4 canaux de `carte_e` : ils sont TOUS pris. Choisir la solution la plus simple (nouvelle petite
carte, ou partage du canal SEC, puisque sec et mouillé s'excluent) et l'expliquer en commentaire. Teinte : la
même terre, foncée, dans la palette 34 couleurs. Pas d'animation. Clé absente → rendu d'avant.

**Vérifier** : `dotnet build Symbiose.csproj` vert ; captures VM (`tools/capture_vm.sh`, ×4 et ×8) d'une semaine
de pluie puis de la suivante, tuiles argile et sable côte à côte ; test Python du bloc ; taille du snapshot.
**Golden : INTACT.**

**F5 pour Nico** (ressenti seul) : la terre foncée se distingue-t-elle de la flaque et du marais ? Voit-on
l'argile rester sombre plus longtemps que le sable ?
