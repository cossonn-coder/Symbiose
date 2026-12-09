# Conception — CUISSON CADRÉE des grandes plantes (D146 t)

> Figée le 2026-12-09 (`/conception`, accord de Nico). Sprint :
> `sprints/rendu/splatting/sprint_cuisson_cadree/` (4 tronçons). Pure vue C# + outillage de mesure :
> `data/code/` jamais touché, golden `bce813af…` hors sujet.

## 1. Le problème, tel qu'il est vraiment

D146 (t) disait : « à ×16/×32 une grande plante est cuite ENTIÈRE alors que l'écran n'en montre qu'un
morceau » (×16 au PC : 3 plantes cuites, 98 % hors écran ; VM densité 8 : 264 Mo de plantes, 95 % hors écran).

Lecture du code et du rapport C du PC (2026-12-09) :

- **La mémoire n'est plus un symptôme au PC** : ×16 = 189 Mo pour un seuil de 600, 0 repli, pas de crash sur
  la HD 4600. Le symptôme restant est la **fluidité** : p95 ~92 ms par fenêtre ~1 s à ×16/×32 [PC, n=1],
  **cause non ventilée** par le rapport.
- **Deux gaspillages confondus dans le « 95 % hors écran »** :
  1. *Poses réservées jamais peintes.* Vent actif → `PlantBaker.Begin` réserve `BakePoseCount` cellules
     (`_maxPoseLive + 1`, jusqu'à 8 pour une herbe raide) mais n'en peint que `BakePosesUtiles`
     (`PoseMaxAtteignable + 1`, souvent 1-3 par vent faible). 📖 Un `malloc` de 8 buffers pour en remplir 2.
  2. *Partie hors cadre.* La plante est cuite en entier, l'écran n'en voit qu'un morceau.
  `PrecuissonPlantes.FractionHorsEcran` applique la fraction hors cadre de la boîte à TOUT le rectangle :
  les deux postes sont mêlés.
- **Recuire coûte le dessin vectoriel de la plante ENTIÈRE** (CPU ∝ plante, pas ∝ surface cuite ; pinceau
  max 397 ms pour le tournesol au rapport C du PC). Une plante cuite entière ne coûte plus rien au pan ; une
  plante recadrée doit être recuite quand le cadre bouge. Recadrer peut donc **ajouter** des à-coups.
- En revanche, peindre un rectangle de plusieurs dizaines de Mpx coûte du **raster GPU** (et la création de
  pages dédiées) : si c'est ça qui fait les à-coups, recadrer les **réduit**.

D'où la règle du sprint : **mesurer d'abord la cause, puis appliquer le remède qu'elle désigne**.

## 2. Arbitrages (Nico, 2026-12-09)

- **C1 — critère = FLUIDITÉ** à ×16/×32, pas la mémoire. Un remède qui gagne de la mémoire mais ajoute des
  à-coups au pan est refusé.
- **C2 — outillage : réutiliser l'existant, créer seulement ce qui manque.**
- **C3 — petit trou toléré** au bord de l'écran pendant un pan rapide ou un dézoom (l'ancienne image reste
  affichée jusqu'à la recuisson).

## 3. Outillage

### 3.1 Existant (réutilisé tel quel)
| Outil | Ce qu'il donne |
|---|---|
| Rapport C par palier (`world/WorldView.PerfPaliers.cs`) | FPS, p95 des fenêtres ~1 s, précuisson ventilée par famille, détail plantes, arrivée |
| Rapport Z (`world/WorldView.ZoomJournal.cs`, touche Z) | à-coups au CHANGEMENT de palier : pire image + ses postes CPU, GPU, pages créées, Mpx cuits |
| Distribution + à-coups des bancs (`PerfMesure.cs`, `PerfAcoups.cs`) | 5 pires images avec postes, GC, rendu CPU/GPU — ouverts par `DemarrerDistribution` |
| `--capture-paliers=SEC:Z…` (`tools/capture_vm.sh -y`) | parcours de paliers, rapport C au journal |
| `--capture-vent=f[,d]` | force de vent imposée |

### 3.2 Manquant (créé au tronçon ①)
- **(a) Cause des fenêtres lentes à palier FIXE** : le rapport C donne le p95 par palier mais pas qui
  travaille. Par palier : postes CPU (`PerfPostes`), rendu CPU/GPU, GC et Mpx cuits de la **pire fenêtre**
  (même principe que le rapport Z, mais hors transition).
- **(b) Ventilation des pixels des plantes cuites** : **peints** (cellules utiles) / **réservés vides**
  (cellules au-delà de `Utiles`) / **hors cadre** (part des cellules peintes hors écran).
- **(c) Banc de PAN** `--capture-pan=Z:SEC[:VITESSE]` : à palier fixe, la caméra traverse le jardin à vitesse
  constante pendant SEC secondes ; distribution + à-coups (réutilise `DemarrerDistribution` /
  `EcrireDistribution`) imprimés au journal, puis sortie. Branché dans `tools/capture_vm.sh`.

### 3.3 Mesure de référence (VM, au ①)
Monde `full`, même centre : ×8 / ×16 / ×32 × {calme, vent 0,6} × {immobile, pan}. Les chiffres portent leur
limite `[VM llvmpipe, n=…]` et la charge `uptime` avant/après (mémoire `feedback_rapport_c`).

### 3.4 Portes (chiffrées au ①, gravées dans `00_etat.md`)
- **Porte ②** : sous vent, la part « réservé vide » ≥ **25 %** des pixels de plantes à ×16 OU ×32.
- **Porte ③** : à ×16/×32, la pire fenêtre est dominée par le **raster GPU / la création de pages / les Mpx
  cuits** (et non par le pinceau CPU `cuisson (file)` / `plantes vectoriel`) ET la part « hors cadre » des
  pixels peints ≥ **50 %**. Si les à-coups viennent du pinceau CPU → ③ NE SE FAIT PAS, le constat est versé
  en dette (remède différent, hors sprint).
- Seuils 25 % / 50 % [non calibrés, choix agent] : ① peut les ajuster s'il le justifie par la mesure.

## 4. Remède léger — poses réservées = poses atteignables (tronçon ②)

- `PlantBaker.Begin` dimensionne l'atlas sur `BakePosesUtiles` (et non `BakePoseCount`).
- **Croît** quand le vent forcit (ce qui recuit déjà aujourd'hui : aucune recuisson en plus).
- **Ne rétrécit pas** quand le vent faiblit (hystérésis : pas de recuisson pour rendre de la mémoire) ; une
  cuisson qui change de géométrie pour une autre raison (palier, croissance) prend la taille courante.
- `DrawImage` retombe déjà sur la plus couchée peinte : comportement visuel inchangé.

## 5. Remède lourd — cuisson recadrée (tronçon ③, SOUS PORTE)

- **Éligibles** : plantes dont le rectangle cuit entier dépasserait **k × l'aire de `MargeVue.Cadre`**
  (k = 1 au départ [non calibré]) — en pratique les arbres et grandes plantes à ×8-×32.
- **Recadrage** : chaque cellule de pose ne couvre que l'intersection (boîte de la pose ∩ `MargeVue.Cadre`),
  en coordonnées locales de la plante, avec l'ancrage du collet conservé (la plante ne saute pas).
- **Recuisson** : au ré-ancrage du cadre (`MargeVue.Version` change), une plante recadrée dont le recadrage
  ne couvre plus (emprise ∩ nouveau cadre) est salie ; elle garde son ancienne image jusqu'au Commit (C3 :
  petit trou accepté au bord). Le cadre à hystérésis (entrée 25 %, sortie 50 %) limite les recuissons au pan.
- **Couplages** : ombre en silhouette (`PlantShadow` lit l'image pose 0 → ombre rognée au bord du recadrage :
  point F5) ; liseré (le bord du recadrage dessine un faux contour, hors écran tant que le cadre tient) ;
  dézoom (le cadre double → trou bref, C3).
- **Garde-fou** : banc pan (c) à ×16 et ×32 **pas pire** qu'avant ③ (p95 et images > 33 ms, à charge VM
  comparable) ET immobile/zoom meilleur. Sinon l'interrupteur `CuissonCadree.Active` reste à OFF (le code
  est conservé, jamais supprimé).

## 6. Vue / clôture (tronçon ④)
Protocole rapport C au PC (immobile ×8/×16/×32 + pan à la main), liste F5 (fluidité ressentie au pan à ×16,
trou au bord, ombre rognée), docs, DETTE D146 (t), BACKLOG, journal.

## 7. Ce que ce sprint ne fait PAS
- Ne touche pas `data/code/` ni le pont ; ne recuit aucun asset `assets/splats/`.
- N'optimise pas le pinceau CPU (`DrawVector`) : s'il est la cause, c'est une dette séparée.
- Ne change pas la densité de cuisson par palier (R2/R3 de `conception_retours_f5_splats.md`).
- Pas de cuisson par tuiles fixes : chaque tuile rejouerait le dessin entier de la plante (CPU × tuiles).

## 8. Résultat (sprint clos côté code le 2026-12-10)

- **Outillage (①)** : ligne « pire fenêtre » par palier au rapport C (`world/WorldView.PerfPalierCause.cs`),
  ventilation peints / réservés vides / bourrage puis hors cadre / hors écran (`visuals/PrecuissonPlantes.cs`,
  remplace l'ancien « % hors écran »), banc de pan `--capture-banc-pan=Z:SEC[:CMS]` (`tools/capture_vm.sh -N`).
  Écart de prémisse : le pinceau de cuisson (`DrawVector`) est chronométré dans « plantes _Draw », pas dans
  « cuisson (file) ».
- **Porte ② OUVERTE** : réservés vides sous vent 0,6 = 72 % à ×16, 75 % à ×32 [VM llvmpipe, n=1] (seuil 25 %).
- **② fait** (`PlantBaker.Begin` réserve les poses atteignables, hystérésis à géométrie identique) : réservés
  vides 72-75 % → 0 %, rectangles ×16 210 → 42 Mo, ×32 97 → 15 Mo, pire fenêtre immobile ×16 863 → 213 ms
  [VM llvmpipe, n=1, charge ~6]. Pan ×16 p95 424 → 500 ms [VM, n=1, charges 4,6-6,0 puis 7,2-7,7] : non
  conclusif, à relire au PC.
- **Porte ③ FERMÉE [VM]** : hors cadre ≥ 50 % (82-90 % immobile, 95-100 % au pan) mais les pires images du
  pan sont le **pinceau CPU** (`plantes _Draw` 374-838 ms, `plantes vectoriel` jusqu'à 618 ms [VM, n=1 par
  case]) ; recadrer recuirait au pan → contraire à C1. **③ sauté, aucun code écrit, pas d'interrupteur
  `CuissonCadree.Active`** ; kickoff `03_cuisson_cadree.md` conservé, rouvrable si le rapport C du PC montre
  des à-coups dominés par le rendu / les pages neuves (llvmpipe rastérise sur CPU : le verdict VM n'est pas
  une preuve côté GPU).
- **Reste** : les à-coups de pan ×8-×32 viennent du pinceau CPU (dessin vectoriel de la plante entière à chaque
  cuisson + tracé vectoriel des plantes en attente d'image) — versé dans DETTE D146 (t), remède hors sprint (§7).
