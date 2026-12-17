# ② Appentis et automate — vrais outils rangés, pignon rétabli, gestes de l'automate ×2 (tronçon vue)

Conception : `docs/joueur/outils/conception_finitions_inventaire.md` (D1, D8, D9). Golden **intact**
(`bce813af…`, vue pure, aucune clé de pont neuve). Pas de DeepSeek. Ne JAMAIS lancer
`test_epaisseur_500ans`. Tronçon vue final du sprint : banc + §F5.

## Contexte vérifié au code (2026-12-17)
- `visuals/AppentisNode.cs` : `DessinerOutils()` dessine pour chaque outil `lieu = appentis` une
  `IconeOutil.Texture(id, etat, 4)` étirée à `OutilTailleCm` 55 cm, pendue à la sablière
  (`OutilHautCm` 150), pas `OutilPasCm` — retour F5 : trop grosses, serrées, pixel d'icône ≈ 11 px
  écran à ×8 alors que les splats sont à 1 px pour 1 px.
- `visuals/OutilNode.cs` : un outil du jardin = ses **pièces cuites** (`outil_<nom>`) composées selon
  l'état lu (`PoserEtat(mots)` : moignon, tête émoussée, teinte rouille), couchées au sol axe ∥ est,
  arrosoir/broyeur debout ; champs `Outil`, `MondeCm` ; posé par `WorldView.Outils.cs`
  (`PoserOutilsAuJardin`) sous `_objects` pour le lieu `jardin` seulement. `ClicSurOutil` ne considère
  que les nœuds dont le parent est `_objects`.
- Verdict ② d'`appentis_visible` : abri DERRIÈRE la maison → tas et outils non posés (sinon sur le toit).
- **Pignon** : `world/WorldView.Maison.cs` `BuildHouse` garde `fx0/fx1` (emprise entière, utilisée
  par l'ombre et le hub l. ~156) puis `CorpsMaison` rogne `x0/x1` (`world/WorldView.Appentis.cs`) ; les
  sommets du faîte `apexA/apexB` sont calculés sur `x0/x1` ROGNÉS alors que le commentaire dit « faîte
  sur l'emprise ENTIÈRE » ; `longEastWest` est calculé avant le rognage. Le triangle du pignon est dessiné
  par `visuals/HouseNode.cs` (`Setup(c, upWall, apexA, apexB, front, westWall: 3)`). Cause exacte du
  triangle manquant **non établie** : la trouver au banc (4 vues, maison rognée côté est ET ouest —
  essayer deux graines), ne pas supposer.
- Gestes de l'automate : `world/WorldView.AutomateGestes.cs` `PoserGesteMonde` crée un `GesteMonde`
  (Sprite2D, `visuals/GesteMonde.cs`) sous `_objects` avec `AnimationGeste.TexturesMonde(verbe, 1)` →
  grossit avec le zoom du monde. Le curseur, lui, est à `CurseurEchelle` (×2 écran).

## À faire
1. **Outils rangés = vrais outils (D1)** — remplacer les icônes pendues par des `OutilNode` (ou leur
   composition réutilisée) **couchés sous l'abri**, au sol ou sur un établi bas, espacés pour être
   distincts, dans leur état d'usure ; cohérents avec la direction de l'abri aux 4 vues ; cachés quand
   l'abri est derrière la maison (règle existante). Si plus d'outils qu'il n'en tient : les serrer en
   rangs, jamais se chevaucher au point d'être illisibles. Garder le code des icônes pendues (règle : on
   ne jette rien) mais ne plus l'appeler. Clic sur un outil rangé = le **prendre** (D5 : saisir + armer
   son geste principal — réutiliser le chemin posé au ①). Aucune cuisson neuve.
2. **Pignon (D8)** — reproduire au banc, trouver la cause, corriger : le triangle haut du pignon visible
   aux 4 vues sur la maison raccourcie, toit continu au-dessus du corps rogné. Ombre portée et zone de
   clic du hub gardent l'emprise du moteur (inchangé).
3. **Gestes de l'automate à ×2 écran (D9)** — leur taille à l'écran ne dépend plus du palier : un pixel
   d'icône = 2 px écran (comme le curseur), position toujours au point visé dans le monde. Le témoin
   coin haut-droit est déjà à ×2 (inchangé).
4. **Banc** — étendre `world/WorldView.BancAppentis.cs` (joué par `tools/capture_vm.sh -b full -X DIR`) :
   maison + appentis aux 4 vues à ×4 et ×8 (pignon), outils rangés neufs et usés sous l'abri, un geste
   d'automate à ×4, ×8 et ×16 (même taille écran). Lire les PNG avant de conclure ; joindre une planche.

## Ne PAS faire
- Pas de nouvelle pose cuite (outils pendus) ; pas d'intérieur en splats (D166).
- Pas de changement moteur ni de clé de pont.

## Vérifications
`dotnet build Symbiose.csproj` vert, 0 avertissement ; golden inchangé ; `tools/compte_ldc.py` sur les
fichiers touchés. Finaliser `00_etat.md` (verdict ②, §F5 complet des deux tronçons, §REPRISE vers
`/sprint-auto sprint_atelier_batiment`).

## §F5 (à reporter dans 00_etat)
1. Ranger un outil : il apparaît **couché sous l'abri, comme au jardin** ; émoussé/rouillé/manche cassé se voient.
2. Cliquer un outil rangé : il arrive en main, geste armé.
3. Maison raccourcie : le triangle du pignon est là, aux 4 vues.
4. Automate branché (A) : ses gestes ont la même taille à ×4, ×8, ×16 — celle du curseur.
