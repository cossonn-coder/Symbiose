# ③ Vue : piste forestière, passerelle à lampions, marches en dormance (C#)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retouches_riviere_chemin.md`
§1-3. Prérequis : ① et ② faits (pièces `lisiere_lampion` cuites, passerelle recuite).

## Objectif
### Chemin effacé (`visuals/DecorLayer.Chemin.cs`, `visuals/chemin_lisiere.gdshaderinc`)
- `CheminLargeCm` 220 → **~180** ; `EvasementCm` 90 → **~30** (garder `EvasementLongCm` ou le raccourcir
  si l'évasement se lit encore en entonnoir).
- Shader : la terre n'affleure **que** dans les deux traces ; herbe rase partout ailleurs (aujourd'hui
  `CH_HERBE` 0,23 = herbe au milieu seulement) ; traces **faibles** (contraste réduit entre `pal_orniere`,
  `pal_battue` et l'herbe) et **intermittentes** : interrompues par l'herbe selon un bruit MONDE stable
  (pas de RNG, pas de scintillement : le motif ne dépend que de la position). Bords plus flous.
- Flaques et neige : toujours lues comme avant (creux des traces d'abord).
- `DrawCheminAplats` (rendu aplats, Maj+F11) : **inchangé**.
- Les constantes réglables restent des placeholders F5, nommés et commentés.

### Passerelle et lampions (`visuals/DecorLayer.Franchissements.cs`, `visuals/OuvragesLisiere.cs`)
- Déclarer la recette `lisiere_lampion` dans `OuvragesLisiere` (constante + tableau `Recettes`, même
  chargement que les autres pièces via `PiecesSol.JeuDe`).
- Poser **un lampion à chaque bout** de la passerelle (sur la sole de berge, à côté du tablier ; un seul
  côté ou les deux : choix au rendu, annoncé dans le compte rendu), même règle « côté caméra →
  `OuvragesDevant` » que les autres pièces.
- La passerelle recuite au ② (deux garde-corps) se charge sans changement de code ; vérifier la capture.

### Marches en dormance
- `PosesFranchissement` (ligne `else if (s.Motif == Motif.Falaise) PosesMarches(…)`) ne
  pose plus de marches. Avec le ①, le chemin n'arrive plus côté falaise ; garder un **garde-fou** : si
  malgré tout le bord du chemin est une falaise (état ancien, banc forcé), ne rien poser et ne pas peindre
  le chemin sur le plateau. `PosesMarches`, `VoleeCm`, `MarchesDevantFaceCm`, `RMarches` **restent**, avec
  un commentaire « DORMANT depuis D157 : marches abandonnées au F5 du 2026-12-16, chemin jamais côté
  falaise » (règle « conserver le code »). Mettre à jour l'en-tête du fichier (§ FALAISE).

## Vérification
`dotnet build Symbiose.csproj` vert. Captures VM (`tools/capture_vm.sh`, banc `chemin_riviere`) ×1, ×4, ×8,
**ouvertes avec Read** : piste qui se lit à peine (on la devine), traces interrompues, évasement discret,
passerelle à deux garde-corps + lampions aux deux bouts. Banc `chemin_falaise` : chemin côté rivière,
aucune marche. Monde `full` graine 42 (chemin ouest en friche) ×4 : raccord au jardin.

## Golden
INCHANGÉ `bce813af…` (vue seule).

## Ne PAS faire
Pas de rivière (④). Ne pas toucher la falaise. Ne pas toucher le rendu en aplats.
