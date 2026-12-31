# Conception — l'Atelier bâti, l'appentis, l'inventaire et l'eau de l'arrosoir (D153)

> Conception **FIGÉE le 2026-12-16** (`/conception`, dialogue Nico, lots 1-3).
> Sources : **D153** (l'Atelier devient un bâtiment du jardin), **retour F5 de D149**
> (l'outil saisi doit rester dans l'inventaire), reliquats D149 (broyeur « en main »,
> écorce/fleurs/samares du frêne), BACKLOG `outils_atelier` (brouette, vannerie, pergola).
> Socle : `docs/joueur/outils/conception_outils_incarnes.md` (D149, outils-objets,
> usure par pièce, appentis à bois tracé, catalogue + boîte aux lettres).
> Exécution : **9 petits sprints en séquence** sous `sprints/joueur/outils/` (§9).

## 1. L'idée en une phrase

**Tout ce qui sert au jardin existe dans le jardin** : les outils se portent sur soi,
le bois s'empile dans un appentis visible adossé à la maison, l'Atelier est un vrai
bâtiment que le joueur **place lui-même** — et ce choix de place a des conséquences
écologiques (ombre, mur chaud, abri, égout du toit, nichoirs) ; l'eau de l'arrosoir
devient une ressource qu'on va chercher (puits, rivière, tonne qui récolte le toit).

Philo : #1/#2 (le bâtiment agit par le **milieu**, jamais de bonus direct), #5 (tout se
lit à l'œil, aucun chiffre), #6 (la décision de placement s'apprend par ses
conséquences), #7 (positions tirées du seed).

## 2. L'inventaire (retour F5 de D149) — sprint ①

**Constat Nico** : « saisir un objet c'est bien mais il faudrait qu'il reste dans
l'inventaire après. C'est chiant qu'il soit remis par terre et pas très ergonomique de
le cliquer puis d'avoir l'effet. »

- **I1 Nouveau lieu `porte`** (sur soi) à côté de `jardin` / `atelier` / `boite`. Un outil
  `porte` rend ses gestes **armables directement depuis la palette** : armer le geste =
  l'outil passe « en main » parmi les portés, sans clic sur l'objet au sol.
- **I2 Capacité bornée** : `CAPACITE_BASE` = 2 outils portés (main + ceinture), +1 avec un
  **panier** (déjà construit à l'Atelier, D149 ③), +10 avec la **brouette** (sprint ④ ; 3 jusqu'au 2026-12-31, « une brouette a dix places », Nico).
  Plein → ramasser un outil de plus est refusé sans Vigueur, message « les mains
  pleines » ; le joueur choisit quoi poser.
- **I3 Plus aucun reposé automatique.** Changer de geste ne repose plus rien. **Poser**
  devient un geste volontaire (l'outil retombe au point cliqué, `jardin`) ; **ranger**
  le met à l'abri (appentis, puis Atelier).
- **I4 Usure** : porté = usure **à l'effort seulement** (lame, manche) ; la rouille et la
  pourriture ne touchent que l'outil **laissé** au jardin. `porte` rejoint les abris de
  `outils_usure.ABRIS` pour le volet « dehors ».
- **I5 Objets de pose** (pots, tuteurs, voile, composteur) et girouette : inchangés (pas
  portés, `en_main` False).

## 3. L'appentis visible, coin de départ — sprint ②

- **AP1** L'appentis est un **objet du monde**, adossé à un pignon de la maison (côté tiré
  au hash du seed), **pris sur l'emprise de la maison** (8×8 m) : il ne consomme aucun
  plot du jardin et n'ajoute aucun obstacle de lumière/vent (il est dans le volume de la
  maison ; la vue le dessine en appentis bas sous un toit à un pan).
- **AP2 C'est le « coin modeste » de départ** : jusqu'à la construction de l'Atelier, les
  outils se **rangent à l'appentis** (abri) et le bois y est stocké. Le lieu abstrait
  `atelier` des outils devient `appentis` tant qu'aucun Atelier n'est bâti.
- **AP3 Ce qu'on fait à l'appentis** : ranger, **affûter** (une pierre suffit). On n'y
  **construit rien** : emmancher, tuteurs, panier, brouette, pergola, vannerie demandent
  l'Atelier. *Conséquence voulue* : le premier manche cassé immobilise l'outil → c'est le
  moment où Gaston écrit (§4). Les tuteurs et le panier, constructibles à l'Atelier
  abstrait depuis D149, attendent l'Atelier bâti (choix de conception, à réviser au F5).
- **AP4 Lisible** : le **tas de bois** grandit avec le stock (fagots, bois mêlé, osier),
  les outils rangés pendent au mur de l'appentis.

## 4. La lettre de Gaston et l'Atelier bâti — sprint ③

- **G1 Déclencheur** (neuf, `sim/quetes._declencheur_satisfait`) : un **manche cassé**
  OU une **lame affûtée** au moins une fois, ET un usage cumulé des outils ≥ `USAGE_MIN`
  gestes (placeholder 30). Lu sur l'état des outils (D149 ②), zéro RNG.
- **G2 Désir** : du bois précis rangé à l'appentis — `N_PERCHES` (placeholder 6) fagots
  **droits** et **secs** de diamètre ≥ 4 cm (charpente). Gaston ne nomme pas le geste
  (philo #6) : « des perches bien droites, qui ont séché un été ».
- **G3 Récompense** : il **vient aider** (patron des voisins qui « viennent, montrent » —
  hors écran, aucun PNJ affiché) → marqueur `atelier_permis` → le geste **`poser_atelier`**
  apparaît.
- **G4 Pose** : emprise **unique ~300×200 cm** (6×4 plots), **orientation au choix** (4
  rotations ; la façade longue porte la porte et l'avant-toit). Refusé sur un ligneux,
  une structure, une mare, hors du jardin ; les **herbacées sous l'emprise sont arrachées**
  (litière) — le joueur a vu ce qu'il sacrifiait. Coût : les perches du désir + Vigueur
  (placeholder 40), payés en entier ou refus.
- **G5 Chantier** : `SEMAINES_CHANTIER` = 3 (placeholder) — l'emprise est occupée dès la pose
  (chantier visible : charpente qui monte) ; l'Atelier devient fonctionnel à la fin.
- **G6 Démontable / déplaçable** : `demonter_atelier` rend `PART_BOIS_RECUP` = 50 % du bois
  en bois mêlé à l'appentis, libère les plots (sol tassé : `structure_sol` dégradée sous
  l'ancienne emprise — mémoire du sol, philo #4). Un seul Atelier à la fois.
- **G7 L'Atelier remplace l'appentis comme abri principal** des outils (on peut toujours
  ranger à l'appentis) et devient **le seul lieu où l'on construit**.

### 4.1 Ce que fait le bâtiment au milieu (B2) — sprint ③ tronçon ②

Aucun bonus : le bâtiment est un **obstacle physique** et chaque effet passe par un champ
existant.

| Effet | Mécanique (réutilisée) |
|---|---|
| **Ombre** | occulteur opaque (format `(x0,y0,x1,y1,h,opacité)` déjà balayé par `light.compute` pour la ceinture) ; hauteur ~250 cm au faîtage |
| **Mur chaud** | bonus d'albédo de façade (`light._wall_albedo_bonus`, effet espalier de la maison), bois → albédo plus faible que le calcaire |
| **Abri du vent** | obstacle `abri` (5-uplet `(cx,cy,h,r,porosité)`), porosité 0 |
| **Égout du toit** | les semaines de pluie, l'eau du toit tombe en ligne au pied de la façade d'avant-toit : apport d'humidité sur les plots de la gouttière ; **sous l'emprise : plus de pluie** (sol couvert) |
| **Nichoirs** | bûches percées sous l'avant-toit → habitat de l'**osmie** (abeille solitaire, déjà au registre faune) sur les plots voisins |

Plots sous l'emprise : **non plantables, non simulés pour la flore** (aucune germination,
pluie nulle) mais le sol garde sa mémoire. Perf : géométrie statique → les caches de
lumière (`geom_key`) et d'abri restent HIT ; coût ≈ 0 au tick hors semaine de pose
[estimation, non mesuré].

## 5. La brouette — sprint ④

- Construite à l'Atelier : fagots (caisse + brancards) + Vigueur ; roue en bois (rien à
  commander). Objet du monde (`jardin` / `atelier` / suit le joueur ? → **elle se pose**
  comme un outil, elle ne se « porte » pas).
- **Capacité** : tant que la brouette est **au jardin près du joueur** (dans la même tuile
  que le dernier geste) ou en main, la capacité d'inventaire est +3.
- **Reliquat D149 broyeur** : le broyeur ne se tient plus « en main » : il est **poussé**,
  donc il occupe 2 places d'inventaire et n'est transportable que si la brouette est
  possédée — sinon il reste où il est et l'on va s'en servir sur place.
- **Transport** : la brouette double le glanage de bois/litière par geste (comme le panier
  pour le bois mort, mais pour la masse : `BRASSEE_BOIS` ×2 cumulable).

## 6. L'eau de l'arrosoir — sprint ⑤

**Constat au code** : `arroser` (`sim/actions/gestes.py`) a de l'eau **illimitée** (seule la
Vigueur paie). Avec la tonne, l'eau devient une ressource.

- **E1 Contenance** : l'arrosoir porte `CONTENANCE` = 4 doses (`DOSE_MM`). Arroser à
  vide est refusé sans Vigueur (« l'arrosoir est vide »). Arrosoir rouillé percé (D149 ②
  `facteur_eau`) : il **fuit**, perd une dose par semaine en plus de livrer moins.
- **E2 Geste `remplir`** à une source, l'arrosoir en main :
  - **puits** (objet NEUF au jardin, près de la maison, position au hash du seed) :
    illimité, coût Vigueur **modéré** (on tire au seau) ;
  - **rivière** (si la ceinture a un secteur `riviere`) : illimité, coût **plus élevé**
    (aller jusqu'à la lisière) ; impossible quand la rivière est gelée ;
  - **tonne** (sprint ⑥) : coût **faible**, limité à son contenu.
- **E3 Automate et bancs** : hors mondes de jeu (`full`/`propre`), arrosoir illimité comme
  avant (opt-in). L'automate remplit au puits quand l'arrosoir est vide.

## 7. La tonne à eau — sprint ⑥

- **T1** Commandée au **catalogue** (tonnelier : on ne la fabrique pas). Posée **contre un
  bâtiment** (maison, appentis ou Atelier), côté gouttière ; plusieurs tonnes possibles.
- **T2 Remplissage** : chaque semaine, `(BASE_RAIN + PLUIE_APPORT[événement]) × surface du
  pan de toit collecté × K_TONNE`, borné à la contenance (~200 L, placeholder). Pas de
  pluie en sécheresse → la tonne se vide quand on en a le plus besoin : le stockage
  (plusieurs tonnes, paillage anticipé) se mérite.
- **T3 Moustiques** : une tonne **ouverte** est de l'eau stagnante → elle s'ajoute à la
  ressource du moustique (`_eau_stagnante_grid`, catégorie `aquatique`) sur son plot. Un
  **couvercle** (construit à l'Atelier, planches) l'en prive. Pas de malus direct : c'est
  la population qui répond.
- **T4 Gel** : semaine de gel (T air < 0 °C) avec une tonne **pleine à plus de 80 %** →
  le cerclage saute, la tonne **fuit** (contenance divisée par 2) jusqu'à réparation à
  l'Atelier. Le geste de préparation = **vider** la tonne avant l'hiver (philo météo :
  préparation en planification).
- **T5 Remplir l'arrosoir** à la tonne (E2), coût faible.

## 8. Pergola construite, vannerie, frêne — sprints ⑦⑧⑨

- **Pergola (⑦)** : elle existe déjà comme support de grimpe (`poser_pergola`, gate
  `palissage` palier 1, Vigueur seule). Elle devient **construite à l'Atelier** avec des
  perches (bois tracé) + Vigueur, et devient **occulteuse** : ombre **partielle**
  proportionnelle à la couverture de ses grimpantes (ombre estivale, lumière d'hiver si
  la grimpante est caduque). Le TODO « pergola occulteuse » de `world/support.py` est levé.
- **Vannerie complète (⑧)** — la vannerie (technique `vannerie`, lettre de Gaston, panier)
  s'étend à deux objets de milieu, en osier/brins de saule de l'appentis :
  - **plessis** : bordure tressée basse (~40 cm), posée en ligne le long d'un bord de plot :
    obstacle de vent **poreux** (porosité 0,5) + retient la litière (habitat carabe /
    cloporte au pied) ; pourrit en 3-5 ans (bois dehors, D149 ②) ;
  - **hotte** : se porte (1 place d'inventaire), double la brassée de glanage (bois,
    feuilles) — l'alternative légère à la brouette.
- **Frêne (⑨, reliquats D149 ⑥)** : écorce gris clair lisse → crevassée en losanges,
  fleurs nues anémophiles avant les feuilles, grappes de samares. Pure vue.

## 9. Découpage — 9 sprints, à orchestrer en séquence

| # | Sprint (`sprints/joueur/outils/`) | Tronçons | Golden |
|---|---|---|---|
| ① | `sprint_inventaire_outils` | ① moteur+pont · ② vue | intact |
| ② | `sprint_appentis_visible` | ① moteur+pont · ② vue (splats) | intact |
| ③ | `sprint_atelier_batiment` | ① lettre+pose+chantier+démonter · ② effets de milieu · ③ vue | intact |
| ④ | `sprint_brouette` | ① moteur+pont · ② vue | intact |
| ⑤ | `sprint_eau_arrosoir` | ① moteur+pont (contenance, puits, rivière) · ② vue | intact |
| ⑥ | `sprint_tonne_eau` | ① moteur+pont · ② vue | intact |
| ⑦ | `sprint_pergola_construite` | ① moteur+pont · ② vue | intact |
| ⑧ | `sprint_vannerie` | ① moteur+pont · ② vue | intact |
| ⑨ | `sprint_reliquats_frene` | ① vue | intact |

**Golden intact partout** : tout l'état neuf est **opt-in** (`full`/`propre`, posé par le
pont à l'init comme la ceinture, `tools/simserver/commands.py` ~l. 222) ; le golden
(`tests/test_golden.py`) construit ses tuiles sans joueur ni structure → no-op.

Pont : un bump de `ENGINE_VERSION` par sprint qui touche le protocole (0.6.35 au
2026-12-16).

## 10. Hors périmètre (dette)

- **Hirondelle** (nid sous l'avant-toit de l'Atelier) : espèce de faune NEUVE avec ses 5
  voix → dette à part (les nichoirs du ③ servent l'osmie, déjà présente).
- Fruits/légumes à l'appentis → D137. Fenêtre de plantation → D152. Topologie → D158.

## 11. Placeholders de calibrage F5

Capacité 2 (+1 panier, +10 brouette) ; `USAGE_MIN` 30 ; `N_PERCHES` 6 ; coût Atelier 40 ;
chantier 3 semaines ; récupération 50 % ; arrosoir 4 doses ; tonne 200 L, seuil de gel
80 % ; plessis porosité 0,5. Tous à juger au F5.
