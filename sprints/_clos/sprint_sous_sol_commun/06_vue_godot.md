# 06 — La vue Godot (golden INCHANGÉ)
**But** : Nico voit que les racines passent l'allée. C'est la seule chose visible de ce sprint, avec les semis au pied des arbres.

## À faire (C#, namespace `Symbiose`)
1. **Mode technique F6** (`visuals/FieldOverlay.cs`) : une entrée « racines » dans le cycle. Ce n'est pas une grille du serveur : le cycle (`CycleField`, `world/WorldView.Hud.cs`) suit la liste `fields` du pont,
   l'entrée s'ajoute côté vue et lit `parcelles`. Elle dessine les parcelles de la plante survolée, allées et ceinture comprises, d'autant plus opaques que la racine y est dense
   ou, à défaut du poids, d'une teinte unie. Un losange par cellule, projeté par `WorldView.WorldToScreen`. L'option `sous_sol` se donne à l'`init` (`core/SimBridge.cs`), donc avant que F6 soit ouvert :
   mesurer le poids ajouté au snapshot du monde `full` et le noter ; s'il est trop lourd, le signaler avant de changer de moyen.
2. **Info-bulle** (`world/WorldView.InfoBulle.cs`) : la faim n'est PAS calculée ici, elle arrive en mots du serveur (`vision_cmds.py`, `sim/voix_etres.py`) et par le signe de chlorose, déjà
   passés sur les nouvelles racines au 03. Rien à recalculer en C#. Vérifier qu'un arbre au bord n'est plus dit affamé pour cette seule raison. Aucun chiffre à l'écran hors mode technique.
3. Rien d'autre : la terre des allées garde son dessin.

## Preuve
`dotnet build Symbiose.csproj` sans erreur ni nouvel avertissement. Captures avec `tools/capture_vm.sh` : pommier au bord d'une allée, mode racines, paliers ×4 et ×8 ; les regarder et les ranger avec le sprint.
Fichiers sous 300 lignes de code ; `FieldOverlay` à scinder en `partial` s'il dépasse.

## Pour la recette (à recopier dans `00_etat.md`)
UC-1 : un pommier au bord, nourri depuis l'autre côté de l'allée. UC-2 : semer au pied d'un arbre.
