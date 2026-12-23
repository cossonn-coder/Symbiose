# 06 — La vue Godot (golden INCHANGÉ)
**But** : Nico voit que les racines passent l'allée. C'est la seule chose visible de ce sprint, avec les semis au pied des arbres.

## À faire (C#, namespace `Symbiose`)
1. **Mode technique F6** (`visuals/FieldOverlay.cs`) : une entrée « racines » dans le cycle. Elle dessine les parcelles de la plante survolée, allées et ceinture comprises, d'autant plus opaques que la racine y est dense
   ou, à défaut du poids, d'une teinte unie. Un losange par cellule, projeté par `WorldView.WorldToScreen`. Ouvrir le pont avec l'option `sous_sol` quand ce mode est actif, ou dès l'`init` si le poids mesuré du
   snapshot le permet : noter la mesure.
2. **Info-bulle** (`world/WorldView.InfoBulle.cs`) : la faim d'une plante se lit sur `nourriture`. Vérifier qu'un arbre au bord n'est plus dit affamé pour cette seule raison. Aucun chiffre à l'écran hors mode technique.
3. Rien d'autre : la terre des allées garde son dessin.

## Preuve
`dotnet build Symbiose.csproj` sans erreur ni nouvel avertissement. Captures avec `tools/capture_vm.sh` : pommier au bord d'une allée, mode racines, paliers ×4 et ×8 ; les regarder et les ranger avec le sprint.
Fichiers sous 300 lignes de code ; `FieldOverlay` à scinder en `partial` s'il dépasse.

## Pour la recette (à recopier dans `00_etat.md`)
UC-1 : un pommier au bord, nourri depuis l'autre côté de l'allée. UC-2 : semer au pied d'un arbre.
