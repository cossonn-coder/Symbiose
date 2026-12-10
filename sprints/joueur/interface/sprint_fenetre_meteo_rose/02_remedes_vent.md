# ② Remèdes du vent, sous portes — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (**verdict des portes du ①**), `docs/joueur/interface/conception_fenetre_meteo_rose.md` (§3.6).
Code : `visuals/WindWave.cs`, `visuals/PlantRenderer.Wind.cs`, `visuals/BakeQueue.cs`, `visuals/PlantBaker.cs`,
`visuals/LeafFallLayer.cs` (exemple de lissage existant : `VentLissageS`), `visuals/DecorLayer.Vent.cs` et
`visuals/PuddleLayer.Signaux.cs` (lecteurs de `WindWave.Force`).
Golden attendu : **`bce813af…` INTACT** (vue seule). Filet : `dotnet build Symbiose.csproj`.

## Si les DEUX portes sont fermées
Ne rien changer au code ; écrire dans `00_etat.md` « ② sauté (portes fermées [VM]) », commit, fin.

## (a) Porte LISSAGE ouverte — la force glisse au lieu de sauter
Intention : la force **affichée** (`WindWave.Force`) rejoint la force du snapshot par une rampe de quelques
secondes (constante nommée, ex. ~3 s, calibrage F5), au lieu de sauter au changement de semaine. Points à
vérifier au code AVANT d'agir :
- `Apply()` déclenche les invalidations (`forcit`, `drift`) sur la force : elles doivent porter sur la force
  **cible** (le vent qui VA souffler), pour que l'atlas soit prêt avant que la force lissée n'y arrive —
  sinon on recrée des plantes figées.
- Tous les lecteurs de `WindWave.Force` (shader du décor, flaques, feuilles) doivent voir la même valeur
  lissée — un seul point de lissage, dans `WindWave`, au `_Process` (le temps = accumulateur déterministe).
- `Active`/`CalmForce` : le retour au calme ne doit pas couper net avant la fin de la rampe.
- Le banc `--capture-vent` (override) : garder une option sans lissage si un banc existant en dépend.

## (b) Porte POSE PENDANT RECUISSON ouverte — pas de plante bloquée
Intention : tant qu'une plante attend sa recuisson, elle ne doit pas rester figée à une pose trop droite.
Pistes, à choisir sur la mesure : prioriser dans la file les plantes visibles plafonnées ; et/ou invalider
**à l'avance** (sur la force cible, cf. (a)) ; et/ou, en dernier recours, garder l'ancienne image et
l'incliner un peu (seulement si c'est simple et sans coût par image). Ne pas changer la densité ni le budget.

## Vérification
Rejouer le banc du ① (mêmes conditions) : chiffres avant/après côte à côte dans `00_etat.md`, avec leur limite
dans le libellé. Coût `[Vent]` (ms/frame) avant/après.

## Ne PAS faire
- Toucher `data/code/` (le moteur garde son vent hebdomadaire). Lancer `test_epaisseur_500ans`.
- Changer les constantes de l'onde (λ, fréquence, enveloppe) : ce n'est pas le sujet.

## Fin de tronçon
`00_etat.md` : ligne du tableau, avant/après, points F5 ajoutés au §F5. Golden intact, build vert. Commit.
