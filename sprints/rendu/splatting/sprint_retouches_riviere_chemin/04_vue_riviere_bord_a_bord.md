# ④ Vue : rivière d'un bord de carte à l'autre + confluence (C#)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_retouches_riviere_chemin.md` §4.

## Constat (vérifié au code le 2026-12-16)
- Les secteurs ne couvrent que `u ∈ [0, WorldCm]` (`DecorLayer.EdgeMonde`) ; `RubanLit`
  (`visuals/DecorLayer.Riviere.cs`) boucle sur `u` de 0 à `WorldCm`, les berges et le tapis aussi.
- Les **carrés de coin** sont des aplats de fond (fin de `DrawAssise`, `visuals/DecorLayer.Patchwork.cs`),
  de `FondCm` = 3600 cm de côté. La rivière s'y arrête net.
- Axe du lit : `AxeLit(s, u)` (`DecorLayer.Eau.cs`) ; aval tiré par `(s.SeedSecteur >> 7 & 1)` dans `RubanLit`.

## Objectif
1. **Prolonger** chaque rivière (splats seulement) dans les deux coins : `u` de `−FondCm` à
   `WorldCm + FondCm`, à sa distance d'axe (parallèle au bord, donc jamais dans le jardin) : ruban de lit
   + eau, berges (galets, roseaux, herbe du kit), dans le bon lot (le coin côté caméra passe-t-il « devant » ?
   appliquer la même règle que le reste du secteur). Si `AxeLit` n'est pas défini hors `[0, W]`, le
   prolonger de façon continue (pas de cassure au raccord). Le ruban doit être **dessiné par-dessus
   l'aplat de coin** (vérifier l'ordre de dessin / le lot).
2. **Confluence** : pour deux secteurs `rivière` voisins (qui partagent un coin), rang déterministe au hash
   (`SeedSecteur`) : le mieux classé est prolongé jusqu'à `FondCm` ; l'autre s'arrête **sur l'axe** du
   premier dans le coin (pas de croisement en X ; berges ouvertes à la jonction, pas de berge en travers de
   l'eau). L'**aval de l'affluent est forcé vers la confluence** (surcharge du tirage au hash pour lui) ; la
   principale garde son aval. Rivières opposées = deux complètes. Rivière moins bien classée que ses deux
   voisines (3-4 rivières) : s'arrête aux deux confluences (bras), accepté. Calculer ce classement **une
   fois** à la construction de la maille (pas dans une boucle de dessin).
3. Ouvrages (seuil, rigole, restes), chemin, mare de lisière : **inchangés**, toujours dans `[0, W]`.
4. Rendu en aplats (`SYMBIOSE_SPLATS=0`) : **inchangé**.

## Vérification
`dotnet build Symbiose.csproj` vert. Graines (trouver au script avec `fields.peripherie.generer_ceinture`) :
une à 1 rivière, une à 2 rivières **adjacentes**, une à 2 **opposées** ; captures VM ×0,5 (cadre entier)
et ×4 au coin, **ouvertes avec Read** : rivière continue jusqu'au bord du cadre, jonction propre, courant
de l'affluent vers la principale, rien dans le jardin. Mesurer le temps de construction de la maille ×4
avant/après [VM, n à indiquer].

## Golden
INCHANGÉ `bce813af…` (vue seule, aucune modif Python).

## Ne PAS faire
Pas de relief, pas de méandre neuf (D158). Pas de modif moteur ni pont. Ne pas retoucher la falaise.
