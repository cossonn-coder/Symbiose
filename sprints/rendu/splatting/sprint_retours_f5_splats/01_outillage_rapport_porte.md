# ① Outillage : précuisson par famille à chaque palier + porte « densité 8 » — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retours_f5_splats.md` (§1, R1-R3),
`DETTE.md` D146 (t). Code : `visuals/PrecuissonFamilles.cs`, `world/WorldView.PerfPaliers.cs`,
`visuals/BudgetCuisson.cs`, `visuals/AtlasPages.cs`, `visuals/SplatPlanches.cs`, `visuals/BakeQueue.cs`.
Golden attendu : **`bce813af…` INTACT** (vue + outillage, `data/code/` jamais touché). Filet : `dotnet build`.

## Objectif
Le rapport C doit dire **qui** pèse dans la précuisson **à chaque palier visité**, pour expliquer pourquoi elle
monte de ×4 (62 Mo) à ×16 (123 Mo) alors que ×16 voit 16× moins de jardin [rapport C Nico, n=1 session].
Puis mesurer le coût d'une cuisson **densité 8** = la porte de décision des tronçons ② (table) et ⑤ (recuisson).

### A. Rapport C (vue)
1. **Par palier visité** (`AccuPalier`, `ReleverPalier`) : garder, au dernier relevé hors transition, la
   ventilation par famille de `PrecuissonFamilles` (plantes / maison-structures / sol / lisière / faune-champignons
   / autres) au lieu du seul total. `PrecuissonFamilles` n'expose aujourd'hui qu'`Ecrire(sb)` : lui donner une
   lecture des valeurs (sans changer ce qu'il mesure). Une ligne par palier dans le bloc « rendu par palier ».
2. **Détail de la famille « plantes »**, par palier : octets des pages partagées ALLOUÉS vs OCCUPÉS (somme des
   rectangles), nombre de pages partagées / dédiées / en réserve, octets des planches de codes chargées, nombre de
   plantes cuites et part de leurs pixels HORS écran (plantes à demi visibles cuites entières). Lire
   `AtlasPages` pour placer les compteurs ; mémoire bornée, rien ne doit changer l'éviction ni le budget.
3. **Transition de palier** (D146 s, latence au passage à ×1) : durée entre le changement de palier et le retour
   au calme de la file de cuisson (`BakeQueue` vide), par palier d'arrivée — une valeur max + dernière.
4. Contrôle VM : `--capture-rapport` (cf. `WorldView.PerfReport.cs`) sur un parcours ×4 → ×8 → ×16 → ×32 → ×1
   (banc `full`, centre `1000,1500`) ; localiser au code comment enchaîner les paliers dans un banc (défilé
   `--capture-defile`, ou ajouter une option minimale au banc existant). Somme des familles = total à chaque
   palier.

### B. Diagnostic (t)
Avec ces chiffres [VM llvmpipe, n=1, charge `uptime` notée avant], écrire dans `00_etat.md` la cause de la
montée ×4 → ×16 (pages creuses ? plantes à demi visibles ? planches ?) et **s'il existe un remède simple**
(ex. réserve, libération des pages creuses, cuisson par morceaux pour les très grandes plantes) — le remède
lui-même va au ② s'il est petit, en dette sinon. Ne rien corriger ici.

### C. Porte « densité 8 » (outillage de cuisson)
1. Vérifier au code ce qui borne la densité de cuisson côté JS (`tools/splat/lib/iso.js` `DENSITE_MAX`,
   `cuire.js` `PALIERS_TROUS`, `cuire_tapis.js`, `cuire_maison.js`, `cuire_ecorces.js`) et permettre une cuisson
   ×8 **dans un dossier de sortie hors `assets/`** (ne rien livrer en `assets/splats/` à ce tronçon).
2. Cuire en ×8 des témoins représentatifs : une pièce de plante (`feuille_coeur`), une bête, un carpophore, une
   pièce de maison (la lucarne = chemin critique de la stylisation), un tapis, la lisière (`lisiere_conifere`,
   chemin critique). Mesurer temps mural, poids PNG + manifestes, en parallèle par PRISE (`--liste | xargs -P 14
   … --seulement`, méthode de la stylisation). Charge `uptime` avant/pendant.
3. Extrapoler à TOUTES les recettes (inventaire `--liste`) : durée murale totale, disque, et précuisson à ×16
   (×4 de la densité 4 au même cadrage [extrapolé], corrigée du diagnostic B).
4. **Porte** : OUVERTE si cuisson totale ≤ **10 h murales** (une nuit, découpable en lots) ET disque ≤ **+60 Mo**
   ET précuisson extrapolée à ×16 ≤ **600 Mo** (budget 1 Go, marge pour le PC HD 4600). Sinon FERMÉE → repli R3
   (×16/×32 restent agrandis de la densité 4 ; ② ne change que ×2). Écrire le verdict chiffré dans `00_etat.md`.

## Ne PAS faire
- Changer la table des densités (②) ou livrer des planches ×8 (⑤).
- Toucher l'éviction, le budget ou `data/code/`. Lancer `test_epaisseur_500ans`.

## Fin de tronçon
`00_etat.md` : rapport VM collé (extrait), diagnostic (t), verdict de porte. Golden `bce813af…`, build vert.
