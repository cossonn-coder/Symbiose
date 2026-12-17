# ① Inventaire — un seul signe, clic droit qui désarme, bug du ramassage, panier de test

Conception : `docs/joueur/outils/conception_finitions_inventaire.md` (D2 à D7). Golden **intact**
(`bce813af…`, pure vue + une option d'init absente du smoke). Pas de DeepSeek. Ne JAMAIS lancer
`test_epaisseur_500ans`.

## Contexte vérifié au code (2026-12-17)
- Clic gauche jardin : `world/WorldView.Controls.cs` (~l. 215) teste `ClicPoseOutil || ClicSurBoite ||
  ClicSurOutil || ClicSurAppentis` AVANT `TryAction`. `ClicSurOutil` (`WorldView.Outils.cs` ~l. 140)
  saisit l'outil le plus proche dans un rayon `max(OutilPickMinPx, OutilPickCm 35 × PxPerCmX)`.
- Clic droit jardin : `Controls.cs` (~l. 188) n'annule que `AnnulerPoseOutil()` / `LacherObjetEnMain()`.
  « Aucun geste armé » = `_gesteIndex = -1` (déjà géré par Hud, Curseur, Reglages, ActionDispatch).
- Curseur : `WorldView.Curseur.cs` `SuivreGesteCurseur()` pose `IconeGeste.Texture(verbe, CurseurEchelle)`
  sur la forme `FormeGeste`, recalculé seulement au changement de verbe.
  `visuals/IconeOutil.cs` : `Texture(outil, etats, echelle)` (icône dans son état d'usure).
  Outil requis par geste : `_gestesOutil` (`WorldView.Outils.cs`), état : `_outils[id].Etat`.
- Case d'inventaire : `world/CaseOutil.cs` (`_arme` → fond vert + cadre vert l. ~91-92) ; cases
  posées par `RafraichirInventaire` (`WorldView.Inventaire.cs`).
- Onglet Atelier : `world/AtelierPanel.cs` liste les outils (`AfficherOutil`), sans bouton « prendre ».
- Option d'init de test : patron `vigueur_infinie` — C# `WorldView.Parametres.cs` (`_vigueurInfinie`,
  CheckButton) → `WorldView.cs` ~l. 315 → `SimBridge.Init(..., vigueurInfinie)` → Python
  `data/code/tools/simserver/commands.py` (~l. 240). Capacité : `sim/outils_objets.capacite` lit
  `appentis.paniers ≥ 1` (`sim/appentis.etat` crée l'état). Pont actuel 0.6.37.

## À faire
1. **Bug du ramassage (D6)** — d'abord **reproduire** au banc (poser un outil à < 35 cm d'une plante,
   geste armé, cliquer la plante → l'outil est ressaisi). Puis : un outil ne se reprend que si le clic
   tombe **sur sa silhouette** (rayon serré, de l'ordre de la taille dessinée de l'outil au palier) ;
   si un geste est armé et qu'une plante (ou la cible du geste) est sous le curseur, le geste passe
   avant. Main gantée (aucun geste) : le clic sur l'outil le prend comme avant. Vérifier aussi que
   l'automate (touche A, `ramasser_pour`) n'est pas en cause quand il est débranché.
2. **Curseur = outil (D2)** — si le geste armé demande un outil PORTÉ (`main`/`porte`), le curseur au
   repos = `IconeOutil.Texture(outil, état, CurseurEchelle)` ; redessiné quand le verbe OU l'état
   d'usure de cet outil change (clé verbe+état, pas de recalcul par image). Point chaud : celui du geste
   (`IconeGeste.PointChaud`) si les grilles s'alignent, sinon le définir par outil (bout de lame / bec) —
   à juger sur les grilles. Les animations d'exécution/refus gardent leurs images, puis reviennent à
   l'icône de l'outil. Geste à mains nues ou outil non porté : icône du geste, comme aujourd'hui.
3. **Un seul surlignage, cases distinctes (D3)** — `CaseOutil` ne se surligne plus en vert. Les cases
   d'inventaire doivent se lire comme « ce que je porte », distinctes des icônes de geste : cadre/fond
   d'une autre nature (ex. bois/cuir sombre, coins arrondis ou séparateur visible sous la palette) —
   choix de vue, à montrer au banc. Pas de chiffre (philo #5).
4. **Clic droit = désarmer (D4)** — sur le jardin, après `AnnulerPoseOutil`/`LacherObjetEnMain` (qui
   gardent la priorité), le clic droit remet `_gesteIndex = -1` (annule aussi saisies à 2 temps et
   macro armée comme le fait `SelectGeste`), met à jour palette, HUD, curseur (main gantée). L'outil
   reste PORTÉ (aucune commande au pont). Les clics droits d'interface (`GesteIcon`, `CaseOutil`)
   sont inchangés.
5. **Prendre depuis l'onglet (D5)** — dans `AtelierPanel`, un bouton « Prendre » pour un outil rangé
   (`appentis`) ou porté non actif : `SaisirOutil` puis armer son **geste principal** (premier geste de
   l'outil dans `player.outils[*].gestes` présent dans `Gestes[]`). La vue doit pouvoir armer un geste
   depuis le panneau (callback vers WorldView, comme `SurReponse`). Refus du moteur (mains pleines) :
   message en tête de l'onglet, rien d'armé.
6. **Panier offert (test) (D7)** — Paramètres : CheckButton « Panier offert (test) » (défaut décoché),
   transmis à l'init comme `vigueur_infinie`. Python : clé optionnelle `panier_offert` de `init` ; si
   vraie ET monde à appentis, `appentis.etat(...)["paniers"] = max(1, …)` — à placer APRÈS la création
   du monde/joueur (vérifier où l'état appentis peut être créé sans perturber le snapshot). Absente →
   aucun effet. Pont → **0.6.38** (entrée `version.py`), test dans `tests/test_sim_server.py` (init avec
   et sans l'option : capacité 3 vs 2).
7. **Banc** — étendre le banc d'inventaire (`world/WorldView.BancInventaire.cs`, joué par
   `tools/capture_vm.sh -b full -X DIR`) : curseur outil (neuf puis émoussé), case non surlignée,
   désarmement (curseur main), outil posé près d'une plante puis clic plante = geste (l'outil reste au sol).
   Lire les PNG avant de conclure.

## Ne PAS faire
- Pas de refonte palette→inventaire (D168), pas d'icônes dans les onglets (D169), pas d'encombrement (D164).
- Pas de recalibrage du manche (Gaston, sprint ③).
- Ne rien changer au moteur hors l'option `panier_offert`.

## Vérifications
`dotnet build Symbiose.csproj` vert, 0 avertissement ; `python3 -m tests.test_golden` inchangé ;
`test_sim_server`, `test_outils_objets`, `test_appentis*` verts ; `tools/compte_ldc.py` sur les fichiers
touchés (signaler > 300). Mettre à jour `00_etat.md` (verdict ①, écarts).

## §F5 (à reporter dans 00_etat)
1. Tenir le sécateur : le curseur EST le sécateur ; émoussé, le curseur le montre.
2. Une seule surbrillance (le geste) ; les cases d'inventaire ne ressemblent plus aux gestes.
3. Clic droit sur le jardin : retour à la main gantée, l'outil reste dans sa case.
4. Poser l'outil près d'une plante puis tailler la plante : l'outil reste au sol.
5. Onglet Atelier → « Prendre » un outil rangé : il arrive en main, son geste est armé.
6. Paramètres → « Panier offert (test) » → nouveau jardin : 3 cases.
