# ① Interaction — ramasser = prendre en main, outil en main = coup d'outil, objets qui s'allument

Conception : `docs/joueur/outils/conception_reliquats_inventaire.md` (R1 à R4). **Pure vue C#**,
golden **intact** (`bce813af…`), pont inchangé (0.6.38). Pas de DeepSeek. Ne JAMAIS lancer
`test_epaisseur_500ans`.

## Contexte vérifié au code (2026-12-18)
- Clic gauche jardin : `world/WorldView.Controls.cs` ~l. 216 teste `ClicPoseOutil || ClicSurBoite ||
  ClicSurOutil || ClicSurAppentis` AVANT `TryAction`.
- Clic droit jardin : `Controls.cs` ~l. 189 → `AnnulerPoseOutil() || LacherObjetEnMain() ||
  DesarmerGeste()`. « Aucun geste armé » = `_gesteIndex < 0`.
- `ClicSurOutil` (`world/WorldView.Outils.cs` ~l. 127) : aujourd'hui ne cède au geste armé que si
  `PointeUnePlante || PointeUnPot` (corps strict), puis prend l'outil le plus proche dans
  `max(OutilPickMinPx, OutilPickCm × PxPerCmX)` autour de `n.Position + n.CentreClic`. Saisie =
  `CommandeOutil(() => _bridge.SaisirOutil(id), …)` (réponse consommée par `_Process` comme un geste).
- `ArmerOutilPris(outil)` (`Outils.cs` ~l. 192) arme le geste PRINCIPAL d'un outil (premier de
  `player.outils[*].gestes` présent et débloqué) et ferme le panneau ; appelé aujourd'hui seulement
  par « Prendre » (AtelierPanel) et le clic sous l'abri.
- Curseur : `world/WorldView.Curseur.cs` `SuivreGesteCurseur` montre l'outil (`IconeOutil.Texture`)
  seulement si un geste demandant un outil porté est armé — R1 suffit donc à corriger (a).
- Case d'inventaire : `world/CaseOutil.cs` `_GuiInput` (~l. 60) : clic gauche = glisser seulement.
- Refus moteur « les mains pleines » : `data/code/sim/outils_objets.py` ~l. 242 (lecture seule).
- Surbrillances existantes à imiter (langage visuel) : branche sous la souris
  (`WorldView.ActionPicking.cs` ~l. 126, `WorldView.cs` ~l. 508) ; survol de conteneur
  (`WorldView.ConteneursEtiquette.cs`). Trouver aussi celle du plot si elle existe et s'aligner.

## À faire
1. **R2 — outil en main = jamais de ramassage.** `ClicSurOutil` renvoie `false` dès que
   `_gesteIndex >= 0` : le clic part dans `TryAction` (le geste s'applique où l'on clique ; sans
   cible jardin, le refus habituel du geste suffit). Vérifier que `ClicSurBoite` / `ClicSurAppentis`
   suivent la même règle (objet cliquable = mains libres seulement) — sinon le signaler dans
   `00_etat.md` et l'aligner si c'est la même intention.
2. **R1 — ramasser = armer.** Quand la saisie d'un outil (jardin) est ACCEPTÉE par le moteur, armer
   son geste principal (réutiliser `ArmerOutilPris`, sans fermer de panneau inutilement). Le point
   d'accroche est la réponse de la commande (pas le clic) : refus → rien d'armé. Clic gauche sur une
   case d'inventaire (`CaseOutil`) : armer le geste principal de l'outil — en distinguant un clic
   d'un glisser (ne pas casser le glisser-déposer existant).
3. **R3 — survol mains libres.** Aucun geste armé : l'objet cliquable sous la souris (outil posé ;
   boîte aux lettres et appentis s'ils sont cliquables à cet endroit) est **surligné**, un seul à la
   fois, c'est la cible du clic. Zone de prise d'un outil = sa **silhouette dessinée** au palier
   courant (remplacer le rayon 15 cm). Mémoïser : ne recalculer la cible que quand la souris ou la
   caméra bouge (cf. mémoire « pas de recalcul dans un tick »).
4. **R4 — pas de place, l'objet retombe.** Saisie refusée « les mains pleines » : courte animation
   sur le nœud de l'outil (soulevé de quelques pixels puis retombe, ~0,4 s, Tween) + le message
   actuel. Aucune commande au pont, l'outil n'a pas bougé côté moteur.

## Ne PAS faire
- Rien dans `data/code/` (moteur) ni dans le pont.
- Pas d'encombrement / contenants (D164), pas de palette→inventaire (D168), pas de hache à l'arbre (D173).
- Ne pas toucher au comportement de « Prendre » (AtelierPanel) ni au clic sous l'abri.

## Vérifications
`dotnet build Symbiose.csproj` vert, 0 avertissement ; `python3 -m tests.test_golden` inchangé ;
`tools/compte_ldc.py` sur les fichiers touchés (signaler > 300, scinder > 400). Mettre à jour
`00_etat.md` (verdict ①, écarts).
