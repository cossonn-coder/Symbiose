# Conception — Outils incarnés, usure, appentis et boîte aux lettres (SYMBIOSE)

> **Document de conception FIGÉ le 2026-12-11** (`/conception`, dette **D149**).
> Sprint : `sprints/joueur/outils/sprint_outils_incarnes/` (7 tronçons, kickoffs `01`→`07`).
> Carnet de décisions (D1 à D17, rationale) : `00_etat.md` du sprint.
> Prolonge D11 de `docs/joueur/interface/conception_fenetre_meteo_rose.md` : **tout ce qui est
> débloqué se voit dans le jardin ou la maison**. Remplace, pour les outils, la porte « Vigueur
> seule à l'Atelier » de `conception_acquisition_outils.md` §B (le gradient de gestes §A reste valable).
> Hors périmètre : **D152** fenêtre de plantation ; **D153** l'Atelier comme bâtiment à construire ;
> D137 fruits récoltés (ils rejoindront l'appentis) ; vannerie complète, brouette, pergola
> (`outils_atelier`, BACKLOG).

---

## 1. Principes (philo)

- **#1 — l'usure de la solution facile** : aucun outil au départ. On jardine d'abord à mains nues,
  puis on trouve, commande ou construit ses outils, et on les entretient.
- **#2 — jamais de malus direct sur les plantes** : l'usure pèse sur le **jardinier**
  (davantage de Vigueur pour un geste) ou sur le **flux** livré par l'outil (un arrosoir percé
  livre moins d'eau). Elle ne touche jamais une plante directement.
- **#3 — déterminisme** : l'usure est un état continu, la casse arrive au seuil. Pas de RNG.
  Les outils de départ sont placés par hash du seed.
- **#5 — on voit l'état, sans chiffre** : manche cassé, lame émoussée et rouille se lisent sur
  l'objet et sur son icône.
- **#6 — apprentissage diffus** : ranger, affûter, faire sécher le bois avant d'y tailler un manche…
  rien n'est imposé, l'outil répond.
- **« Tout coexiste »** : un rejet de noisetier recépé devient un manche, et l'outil réparé taille
  à son tour le noisetier. Le bois gardé pour l'Atelier manque au sol et à ses champignons.

## 2. L'outil est un objet

### 2.1 Mains nues et outils
Les **gestes de base** (`deblocage.GESTES_BASE`) deviennent ceux d'une personne **à mains nues,
sans savoir maraîcher** : `planter` (la graine enfoncée du doigt ; sera revu en D152), `recolter`,
`manger`, `ecraser`, `deraciner`, `pincer`, `arracher`, `glaner`, `favoriser_auxiliaire`.

Tout geste qui demande un outil (§2.2) exige **l'outil EN MAIN** au moment du geste, **en plus**
de la chaîne de savoir existante (`GESTE_UNLOCK`, `PORTES_TECHNIQUE`, lettres). Exemple : la greffe
demande le greffoir en main **et** la lettre d'Augustin. Sans l'outil en main, ou avec un outil
inutilisable, le geste est **refusé sans dépenser de Vigueur**.

### 2.2 Registre et provenance
Le registre `OUTILS` (`sim/outils.py`) est étendu : pour chaque outil, ses **gestes servis**, ses
**pièces** (§3) et sa **provenance**.

| Provenance | Outils | Gestes servis (indicatif, à vérifier au code) |
|---|---|---|
| **Rangé à l'abri** au départ (Nico, 2026-12-30 ; avant : trouvé au jardin) | arrosoir, sécateur, bêche | `arroser` · `couper`/`tailler`/`bouturer` · `becher`/`creuser`/`drainer` |
| **Commandé au catalogue** (§5) | grelinette, hache, serpe, pioche, broyeur, greffoir, voile, pots, composteur, girouette | `grelinette` · `abattre` · `receper` · `entailler` · `broyer` · `greffer` · … |
| **Construit à l'Atelier** (§4.3) | panier d'osier, tuteurs, manche de rechange | `glaner` (le panier en porte davantage) · `poser_tuteur` · réparation |

- Les **objets de pose** (voile, pots, tuteurs, composteur) ne s'usent pas dans ce sprint : ils se
  consomment ou se posent, comme aujourd'hui. Seuls les **outils à main** ont des pièces.
- La **girouette** reste un instrument fixe : commandée, livrée, posée sur la cheminée. Elle n'est
  pas tenue en main.
- **Compatibilité du savoir** : posséder un outil pose toujours son marqueur `posseder_*`, de sorte
  que la chaîne de déblocage existante reste intacte. Ce qui change, c'est la manière dont on
  l'obtient (trouvé, commandé ou construit, au lieu d'acheté à l'Atelier) et l'exigence de
  l'avoir en main pour agir.

### 2.3 Où est l'outil
Chaque outil possédé a un **lieu** :
- `jardin` : position continue `(x_cm, y_cm)` ;
- `atelier` : rangé, à l'abri ;
- `main` : tenu ; on n'en tient qu'un à la fois ;
- `boite` : colis livré, pas encore pris.

L'état est persistant dans le save (JSON lisible), sous la couche joueur.

- **Outils de départ** : ⚠️ depuis le 2026-12-31 (D149), rangés à l'abri de jardin à l'ouverture.
  Ce qui suit ne vaut plus que pour un monde sans abri (tests) :
  arrosoir, sécateur et bêche sont posés au jardin, à quelques mètres de la
  maison, à des positions tirées d'un hash du seed (philo #7). Ils sont trouvables vite et jamais
  sous l'emprise de la maison.
- **Saisir** :
  - un clic sur l'objet au jardin le met en main ;
  - un outil rangé à l'Atelier se saisit depuis la palette en un clic ;
  - un outil laissé au jardin apparaît **grisé « au jardin »** dans la palette : il faut aller le
    cliquer.
  - Saisir ne coûte pas de Vigueur.
- **Reposer** : armer un geste qui demande un autre outil (ou les mains) **repose l'outil tenu au
  point du dernier clic** de son geste.
- **Ranger** : geste explicite (ou clic sur l'Atelier, outil en main) qui le met à l'abri.
  Coût FAIBLE.

## 3. Usure par pièce

Trois pièces, chacune un état continu dans `[0, 1]` (1 = neuve) :

| Pièce | Use par | Effet | Remise en état |
|---|---|---|---|
| **Lame** (sécateur, serpe, hache, greffoir, bêche) | chaque geste (∝ dureté du travail : bois épais > tige tendre) ; la rouille l'accélère | **le geste coûte plus de Vigueur** : `×(1 + k·(1 − tranchant))` | **affûter** (geste à l'Atelier, coût FAIBLE) |
| **Manche** (bois) | chaque geste (∝ effort, ÷ résistance aux chocs du bois) ; dehors, **pourrit** à l'humidité du plot (÷ tenue dehors du bois) | à 0 = **cassé** : outil inutilisable ; un manche lourd (densité) ajoute un peu de Vigueur par geste | **remplacer le manche** à l'Atelier avec un lot de bois de l'appentis (§4) |
| **Métal** (arrosoir, lames) | dehors, **rouille** à l'humidité du plot | arrosoir : **percé**, livre moins d'eau au geste (le reste est perdu) ; lame : s'émousse plus vite | pas de réparation dans ce sprint ; un arrosoir très percé se remplace en commandant |

- **Rangé à l'Atelier = à l'abri** : ni pourriture ni rouille. Tenu en main ou posé au jardin =
  exposé.
- L'usure hebdomadaire (pourriture, rouille) est calculée **une fois par semaine**, dans la couche
  joueur (le même endroit que la régénération de la Vigueur, gardé par la présence d'un joueur).
  L'usure au geste est calculée au geste.
- **Un manche neuf en bois VERT** (§4.1) s'use plus vite (il se fend en séchant).
- Tous les coefficients sont des **placeholders de calibrage F5**, chiffrés par le kickoff ②
  (ordre de grandeur visé : un sécateur rangé tient une saison ; laissé dehors tout l'hiver, il
  rouille nettement).

## 4. Appentis, bois et Atelier

### 4.1 Le bois tracé
- Réglage **« laisser le bois / garder le bois »** sur les gestes qui coupent du bois (`tailler`,
  `couper`, `receper`, `abattre` ; liste à vérifier au code). Par défaut on le laisse : comportement
  actuel, golden intact.
- **Gardé** : les segments retirés partent à l'appentis en **fagot**, au lieu de tomber en litière
  (même masse, qui n'est plus déposée). Un fagot porte :
  - `espece` ;
  - `diam_cm` (pondéré) ;
  - `longueur_cm` (le plus long brin) ;
  - `droit` (rejet de recépage = droit ; branche de taille = tordue) ;
  - `sec` (0 = vert → 1 = sec, monte chaque semaine à l'appentis ; ~8 semaines, placeholder) ;
  - `masse`.
- **Glaner le bois mort** au sol prend de la litière `bois` du plot et donne du **« bois mêlé »** :
  espèce inconnue, déjà sec, mais **vieilli** (solidité réduite selon l'âge de la parcelle). Il est
  retiré de la litière via `retirer_litiere`.
- **Osier** = fagot de saule fin (diamètre ≤ ~1,5 cm, placeholder).

### 4.2 Qualités par espèce (table data-driven)
Valeurs réelles simplifiées, normalisées `[0, 1]` :
- **densité** : poids du manche ;
- **chocs** : résistance aux chocs ;
- **dehors** : tenue à l'humidité ;
- **souplesse** : vannerie et tuteurs.

Ordres de grandeur :
- frêne (manche par excellence) et charme : très résistants aux chocs ;
- chêne : dense et durable dehors ;
- noisetier et saule : souples (tuteurs, osier) ;
- hêtre et bouleau : pourrissent vite dehors ;
- sapin et figuier : tendres et cassants.

Les ligneux du catalogue sont figuier, pommier, cerisier, noyer, chêne, hêtre, bouleau, charme,
noisetier, sapin, aulne, saule, **frêne** (ajouté §6). Toute espèce ligneuse sans entrée prend un
défaut moyen.

### 4.3 L'Atelier construit
L'onglet Atelier **ne vend plus** d'outils : il **construit** à partir de l'appentis, contre
Vigueur.

| Recette | Matière | Savoir |
|---|---|---|
| **Manche de rechange** (remplace un manche cassé ou usé) | 1 fagot droit, diamètre 2,5-4 cm, longueur ≥ 80 cm ; ses qualités deviennent celles du manche | aucun |
| **Panier d'osier** | osier (masse placeholder) | **vannerie**, apprise par une lettre de Gaston |
| **Tuteurs** | fagots droits fins | aucun (porte `palissage` inchangée) |

- Les gestes **affûter** et **ranger** vivent aussi à l'Atelier.
- La lettre de vannerie suit la grammaire existante des lettres
  (`("technique", objet, marqueur)`). Déclencheur indicatif : du saule fin gardé à l'appentis.

### 4.4 L'appentis
Nouvel onglet du `ConsultationPanel` qui liste :
- les fagots (espèce, grosseur, droit ou tordu, vert ou sec — **en mots**, pas de chiffres) ;
- le bois mêlé ;
- l'osier ;
- les feuilles (`mulch_stock` existant, simplement affiché).

Les fruits et légumes y viendront avec D137.

## 5. Catalogue, colis, boîte aux lettres

- **Commander** se fait au **catalogue**, c'est-à-dire le **magazine existant étendu aux objets** :
  même commande, Vigueur comme monnaie, coûts repris d'`OUTILS` (placeholders). La girouette garde
  sa condition `requiert` (fenêtre météo ouverte).
- **Livraison** : le colis arrive **la semaine suivante** à la **boîte aux lettres** (lieu `boite`).
  - Un clic sur la boîte prend le colis : l'outil passe en main.
  - Un clic sur la boîte ouvre aussi le Courrier.
- **Boîte aux lettres** :
  - posée **en lisière**, devant la maison, au bout d'un **petit chemin carrosable en terre** qui
    traverse la ceinture ;
  - le côté est fixé par le seed ;
  - **chemin non simulé** : aucune incidence sur la lumière, le vent ou la périphérie, comme les
    allées de pierre entre les tuiles ;
  - son **drapeau se lève** quand une lettre ou un colis attend.
  - La boîte existe dès le départ, puisque les lettres arrivent dès le départ.

## 6. Le frêne

*Fraxinus excelsior*, Oleaceae. Il entre au catalogue (règle « le catalogue grandit avec les
idées ») comme ligneux de lisière et de haie, **avec ses 5 voix** (règle « toute plante ajoutée =
toutes ses voix », `docs/narration/voix/conception_voix_narratives.md`) :
- encyclopédie (3 niveaux) ;
- carnet (`CONCEPT_DE`) ;
- page secrète (le frêne des manches et des charrons) ;
- rattachement au magazine ;
- marqueurs de cycle de vie.

Il entre aussi dans le **monde full** (au moins un sujet mature, règle 2026-11-18).

## 7. Pont et vue

- **Pont** (version à monter de manière monotone ; la version cible se lit dans
  `tools/simserver/version.py`) :
  - bloc `player.outils` (id, lieu, position, pièces, **état lisible** : neuf / émoussé / rouillé /
    manche cassé / sans manche) ;
  - `player.appentis` ;
  - `player.boite` (drapeau, colis) ;
  - commandes `saisir_outil`, `reposer_outil`, `ranger_outil`, `affuter`, `remplacer_manche`,
    `construire`, `commander_objet`, `prendre_colis` (noms indicatifs) ;
  - réglage `garder_bois` sur les gestes qui coupent.
- **Rendu** :
  - **icônes** en grilles faites main (pas de splats, décision icônes du 2026-12-03), avec variantes
    manche entier / sans manche / manche cassé, lame nette / émoussée, et teinte rouille ;
  - **objets au jardin** en splats cuits **par pièce** (lame ou tête, manche, manche cassé ;
    4 vues, couchés au sol), composés à l'affichage ; rouille = teinte de base, sans recuisson ;
  - boîte aux lettres (drapeau bas/levé) et colis en splats ;
  - chemin de terre peint dans la lisière (`WorldView.Peripherie.cs`).

## 8. Coût perf et golden

- **Moteur** : une dizaine d'outils et quelques fagots, mis à jour une fois par semaine →
  négligeable (≪ 1 % du tick).
- **Vue** : quelques objets de plus → négligeable.
- **Coût réel** : la cuisson splats du ⑥ (temps CPU unique). À titre de repère, le coq de la
  girouette a pris ~20 min [VM, n=1].
- **Golden** : tout le sprint est de la couche joueur (le golden tourne sans joueur) → **intact**,
  **sauf ⑤** : ajouter le frêne au catalogue peut faire bouger la succession du smoke test. Le
  re-figeage est **prévu et annoncé** s'il a lieu, avec une dérive expliquée (une espèce de plus
  dans `niche_index`). Si le hash ne bouge pas, tant mieux.

## 9. Tronçons

1. **Objets-outils** (moteur + pont) : registre étendu, lieux, outils de départ, saisir / reposer /
   ranger, gate « en main », `GESTES_BASE` à mains nues ; automate, bancs et tests adaptés.
2. **Usure par pièce + affûter** (moteur + pont).
3. **Appentis + bois tracé + Atelier construire + lettre de vannerie** (moteur + pont).
4. **Catalogue d'objets + colis + boîte aux lettres** (moteur + pont).
5. **Frêne + 5 voix + monde full** (moteur ; golden re-figé possible, annoncé).
6. **Cuisson** : pièces d'outils, boîte, colis, frêne si besoin + icônes en grilles à variantes.
7. **Vue Godot** : objets au jardin, saisie, palette, onglets Appentis / Atelier / catalogue,
   boîte + chemin, banc de capture, §F5.
