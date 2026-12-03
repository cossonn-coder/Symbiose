# ② Vue : rapport C recentré, Maj+C chronique, rendu par palier, précuisson par famille — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (dont ce que le ① a consigné sur les clés du pont),
`docs/meta/outillage/conception_rapport_perf.md` (§2 R4-R7, §3 = forme cible du texte),
puis `world/WorldView.PerfReport.cs` (en entier), `world/WorldView.PerfMesure.cs` (fenêtre ~1 s,
`_pmFrameMs`/`_pmDrawMoy` ≈ l.68-95, `LignePerfRendu` ≈ l.181), `world/WorldView.Controls.cs`
(`case Key.C` ≈ l.102), `world/WorldView.Camera.cs` (`ZoomSteps`, `_zoomIndex`, `StepZoom`),
`visuals/BudgetCuisson.cs` (`Courant`, `Ligne()`), `visuals/PiecesSol.cs` (`Octets`, `JeuDe`, clés de recette),
`visuals/SplatPlanches.cs` (`OctetsCharges`, planches par recette), `visuals/MaisonSplats.cs`,
`visuals/TapisMateriaux.cs`, `visuals/DecorLayer.Hauts.cs` (`OctetsHauts`), `visuals/AtlasPages.cs`.
Golden attendu : **`bce813af…` INTACT** (aucun fichier `data/code/` touché à ce tronçon).

## Objectif
1. **Rapport C recentré** (R4, §3 de la conception) : lire les nouvelles clés du ① (`fenetre`, `propres`,
   `contamines`, `current` compressé avec `dominantes`/`n_especes`). Blocs dans l'ordre du §3 :
   en-tête inchangé → fenêtre 52 semaines → pires PROPRES (détail actuel, espèces = « dominantes : A×n B×n
   C×n (N espèces) ») → pires CONTAMINÉS (une ligne : durée, attente %, charge %, coupable = la plus grosse
   des colonnes CPU Godot / autres processus) → rendu par palier → précuisson par famille → état courant →
   bilan par an. **La chronique sort du rapport C.** Tolérer un pont ancien (clé absente → bloc omis),
   comme le code le fait déjà pour `annees`/`chronique`.
2. **Maj+C** (R5) : dans `Controls.cs`, `case Key.C` → `k.ShiftPressed ? CopierChronique() : CopyPerfReport()`
   (même idiome que les autres touches à Maj). `CopierChronique` réutilise `CopierRapport(texte)` avec le
   texte de `rep["chronique"]["texte"]` ; message HUD distinct (« chronique copiée »). Ajouter Maj+C à l'aide
   clavier F1 si les touches y sont listées (vérifier).
3. **Rendu par palier visité** (R6) : accumulateur PAR PALIER (index de `ZoomSteps`) alimenté là où la
   fenêtre ~1 s de `PerfMesure.cs` se clôt : temps passé, nombre d'images, somme des temps d'image,
   temps d'image de chaque fenêtre (pour un p95 des fenêtres, ou garder les temps d'image — borner la
   mémoire), appels de dessin, précuisson au dernier relevé. **Détecter le changement de palier en
   comparant `_zoomIndex` à la valeur vue à l'image précédente** (et non en s'accrochant à `StepZoom` :
   le palier change aussi par la planche L, la capture, le défilé), puis ignorer les relevés des **~2 s**
   suivantes (constante nommée). Une ligne par palier visité (ordre des paliers), format du §3.
4. **Précuisson par famille** (R7) : exposer une ventilation dont la somme = `BudgetCuisson.Courant` :
   plantes (AtlasPages + planches de codes des recettes de plantes), maison/structures (MaisonSplats +
   pièces/planches de structures), sol (TapisMateriaux + pièces de sol), lisière (DecorLayer.OctetsHauts),
   faune/champignons (pièces faune + carpophores). **Intention, à vérifier au code** : `PiecesSol.Octets` et
   `SplatPlanches.OctetsCharges` mélangent les familles → tenir un sous-total par famille au point où
   ces octets sont ajoutés/retirés, famille déduite du nom de jeu / de recette (préfixes réels à lire dans
   le code et `assets/splats/`, ne pas les deviner). Un reste non classé s'affiche « autres » plutôt que
   d'être perdu ; vérifier que la somme des familles = `Courant` (assert de debug ou ligne de contrôle).
   `BudgetCuisson.Ligne()` (F4) peut rester tel quel.

## Taille / placement
`WorldView.PerfReport.cs` est à 156 LDC : s'il dépasse 300, scinder par concept (ex.
`WorldView.PerfPaliers.cs` pour R6). La ventilation R7 vit côté `visuals/` (près de `BudgetCuisson`), pas dans WorldView.

## Vérification
- `dotnet build Symbiose.csproj` vert, 0 avertissement nouveau.
- Banc VM : `tools/capture_vm.sh` avec une planche des paliers (`-l`) sur `full`, puis faire produire le
  texte du rapport (s'il n'existe pas de moyen d'imprimer le rapport C en capture, en ajouter un minimal —
  ex. `--capture-rapport=<s>` qui imprime `ConstruireRapportPerf(null)` dans le journal après s secondes).
  Contrôler : plusieurs paliers listés, familles dont la somme = total, aucun bloc chronique dans C.
- Golden `bce813af…` (aucun Python touché, contrôle de routine).

## Ne PAS faire
- Toucher la simulation ou le pont Python (fait au ①) ; recalculer côté vue ce que le serveur fournit.
- Modifier le comportement du budget de précuisson (éviction, plafond) : on MESURE seulement.
- Lancer `test_epaisseur_500ans`.

## F5 (différé, PC en pause)
Au prochain F5 : C puis Maj+C, coller les deux ; vérifier que le rendu par palier liste les paliers visités.
