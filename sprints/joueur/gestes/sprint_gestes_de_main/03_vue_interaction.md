# ③ Vue — clic bref, clic maintenu, glisser : la force de la main

Conception : `docs/joueur/outils/conception_bornes_outils.md` §3.1, §3.4. C# seul.
Golden **intact**. Filet : `dotnet build Symbiose.csproj`. F5 = Nico. Prérequis : ② (protocole
exact dans `00_etat.md`).

## Contexte (à revérifier, lignes indicatives)
- Contrôles : `world/WorldView.Controls.cs` (clic gauche → `ClicSur*` puis `TryAction`),
  dispatch `world/WorldView.ActionDispatch.cs`, picking `WorldView.ActionPicking.cs`,
  curseur `world/WorldView.Curseur.cs`, icônes de main `visuals/icones/IconesMain.cs`,
  `AnimsMain.cs`. Clignotement rouge de refus : posé au sprint A (③) — réutiliser.
- Debug : les overlays debug existent (F6 heatmaps, `FieldOverlay`) — suivre la convention
  d'interrupteur debug du projet pour l'arc.

## À faire (intention)
1. Main armée : **clic bref sans glisser** sur une plante → `pincer` à la position ; au survol,
   la **pointe** de jeune pousse la plus proche s'allume (pas le bourgeon).
2. **Clic maintenu** : la force monte avec la durée (courbe et durée pleine = placeholders F5,
   constantes nommées), plafonnée à 1. **Glisser** pendant le maintien = tirer ; relâcher envoie
   `tirer` avec la force et la cible saisie à l'appui (segment sous la souris ou collet). Maintenu
   puis relâché sans glisser = annulé (rien envoyé). Échap / clic droit annulent.
3. Refus `borne` : clignotement rouge (geste + cible), dès l'appui si le pont l'expose, sinon à la
   réponse.
4. **Arc de force** autour du curseur : DEBUG uniquement (jamais en jeu normal).
5. États intermédiaires de la main et tension de la plante : brancher des points d'accroche
   (état de force 0-4) consommés par ④ ; en attendant, repli simple sans barre.

## Ne PAS faire
Toucher au moteur/pont. Afficher un chiffre ou une barre en jeu normal (philo #5).

## Fin de tronçon
Build vert, `00_etat.md` (points d'accroche pour ④), commit.
