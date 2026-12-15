# Conception — rivière et chemin de lisière en splats (FIGÉE 2026-12-15)

Sprint : `sprints/rendu/splatting/sprint_riviere_chemin_splats/`. Rattache D118 (C) « rivière animée en
SNES » et le reliquat D149 « chemin non peint côté rivière/falaise ». Golden **`bce813af…` intact** à
tous les tronçons (le smoke n'a pas de ceinture).

## 1. Constat (captures VM du 2026-12-15, graines 42 et 7)
- **Rivière** (`visuals/DecorLayer.Eau.cs`) : dernier élément de lisière en **aplats vectoriels** — 7 bandes
  de bleus francs, berges beiges unies, reflets en tirets, étincelles `EauScintillement` (~3 Hz). Elle
  tranche sur la prairie du kit splat comme une carte de géographie.
- **Chemin** (`visuals/DecorLayer.Chemin.cs`) : bande brun uni + 2 ornières à la règle + herbe centrale ;
  s'arrête net au bord du jardin ; rien côté rivière/falaise.
- **Moteur complet** : `ligne_eau` (largeur du lit via `FacteurLit`), ouvrages `endiguer`/`deriver` +
  rupture (`tick_ouvrages`), mare creusée en lisière (`creuser_secteur`), `tick_berge` → humidité du jardin.
  Le pont exporte déjà `ligne_eau` et `ouvrage` (`CHAMPS_VUE`), la vue ne lit pas `ouvrage`.
- **Briques DA existantes** : matériaux de tapis résidents par palier (`TapisMateriaux` : `terre_fine`,
  `sable_gravier`, `herbe_rase`, `neige`… ; palettes VASE/TOURBE, décision E5), eau DA de la mare
  (`eau_mare.gdshader` : rampe + Bayer 4×4, scintillement, rides au vent, ronds de pluie, glace), kit de
  lisière en splats (`lisiere_galet`, `lisiere_roseau`, herbe haute…), pièces cuites isolées (patron
  `boite_lettres.js` + `BoiteAuxLettresNode.cs`). Décision E1 du sprint sol : **« l'eau au shader, seul son
  lit est cuit »**.
- La graine 42 (F5 par défaut) n'a **pas** de rivière ; 69 % des graines en ont une [n=2000].

## 2. Décisions (Nico, 2026-12-15)
| # | Décision | Pourquoi |
|---|---|---|
| R1 | **Rivière en splats + ouvrages visibles.** Lit en matériaux (gravier/sable au fond, vase aux bords), eau au shader de la famille mare + **courant** vers l'aval ; berges kit densifiées ; endiguer = seuil de pierres en travers (eau élargie en amont), dériver = rigole qui quitte le lit, mare creusée en lisière visible, ouvrage rompu = restes qui s'effacent. | Homogénéité DA (E1) ; une rivière qui coule est son ÉTAT (règle « l'animation est un signal ») ; les gestes de paysage existent mais ne se voyaient pas (philo #5/#6 : action → conséquence visible). |
| R2 | **Chemin en lisière + franchissement.** Terre battue en matériau de tapis, ornières tassées plus sombres, herbe rase au milieu, bords irréguliers d'herbe haute ; jamais peint sur une tuile simulée ; raccord à l'allée de pierre si elle touche le bord, sinon s'évase au bord ; **passerelle en planches** côté rivière, **marches taillées** côté falaise. | La vue ne ment pas sur le sol simulé ; le chemin mène toujours à la boîte aux lettres. |
| R3 | **Saisons, vue seule, LUES du moteur** : flaques dans les ornières pendant la pluie (`MeteoPlantes.Pluie`), neige (`MeteoPlantes.SnowRaw`), glace sur les bords calmes de la rivière au grand froid (`weather.t_air` du snapshot), le courant reste ouvert au milieu. | Rien d'inventé côté vue ; aucune règle de jeu. |
| R5 | **Plus de vert uni au bord du jardin** (Nico, ajout du 2026-12-15) : le fond de fenêtre (`FondChemin` = `Palette16.GazonChemin`, `WorldView.cs` `SetDefaultClearColor`) apparaît en aplats là où ni les tuiles, ni le quad des allées (`PoserAllees`), ni la lisière ne couvrent — la frontière sinueuse de la lisière (±`AmplitudeCm` = 140 cm) découvre des liserés entre le rectangle des tuiles et le décor, coins compris. Ces trous prennent **le sol de la lisière du secteur voisin** (même tapis du kit : prairie, ourlet de forêt, friche, pierrier ; le lit pour la rivière), jusqu'au bord des tuiles. | Plus aucun pixel de la couleur de fond visible dans le monde ; la lisière « touche » le jardin. |
| R4 | **Seule touche moteur** : mémoire de rupture d'un ouvrage (type + ancienneté, effacée après quelques années) exposée au pont (0.6.35). | Les restes doivent survivre à une sauvegarde et venir de la vérité Python. |

## 3. Modèle de rendu
- **Eau de rivière** : un nœud/lot dédié (1 draw call) au shader `eau_riviere` ; la partie commune avec la
  mare (rampe, Bayer, scintillement, rides, ronds de pluie, glace) est factorisée en include partagé — la
  mare ne doit **pas** changer d'aspect. Ajouts rivière : **courant** (traits de reflet qui défilent vers
  l'aval, sens déterministe par secteur, vitesse fixe), **glace de bord** (seuil sur `t_air`, bords
  d'abord, chenal ouvert au milieu). Couleurs depuis `RampesDa.Matieres` (une source chromatique).
- **Lit** : fond en matériau `sable_gravier` (palette « gravier de rivière »), bandes de bord en
  `terre_fine` palette VASE, liseré de berge ; tout lu dans `TapisMateriaux.Courant` (déjà résident).
- **Couche sol de lisière** : la même mécanique (ruban de maille → matériau de tapis + palette) sert au lit
  et au chemin. Les touffes de prairie du kit ne doivent ni recouvrir l'eau ni le chemin (soit la couche
  s'intercale, soit le semis évite la bande — patron `SurChemin`) : **à vérifier au code**.
- **Ouvrages / franchissements** : pièces cuites hors ligne (recettes `tools/splat/recettes/`) — seuil de
  pierres, fascines/pieux, restes (pierres éparses, pieux cassés), passerelle en planches, marches taillées.
- **Ancienne rivière en aplats conservée** derrière l'interrupteur splats existant (Maj+F11 /
  `SYMBIOSE_SPLATS=0`) ; rien n'est supprimé (règle « conserver le code »).

## 4. Perf
Décor reconstruit seulement au changement de palier (35-58 ms [VM]) ; eau = 1 lot shader ; matériaux déjà
résidents → **≈ 0 sur le tick**, vue seule. Garde : pas de redessin du décor par image (le courant vit dans
le shader, TIME).

## 5. Tronçons
① moteur+pont mémoire de rupture · ② recettes splats + palettes · ③ eau + lit · ④ berges & ouvrages ·
⑤ chemin + franchissements + saisons + bord du jardin sans vert uni (R5) · ⑥ banc F5 + clôture. Golden intact partout.

## 6. Graines de banc
Chemin côté rivière : **15** (est), **17** (ouest) · côté falaise : **2** (ouest), **4** (est) · rivière sans
chemin : **7** (sud et ouest).
