# ⑥ Vue : girouette, anémomètre, liens des lettres, Atelier + clôture — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md` (formes du pont ③, pièces ④, encart ⑤, verdicts vent ①②),
`docs/joueur/interface/conception_fenetre_meteo_rose.md` (§3.3, §3.5).
Code : `visuals/HouseNode.Splats.cs` (cheminée `PosCheminee`, porte mur 2 `QuadPoint`), `MaisonSplats`,
`visuals/WindWave.cs` (`Force`, `Downwind`, `Risee`, `Temps`), `world/WorldView.cs` (`WorldToScreen`, orientation
D35), `world/CourrierPanel.cs` + `world/VoicePanel.cs`, `world/AtelierPanel.cs`, `core/SimBridge.cs`
(`Courrier`, commandes atelier/debug), `world/WorldView.Snapshot.cs` (bloc `player`), `world/SkyPanel.cs` (méthode
de déblocage posée au ⑤), `world/WorldView.Capture.cs` + `tools/capture_vm.sh` (bancs maison `-H`, vent `-v`).
Golden attendu : **`bce813af…` INTACT** (vue seule). Filet : `dotnet build Symbiose.csproj`.

## A. Girouette (coq sur la cheminée, D8/D14)
- Visible ssi le snapshot dit `girouette` vrai (lecture tolérante). Posée au sommet de la souche de cheminée,
  triée APRÈS la souche (cf. le commentaire D146 l dans `HouseNode.Splats.cs` : rien du faîtage ne la couvre).
- Direction : le coq **pointe d'où vient le vent** (une girouette s'oriente nez au vent) — convertir
  `WindWave.Downwind` (direction aval, monde) en lacet écran selon l'orientation de vue, choisir la pose parmi
  16. Vérifier le sens au banc (vent d'ouest → coq tourné vers l'ouest).
- **Inertie** : l'angle affiché rejoint l'angle cible par lissage exponentiel (constante nommée, ~1-2 s,
  calibrage F5), par le plus court chemin angulaire — jamais de saut, même au changement de semaine.
- **Frémissement** : petite oscillation d'angle (± 1 pose max) ∝ force, modulée par la risée courante
  (`WindWave.Risee`), temps = `WindWave.Temps` (déterministe). Au calme : immobile.
- Coût : un nœud, une pièce ; pas de travail si rien ne change.

## B. Anémomètre (devant la porte, D9/D13)
- Visible ssi `anemometre` vrai. Posé au sol devant la porte (mur 2), sans masquer la porte ; tri en Y avec le
  monde (il est DANS le jardin).
- Coupelles : cadence de défilement des poses ∝ force effective = `WindWave.Force` × risée courante (même
  valeur que les plantes ; la force est déjà lissée si ② (a) a été fait). Au calme : arrêt.
- Zéro chiffre (philo #5).

## C. Liens d'action dans les lettres (D7/D13)
`CourrierPanel` affiche, pour une lettre qui porte une action (clé du pont ③), un lien/bouton au libellé du pont
(« regarder le ciel », « dresser l'anémomètre »). Clic → commande d'action de lettre (`SimBridge`, nom exact au
③) → appliquer la réponse : `SkyPanel` débloqué (⑤), anémomètre posé, panneau rafraîchi (lettre close). Le C#
ne fabrique aucun texte (INVARIANT « Godot bête », cf. en-tête de `CourrierPanel.cs`).

## D. Atelier
Vérifier que la girouette apparaît dans `AtelierPanel` une fois la fenêtre ouverte (offre venant du pont) et que
l'achat fait apparaître le coq sans attendre la semaine (rafraîchir depuis la réponse ou le snapshot — choisir
ce que fait déjà l'achat d'un outil).

## E. Banc capture + debug F5
- Banc VM (étendre `-H` maison ou option neuve) : instruments forcés visibles, vent imposé (`--capture-vent`)
  en 4 directions × 2 forces, aux 4 orientations de vue ; PNG sous `planche/`, lues par toi (sens du coq,
  coupelles, tri avec cheminée et porte).
- Vérifier que l'op debug du ③ est atteignable en jeu (touche ou menu debug existant — localiser où les autres
  ops debug sont câblées ; ajouter l'entrée sans nouvelle touche si possible).

## F. Clôture du sprint
- `00_etat.md` : tableau complet, **§F5 exhaustif** pour Nico (au nouveau PC) : déblocage par l'op debug ;
  encart splats (6 états, plomb, liseré) ; languette ; lettre de Gaston et lien « regarder le ciel » ; girouette
  à l'Atelier puis sur la cheminée ; **vent qui forcit puis faiblit : le coq tourne sans sauter, les coupelles
  accélèrent puis ralentissent, les plantes suivent sans rester figées ni sauter** (le point resté ouvert de
  D146 (t)) ; anémomètre par la 2ᵉ lettre ; 4 orientations de vue.
- `DETTE.md` : D146 (q)(x) → « faits côté code, F5 attendu » ; D54 (a) : préciser que l'encart météo est fait ;
  D149 inchangée. `BACKLOG.md` : sprint clos côté code. `journal.md` + entrée `journal/` (format existant).
- `/refactor` auto-léger si un fichier du sprint dépasse 400 LDC.

## Ne PAS faire
- Toucher `data/code/` (sauf bug bloquant du pont ③, signalé). Lancer `test_epaisseur_500ans`.
- Afficher des chiffres hors mode debug.

## Fin de tronçon
Build vert, golden intact, commit + push.
