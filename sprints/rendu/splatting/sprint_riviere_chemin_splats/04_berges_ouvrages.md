# ④ Berges densifiées + ouvrages d'eau visibles

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§REPRISE : ce que ①-③ ont livré), la conception (R1), puis
`visuals/DecorLayer.Eau.cs` (état après ③), `visuals/DecorLayer.Pont.cs` (lecture du bloc ceinture),
`visuals/DecorLayer.KitSplats.cs`.

## Objectif
1. **Berges** : galets, roseaux (`lisiere_roseau`), herbe haute du kit plus denses le long du lit (bord d'eau
   = roseaux/galets, haut de berge = herbe haute), semés au hash déterministe comme le reste du kit. La
   ripisylve (forêt voisine d'une rivière) reste inchangée.
2. **Ouvrages** — lire dans le bloc ceinture du snapshot `ouvrage`, `ouvrage_rompu`, `annees_depuis_rupture`
   (① ; absents d'un vieux snapshot → rien) et `ligne_eau` :
   - `ouvrage == "endiguer"` → **seuil de pierres** (②) en travers du lit, à une abscisse déterministe du
     secteur (hash), côté aval ; fascines aux extrémités ; l'eau en amont du seuil est déjà élargie par
     `FacteurLit` — vérifier que la transition reste lisible (pas de marche de largeur absurde).
   - `ouvrage == "deriver"` → **rigole** : un court bras d'eau (même shader/lit que le ③, plus étroit) qui
     quitte le lit vers l'extérieur de la ceinture, bordé de pieux/fascines.
   - **Mare creusée en lisière** : secteur NON rivière avec `ligne_eau > 0` (`porte_eau`, `creuser_secteur`) →
     une mare (même shader eau, bord vase, galets/roseaux) dont la taille croît avec `ligne_eau`, position
     déterministe dans le secteur, hors chemin (`SurChemin`). Vérifier d'abord ce que la vue dessine déjà dans
     ce cas (peut-être rien) et ce que `FacteurLit` fait pour un non-rivière.
   - `ouvrage_rompu` → **restes** (②) à l'emplacement de l'ouvrage, estompés selon `annees_depuis_rupture`
     (moins de pièces, puis plus rien) — pas d'alpha : on retire des pièces.
3. Le décor se reconstruit quand ces clés changent (ajouter les clés au test d'égalité de `DecorLayer.Pont.cs`
   ~l. 89, sinon un ouvrage posé ne se verrait qu'au prochain changement de palier).

## Vérification
Banc : un monde graine 7 avec gestes `endiguer`/`deriver` joués via le pont (l'automate ou un banc Python du
registre `BANCS` ; si aucun moyen simple, ajouter un banc minimal « ouvrages » — sans toucher la sim) ;
capture ×1/×4/×8 ; ouvre les PNG avec Read. Rupture : avancer en turbo (`-T`) au-delà de
`OUVRAGE_RUPTURE_ANS`, ou banc qui pose `ouvrage_rompu` directement.

## Golden / build
Golden INCHANGÉ. `dotnet build` vert. Un banc Python neuf ne doit pas toucher le smoke.

## Ne PAS faire
Pas de chemin (⑤). Pas d'effet écologique. Ne pas lancer `test_epaisseur_500ans`.
