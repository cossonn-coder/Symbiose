# Conception — rapport perf recentré + planche ancien ↔ splats (D147)

Figée le 2026-12-03 avec Nico (`/conception D147`). Sprint :
`sprints/meta/outillage/sprint_rapport_perf/`. Pure vue + outillage du pont :
**golden intact** (rien n'entre dans `tick_semaine`).

## 1. Pourquoi

« L'outillage prime sur le reste car il permet de faire du meilleur travail »
(Nico, 2026-12-03). Le rapport perf du 2026-12-03 (touche C) était illisible sur
trois points :

1. **Les 5 pires ticks étaient tous contaminés** (machine chargée, moteur en
   attente) : seul l'instantané se lisait. Cause au code : `perf.WorstTicks` trie
   par durée murale SEULE, donc un tick contaminé, plus long, éjecte toujours les
   ticks propres du top-5.
2. **La moitié du texte = la liste d'espèces répétée à chaque pire tick**, presque
   identique d'un tick à l'autre. La chronique des espèces (D127) sert l'équilibre
   écologique, pas la perf, et alourdit la même copie.
3. **Le rendu n'était relevé qu'à un seul palier (×1)**, alors que l'enjeu des
   splats se joue à ×16 et ×32. La mémoire de précuisson n'était pas ventilée par
   famille, alors que D145 en a besoin.

S'y ajoute la **planche de comparaison ancien ↔ splats** : la base de jugement de
la `/conception` D145 (« pixel-art dessiné ou réduction 3D, famille par famille ? »).

## 2. Décisions

| # | Décision | Raison |
|---|---|---|
| R1 | **Tick contaminé** = attente (durée murale − CPU du moteur) **> 25 %** de la durée **OU** charge machine **≥ 85 %**. Constantes nommées, une seule définition (Python). Seuils non calibrés, ajustables au 1ᵉʳ rapport. | Un quart d'attente fausse déjà le tick. Une machine saturée gonfle aussi le CPU (rejeu du 2026-11-04 : même semaine, 9 763 ms puis 1 101 ms). Pas de mesure machine (plateforme sans compteur) → classé propre, avec une mention. |
| R2 | **Deux classements séparés** : 3 pires **propres** (dump détaillé : phases, feuilles, machine, contexte) + 3 pires **contaminés** (une ligne : durée, attente %, charge %, coupable = plus grosse colonne Godot/autres). | Les contaminés ne peuvent plus éjecter les propres. |
| R3 | **Fenêtre glissante** sur les 52 derniers ticks (un an) : médiane et p95, toutes semaines puis propres seules, + nombre de contaminés. | La tendance récente, que les extrêmes ne montrent pas. Coût : O(1) par tick (deque), tri au moment du rapport seulement. |
| R4 | **Espèces compressées** : par tick, total par tuile + **3 espèces dominantes** (au lieu de la liste complète). Le bilan par an (`perf_annees`) est inchangé. | Moitié du rapport supprimée, aucune information perf perdue. |
| R5 | **Chronique des espèces sur Maj+C**, une copie séparée. C copie la perf seule. | Deux usages, deux copies. |
| R6 | **Rendu par palier visité** : la vue accumule, par palier de zoom, le temps passé, FPS, durée d'image (moyenne + p95), appels de dessin et mémoire de précuisson au dernier relevé. On **ignore ~2 s après chaque changement de palier** (rafale de cuisson). Une ligne par palier visité dans le rapport C. | L'enjeu splats est à ×16/×32 ; un relevé unique à ×1 ne le voit pas. |
| R7 | **Précuisson ventilée par famille** : plantes (pages d'atlas + planches de codes des plantes), maison/structures, sol (tapis + pièces de sol), lisière, faune/champignons. Total inchangé = `BudgetCuisson.Courant`. | Donnée requise par D145 (poids des atlas). |
| R8 | **Planche ancien ↔ splats**, produite sur la VM par le banc de capture : pour chaque palier **×1 → ×32** (6 paliers), le même cadrage capturé splats ÉTEINTS puis ALLUMÉS, composés côte à côte **dans Godot** (`Image.BlitRect` + `SavePng` : la VM n'a ni PIL ni ImageMagick). **4 familles** : plantes, maison/structures, sol, faune/champignons. **Icônes exclues** (jugées le 2026-12-03, grilles faites main rétablies). | La bascule existe déjà (quadruplet de Maj+F11) ; le F5 est en pause (PC HD 4600), la VM est le seul œil disponible. |
| R9 | Si l'**ancien rendu** d'une famille a pourri (repli absent ou cassé), la planche **le montre et le note**, sans le réparer : c'est un constat pour D145. | Outillage, pas chantier de rendu. |

## 3. Forme cible du rapport C

```
=== Rapport perf Symbiose — … ===
[machine] … · [moteur] … · [client] … · [serveur] … · [rendu …]   (inchangés)
--- ticks (52 dernières semaines) ---
  médiane X ms · p95 Y ms · propres : médiane X' · p95 Y' · contaminés n/52
--- pires ticks PROPRES ---
  s… : … ms · … pl · … seg · RSS …
    tuiles (pl/seg) : …   · dominantes : A×n B×n C×n
    contexte / temps / machine / phases / feuilles   (inchangés)
--- pires ticks CONTAMINÉS ---
  s… : … ms · attente …% · charge …% · coupable : autres processus … ms
--- rendu par palier visité ---
  ×4 : 41 s · 32 FPS · image 31 ms (p95 48) · 1 900 appels · précuisson 410 Mo
--- précuisson par famille ---
  plantes … Mo · maison/structures … · sol … · lisière … · faune/champignons … (total …/1024)
--- état courant --- / --- bilan par an ---   (état courant compressé comme R4)
```
Maj+C : `--- chronique des espèces ---` + le texte de `chronique.py`, tel quel.

## 4. Découpage

| Tronçon | Contenu | Golden |
|---|---|---|
| ① `01_serveur_ticks.md` | R1-R4 côté Python (`perf.py`/nouveau module, `commands.py`, `version.py`) | intact |
| ② `02_vue_rapport.md` | R4-R7 côté C# (rapport C recentré, Maj+C, rendu par palier, précuisson par famille) | intact |
| ③ `03_planche_comparaison.md` | R8-R9 (banc capture VM + composition Godot), tronçon vue final | intact |

Coût perf : nul pour la simulation (hors tick). Côté vue, quelques lectures de
compteurs par image, déjà faites par `PerfMesure.cs`.
