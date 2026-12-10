# Conception — fenêtre météo, girouette et anémomètre

> Figée le 2026-12-10 avec Nico (`/conception`). Sources : D146 (q)(x) (F5 du
> 2026-12-10), D54 (a) HUD diégétique. Sprint :
> `sprints/joueur/interface/sprint_fenetre_meteo_rose/`. Golden intact partout.

## 1. Constat (lu au code le 2026-12-10)

- **Encart ciel** = `world/SkyPanel.cs` (CanvasLayer, 2 libellés) + `world/SkyVignette.cs`
  (image 60×38 en pixel-art aplat, affichée ×4 Nearest, crans nébulosité / convergence,
  liseré rouge qui bat à l'approche d'un composé). **Toujours visible** : rien ne le gate.
  Jugé moche par Nico (F5 2026-12-10). Banc VM `-Z ciel` (`world/WorldView.BancCiel.cs`).
- **Vent côté vue** = `visuals/WindWave.cs`. `SetWind` applique la force du snapshot
  **d'un coup** (une valeur par semaine + 4 risées, `sim/wind.py wind_at`) → marche
  d'escalier toutes les 60 s. Si le vent **forcit**, toutes les plantes sont invalidées et
  recuites par la file (`BakeQueue`) ; une plante pas encore recuite est plafonnée à
  l'ancienne pose max (`PoseFor(..., maxPose)`). Deux suspects du « saute / reste figé »
  vu au F5 — **non mesurés**. Rien ne permet aujourd'hui de voir le vent.
- **Catalogue d'objets** = l'Atelier, `sim/outils.py OUTILS` (marqueur `posseder_*`,
  coût Vigueur, offre) ; le pont (`tools/simserver/voix.py cmd_atelier`) expose `possede`.
- **Courrier** = `sim/quetes.py` + `sim/quetes_corpus.py` : une lettre a un donneur, un
  texte, un déclencheur (`("palier", objet, seuil)` existe), une condition (un DÉSIR) et
  une récompense (`("technique", x, marqueur)` → `marquer_evenement`), versée par le driver
  `avancer_quetes` au `step_week`. **Pas de lettre sans désir, pas d'action dans une lettre.**
- **Maîtrise** : la clé du concept est `"météo"` (Nico dit « climat »). 0→1 =
  `maitrise.decouvrir` (observation) ; preuves au-delà. Lever une stagnation `froid`
  crédite `"météo"` (`CONCEPT_PAR_STAGNATION`) et **auto-découvre** le concept
  (`enregistrer_preuve`) : c'est une autre voie vers le palier 1, acceptée.
- **Maison** : la cheminée (`maison_cheminee`, `HouseNode.Splats.cs`, `PosCheminee`) et la
  porte (`maison_porte`, mur 2) existent déjà en splats.

## 2. Décisions (Nico, 2026-12-10)

| # | Décision |
|---|---|
| D1 | Encart au **grain du jardin à ×32** : pièces cuites en splats densité 8, affichées ×4 Nearest. Le gain vient du volume et de la lumière cuits, pas de la finesse. |
| D2 | La fenêtre météo se **débloque par un courrier** du vieux Gaston, qui arrive au **palier 1 du concept `météo`**. |
| D3 | Vent : **banc de mesure d'abord**, remèdes **sous portes chiffrées**. |
| D5 | Palier 1 `météo` = le **premier venu** de (A) et (B), §3.1. |
| D6 | L'Ancien = **le vieux Gaston** (donneur existant). |
| D7 | La lettre **invite à regarder le ciel** : un lien « regarder le ciel » dans la lettre ouvre la fenêtre aussitôt et clôt la lettre. |
| D8 | Instrument de direction = **girouette coq en métal sur la cheminée** (dans le paysage, pas un widget). |
| D9/D13 | **Anémomètre** au **palier 2 `météo`**, par une **2ᵉ lettre de Gaston** ; un lien dans la lettre le dresse **devant la porte**. |
| D10 | **Banc de test** de la chaîne entière (déblocages + arrivée des lettres). |
| D11 | Principe général : **tout élément débloqué se voit dans le jardin ou la maison**. |
| D12 | Outils incarnés (saisir / poser / ranger, usure) = **conception séparée, dette D149**. |
| D14 | Girouette = **Atelier** (Vigueur), offerte seulement une fois la fenêtre ouverte. |

Encart **réductible en languette** au bord droit (clic ↔ clic). Debug F5 : une op ouvre
fenêtre + girouette + anémomètre d'un coup.

## 3. Modèle

### 3.1 Palier 1 `météo` : « avoir observé la pluie et son effet »

Détection **au survol** (`cmd_observer`, hors tick → golden intact), état dans la tranche
joueur du `game_state` (opt-in : n'existe qu'après un premier survol pertinent).

- **Semaine pluvieuse** = semaine où le moteur fait tomber de la pluie (pluie ordinaire du
  « sol qui respire » D111 §1b **et** aléas `Pluie prolongée`/`Orage`) — lire la vraie
  fonction au code, ne pas réinventer.
- **(A) pendant, puis après** : un survol de plante pendant une semaine pluvieuse `w`, puis
  un survol de plante dans les semaines `w+1 … w+3` → `decouvrir(météo)`.
- **(B) avant / après** : un survol d'une plante portant le signe visible `secheresse`
  (la vue l'envoie déjà dans `signe`), puis une semaine pluvieuse, puis un survol de la
  **même plante** (même lieu) **sans** le signe → `decouvrir(météo)`.
- Premier venu gagne ; idempotent ; déterministe (aucun RNG, la pluie est une fonction pure
  de `(seed, semaine)`).

### 3.2 Les deux lettres de Gaston (lettres « sans désir »)

Nouveau genre de lettre : pas de condition à combler ; elle porte une **action** que le
joueur déclenche **depuis la lettre**. L'action pose un marqueur au ledger, clôt la lettre
(semaine de fin posée) et réévalue les portes — **immédiatement**, sans attendre le driver.

| Lettre | Déclencheur | Action (lien) | Marqueur posé |
|---|---|---|---|
| `lettre_ciel_gaston` | `("palier", "météo", 1)` | « regarder le ciel » | `fenetre_meteo` |
| `lettre_anemometre_gaston` | `("palier", "météo", 2)` | « dresser l'anémomètre » | `anemometre` |

Voix : celle de Gaston (bon sens pratique, conseils de vieux paysan). La 1ʳᵉ invite à
lever les yeux (« le ciel se lit comme une page »), la 2ᵉ offre un vieil anémomètre trouvé
au grenier. Elles comptent dans le plafond des lettres actives comme les autres.

### 3.3 Girouette (Atelier)

`OUTILS["girouette"]` : marqueur `posseder_girouette`, coût Vigueur modéré (placeholder),
**offerte seulement si** le marqueur `fenetre_meteo` est posé (porte d'offre neuve,
générique : `requiert`). Fiche `outil_corpus` (voix encyclopédie). Aucun geste ouvert.

### 3.4 Pont (lecture seule)

Le snapshot (bloc joueur) expose trois booléens : `fenetre_meteo`, `girouette`,
`anemometre` ; une commande d'action de lettre (ex. `lettre_action {id}`) ; une op debug
qui pose les trois marqueurs. Version du pont incrémentée.

### 3.5 Vue

- **Encart** : pièces splat (3-4 formes de nuages, astre + halo, bande de brume) composées
  à l'exécution selon nébulosité ; virage au plomb ∝ convergence (teinte / palette, pas
  recuisson) ; liseré qui bat conservé ; libellés conservés. **Masqué** tant que
  `fenetre_meteo` est faux. **Languette** : un clic replie l'encart contre le bord droit
  (petit onglet), un clic le rouvre ; état mémorisé pour la session.
- **Girouette** : coq posé au sommet de la souche de cheminée, visible dès que `girouette`
  est vrai. Cuit en 16 lacets × 4 vues. Il **tourne vers la direction du vent** (lue dans
  `WindWave`, la même que les plantes) avec une **inertie** (lissage exponentiel de
  l'angle, jamais de saut) ; il **frémit** (petite oscillation déterministe) ∝ force et
  à chaque risée.
- **Anémomètre** : mât à coupelles devant la porte, visible dès que `anemometre` est vrai.
  Les coupelles tournent à une vitesse ∝ force effective (force × risée courante) —
  quelques poses de rotation cuites, cadence ∝ force. Zéro chiffre (philo #5).
- **Liens dans les lettres** : le panneau courrier affiche le lien d'action d'une lettre
  sans désir ; clic → commande pont → fenêtre / anémomètre apparaissent sans attendre.
- **Atelier** : la girouette apparaît dans l'offre une fois la fenêtre ouverte.

### 3.6 Vent : mesure puis remèdes

Banc VM (Godot headless) qui fait varier la force (rampe forcit puis faiblit, et une marche
type changement de semaine) et mesure, sur les plantes visibles :
- **saut** = |Δ pose| > 1 entre deux images consécutives (hors front d'onde normal) ;
- **figée** = plante dont la pose demandée par l'onde dépasse la pose max de son atlas
  courant (en attente de recuisson), et la durée de rattrapage.
Portes : remède « lissage de la force » si sauts au changement de semaine ; remède
« pose atteignable pendant recuisson » si plantes figées > seuil. Les seuils sont posés
au ① sur la mesure, puis appliqués au ②.

## 4. Philo de design

- #1/#2 : aucun effet sur le vivant ; ce sont des instruments d'observation.
- #3 : détection pure (survol + pluie déterministe), oscillations par hash/temps cumulé.
- #5 : aucun chiffre ; la girouette et les coupelles sont des signaux d'état.
- #6 : on mérite la fenêtre en observant la pluie ; Gaston invite, il n'ordonne pas.

## 5. Coût

Tick : nul (tout est hors tick ou opt-in joueur). Vue : un coq + un mât, quelques
poses ; encart recomposé au cran. Cuisson VM : ~6 pièces ciel + coq (16 × 4) +
anémomètre (quelques poses × 4).

## 6. Hors périmètre

- D149 outils incarnés et usure (D11 étendu).
- Le reste de D54 (a) (autres éléments du HUD diégétique).

## 7. Retours F5 (D150 b, c) — beau temps et anémomètre sur le toit (Nico, 2026-12-10)

Sprint `sprints/joueur/interface/sprint_beau_temps_toit/`, vue pure, golden `bce813af…` intact.

- **Constat** : le moteur dit « Beau temps » à nébulosité ≈ 0,05-0,10, soit 131/208 et 142/208 semaines
  sous 0,18 [n=2 seeds × 4 ans]. L'encart y montrait 1-2 nuages et aucun soleil (astre réservé au soleil
  voilé 0,18-0,72 ; `n = round(1 + 7·charge)` ≥ 1).
- **Beau temps** (charge = neb + ½·conv < 0,18) : **zéro nuage**, ciel bleu, **gros soleil plein sans halo**
  = pièce neuve `ciel_soleil` (disque ~16 px d'art). Dès que la convergence monte, la charge dépasse le seuil
  et les nuages reviennent : le préavis du composé reste lisible. Le soleil plein tient tant que neb < 0,18.
- **Soleil voilé** (0,18-0,72) inchangé : astre 10 px + halo (voile de cirrostratus, signe de pluie proche).
  Les deux soleils se distinguent à l'œil : gros et net = beau, petit et cerclé = ça va tourner.
- **Anémomètre** : sur le faîtage, au bout opposé à la cheminée (~75 % du faîte depuis `apexA`, la souche est
  à 30 %), enfant de la maison comme le coq → peint par-dessus le toit, visible aux 4 orientations ; risée lue
  au centre de la maison (comme le coq). Remplace la pose devant la porte (§3.5).
