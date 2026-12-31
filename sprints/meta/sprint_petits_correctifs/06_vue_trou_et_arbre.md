# 06 — Vue : le trou visible, le jeune arbre (golden INCHANGÉ)
**But** : point 3 de `docs/champs/sol/conception_trou_de_beche.md`, et l'achat du 03 à l'écran.
## À faire (C#)
1. **Le trou toujours visible** : chaque entrée de `trous` du snapshot est dessinée, bêche en main ou non, au-delà du zoom ×1. Un calque de sol neuf dans `visuals/`, sous 300 lignes, forme de `ParoisTrou.cs` (losange, deux parois du fond), sans racines ni fils : pas de `coupe` demandée au moteur. La hauteur des parois suit la profondeur ouverte (3ᵉ champ). Bêche en main au survol : `ParoisTrou` prend la place, comme aujourd'hui.
2. **L'eau dedans** : la flaque (`PuddleLayer`) se voit au fond du trou, pas dessous.
3. **Le tas** : chaque entrée `[r, c, cm]` de `tas_de_terre` du snapshot (04 c), haute de ses `cm` ; pas `[r_tas, c_tas]`, qui ne dit que la dernière pelletée. La trace de terre rejetée (`TracesSolMotifs`) dure six semaines : éviter le doublon.
4. **Magazine** (`world/MagazinePanel.cs`) : les 13 jeunes arbres dans leur propre section, noms français (`NomObjet`). Le colis à la boîte et l'arbre en pot se voient ; vérifier qu'un arbre de 2 ans tient dans le dessin du pot, et que « repiquer » le met en terre.
5. Le dessin ne se refait que si le registre, le palier ou la vue change.
## Preuve
`dotnet build` propre. Captures `tools/capture_vm.sh` à ×4, ×8, ×16 : trou frais avec son tas, trou plein d'eau sur argile, trou à moitié comblé, arbre en pot près de la boîte, le même en terre. Les relire d'un œil neuf : voit-on un trou, et où est sa terre ? Compter les prises de texture si un shader change (`tools/seize_prises.c`).
## Points F5 pour Nico
Le trou se lit-il à ×4 ? Le tas ressemble-t-il à de la terre ? Le rythme de l'effondrement plaît-il ? Le refus devant un gros arbre est-il bien ? Le clic tombe-t-il juste sur les hauteurs ?
