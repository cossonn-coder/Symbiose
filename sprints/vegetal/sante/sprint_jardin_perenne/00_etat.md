# Sprint JARDIN PÉRENNE (D187) — carnet de conception

**Phase A : diagnostic puis arbitrages. RIEN N'EST FIGÉ, aucun kickoff.** Ouvert le 2026-12-22 (`/conception D187`).

## Sujet
Le jardin `full` perd ses vivaces et ses arbres en 10 ans (chronique de Nico, cf. `DETTE.md` D187).
Pistes de départ, non vérifiées : (a) asphyxie ; (b) sciaphiles et persistantes mortes de faim ; (c) pas de relève ligneuse.

## Méthode
- Mesures sur une copie de `d440888b` (hors dépôt), car une autre session travaille sur `sprint_brouette`.
- Monde `full`, seed 42, 10 ans, automate ON (profil LIBRE) puis OFF.

## Mesures
- **Eau, labo** (plot nu, météo réelle seed 42, sans plante) : humidité moyenne d'équilibre 2,21 en terre, 2,55 en argile,
  1,40 en sable [mémoire du sol et épaisseur nulles] ; jusqu'à 2,67 / 2,89 / 1,99 [mémoire et épaisseur au maximum].
  Seuils : excès 2,3, noyé 2,6. `tick_hydrology` n'a pas de capacité au champ (drainage 0,3 à 0,7 %/sem de `h`), et la
  « rétention » AJOUTE de l'eau au lieu de freiner la perte. Seules les plantes assèchent → boucle mort → sol gorgé → mort (à confirmer).
- **Lumière, labo** (bilan annuel net = 0) : violette 0,14, menthe 0,15, fraisier 0,18, sphaigne 0,20, rossolis 0,22, chêne 0,21,
  cerisier 0,32 [plante fondatrice du seed 42, sol frais, nutrition parfaite]. Le plancher `LIGHT_FLOOR` vaut 0,15.
- **An 1** (`full`) : sphaigne et rossolis posées à 0,15 de lumière, alors que ce sont des plantes de plein soleil → placement à revoir.
  Menthe étiquetée « froid » après 21 semaines limitées par l'ombre → `causes_bilan` nomme la dernière semaine, pas la cause.
- **Renouvellement de l'eau** (labo) : pluie 1,2/an pour une capacité de 3,0 [seed 42, structure 0,8], soit moins d'une demi-vidange
  par an ; un vrai limon normand renouvelle sa réserve utile plusieurs fois par an [ordre de grandeur, non sourcé]. Le sol
  garde donc sa dérive des années : une tuile se gorge, une autre se vide.
- **Seed 7** (ans 1-3, automate ON) : même monde, dérive INVERSE. Sécheresse : 41, 371, 335 morts en ans 1, 2, 3 [n=1 run], SO à 0,27-0,35 d'humidité.
  Le problème n'est donc pas « trop d'eau » mais un sol sans tampon, ni en haut ni en bas.
- **Ombre, communes aux deux seeds** : sphaigne et rossolis (an 1), menthe et violette (N, lumière 0,15) mortes en ans 1-2 [n=2 seeds].

### Runs de 10 ans (n=1 par ligne) — 48 vivaces et ligneux posés, 36 espèces
| Run | posés morts | espèces vivaces restantes | morts d'asphyxie |
|---|---|---|---|
| automate ON, seed 42 | 35 | 22 | 344 |
| automate OFF, seed 42 | 35 | 21 | 268 |
| automate ON, seed 7 | 38 | 19 | 54 |
| ON, seed 42, drainage gravitaire [contrefactuel, assèche aussi la mare] | 33 | 24 | 0 |

- **CAUSE PRINCIPALE = pas de relève.** Achillée, lavande, thym, violette, consoude, sphaigne : 0 levée en 10 ans [4 runs]. Les posées
  meurent de vieillesse (longévité fixe : achillée 6 ans, ortie 8, consoude et armoise 10) ou d'ombre, rien ne les remplace.
- **Pourquoi** (lu : `sim/engine/boucle.py` 11b → `mortalite._reproduction`) : UN tirage par AN (une semaine d'automne), au plus UNE recrue,
  probabilité `taux_graines × fecondation`. Descendants attendus par vie : lavande 0,71, thym 0,54, achillée 0,33, consoude 0,25,
  violette 0 [fécondation d'une seule année, seed 42, avant le filtre « plot libre et clair »]. Tous sous 1 → extinction certaine.
  Filtre en plus : tout plot touché par une racine est refusé (consoude, violette, myrtille, lierre : 0 plot libre) [seed 42, un automne].
- **Asphyxie = défaut réel mais secondaire** : le drainage l'annule et ne sauve que 2 posés [n=1 run]. Tue surtout lierre, cerisier, charme.
- Automate : pas d'effet sur le nombre d'espèces (22 contre 21) [n=1 run par côté].
- Tuile NO vidée de son eau, chêne mort de soif dans 3 runs sur 4 ; bambou à ~2 500 levées sur 10 ans [seed 42] : lien probable, NON isolé.
- Piège : « facteur dominant = froid » ne prouve rien (tout jardin est limité par le froid la moitié de l'année).

## Décisions arrêtées (Nico, 2026-12-22)
1. **Relève par de vraies graines** au sol, qui lèvent selon lumière et eau (chemin des fruitiers), + **multiplication végétative**
   des touffes (achillée, consoude…). Pas de simple relèvement des taux.
2. **Critère** : chaque vivace BIEN PLACÉE est encore présente à 10 ans, sur 3 seeds, sans jardinier. Une mal placée peut disparaître.
3. **Eau du sol = sprint SÉPARÉ, après** la relève (drainage gravitaire, sécheresse ; protéger la mare).

## Modèle pressenti (PAS validé par Nico)
- **Graines** : en automne (11b), une vivace non arbre, sans archétype, dépose des `grain_sauvage` (`fields/seedbank.py` : dormance jusqu'au
  printemps, péremption, plafond 3/plot) à ≤ `RESEED_RADIUS_CM`, nombre ∝ `taux_graines × fecondation`. La levée existe déjà
  (`succession._lever_grains_en_attente` : niche, tolérance d'ombre, pH, froid). Remplace la recrue directe de `_reproduction`.
- **Touffes** : `clonal_mode` (existe, `sim/clonal.py`) pour achillée, consoude, ortie, armoise, lierre, thym (marcottage), myrtille, sphaigne.
  Lavande : graines seules. Violette : fécondation 0 à l'ombre, alors que ses fleurs cléistogames grènent sans pollinisateur → plancher.
- **Mare** : aulnes (10,3) (10,7) et saule (8,2), couronnes de ~3 m, couvrent toute la mare (lumière 0,15) → arbres au nord, tourbe au sud.
- Risques : population et tick (LightField), envahissement (bambou déjà ~2 500 ramets en 10 ans [seed 42]), golden re-figé probable.

## Prototype (hors dépôt, scratchpad de session, perdable)
- `/tmp/claude-1000/s/329609108172/scratchpad/head/data/code` = moteur `d440888b`. `/tmp/claude-1000/s/329609108172/scratchpad/diag187.py` = sonde (args : `. on|off semaines sortie.pkl seed`),
  `/tmp/claude-1000/s/329609108172/scratchpad/proto.py` = même usage avec le modèle pressenti, `/tmp/claude-1000/s/329609108172/scratchpad/synth.py /tmp/claude-1000/s/329609108172/scratchpad <run>` et `recr.py` = lecture.
- Runs attendus dans `/tmp/claude-1000/s/329609108172/scratchpad/out/` : `p42`, `p7`, `p2026` (prototype, automate OFF, 10 ans), `ref42` (référence, même mesure CPU).

### Résultat du prototype : CRITÈRE NON TENU (automate OFF, 10 ans, n=1 run par seed)
| | réf. 42 | proto 42 | proto 7 | proto 2026 |
|---|---|---|---|---|
| espèces à la fin | 22 | 24 | 23 | 23 |
| plantes à la fin | 313 | 454 | 449 | 532 |
| dont ortie | 23 | 222 | 247 | 227 |
| achillée / consoude à la fin | 0 / 0 | 3 / 0 | 11 / 8 | 156 / 3 |
- CPU du run entier : 11,1 min contre 9,2 en seed 42, soit +21 % [n=1 par côté] : au-dessus du budget de +10 %.
- **Ortie envahissante** : c'est MON ajout du rhizome (rayon 50, intervalle 8) → le retirer ou le brider.
- **Lavande et thym : 0 à 1 levée malgré les graines semées** → la levée est bloquée. Suspect NON vérifié : `niche_index` multiplie par
  `disturbance` (sol non perturbé ≈ 0) ; sinon pH, froid, plafond 3 grains/plot, péremption 1 an.
- **Sphaigne et rossolis meurent aussi au soleil** (lumière 0,4-0,74, 7 à 13 semaines d'été, souvent sans facteur limitant) → l'ombre n'est PAS
  leur seule cause. À regarder : `f_nut` / fenêtre pH, herbivorie, bord noyé, chaleur, réserve de 4-5 semaines.
- Violette, menthe, framboisier, myrtille : toujours éteints ou presque, à l'ombre à 0,15-0,17 → placement.
- Donc : la relève manque bien, mais semer ne suffit pas ; il faut aussi que la graine LÈVE et que le plant soit à sa place.

### Causes trouvées ensuite (2026-12-22, seed 42)
- **Levée bloquée par la PLACE, pas par la perturbation** : `1 - root_density` (une racine sur un plot voisin suffit) vaut 0,04 autour de la
  lavande et du thym, 0,02 consoude, 0 myrtille ; perturbation 0,36-0,41 [moyenne s10-s36, n=1 seed]. → lire `couverture_sol` à la place.
- **Sphaigne et rossolis broutés** au soleil (feuillage 1,0 → 0,2-0,5 en ~8 semaines) : `appetence_feuille` jamais renseignée → −1,0 / −0,8.
  La sphaigne s'épuise encore : `photo_max` 2,0 (plante d'ombre) → 3,0 (défaut des vivaces).
- Prototype 2 = `/tmp/claude-1000/s/329609108172/scratchpad/proto2.py` : ces corrections, ortie sans rhizome, placements violette N(6,1), menthe N(8,15), consoude N(3,3),
  framboisier N(1,13), myrtille SO(7,0), thym S(10,13). Runs `q42`, `q7`, `q2026`, `ref42b` ; bilan `/tmp/claude-1000/s/329609108172/scratchpad/out/bilanq.txt`.

## Questions ouvertes
Critère tenu par le prototype 2 ? Coût perf ? Relève de la sphaigne ?

## §REPRISE
Lire `CLAUDE.md`, ce fichier, `DETTE.md` D187. Prochaine étape : lire `bilanq.txt` et les `q*.syn`, corriger au besoin,
puis présenter le modèle à Nico pour accord. Rien n'est figé, aucun kickoff.
