# ⑤ Chemin en terre + franchissements + saisons + bord du jardin sans vert uni

Lire d'abord : `CLAUDE.md`, `00_etat.md`, la conception (R2, R3, R5), puis `visuals/DecorLayer.Chemin.cs`,
`world/WorldView.Boite.cs` (`PoserChemin`), `world/WorldView.TapisSol.cs` (`PoserAllees`),
`world/WorldView.cs` (~l. 208 `SetDefaultClearColor(FondChemin)`), `visuals/DecorLayer.cs` (frontière
sinueuse : `DepthCm`, `AmplitudeCm`, `EdgePoint`), et ce que le ③ a livré (couche sol de lisière).

## A. Chemin en terre (R2)
- Remplacer les `Bande()` unies par le **sol de lisière en matériau** (mécanique du ③) : terre battue
  (`terre_fine`, palette « terre battue » du ②), **ornières** palette « ornière » (légèrement en creux = tons
  bas, pour que les flaques s'y logent), bande centrale `herbe_rase`. **Bords irréguliers** : largeur qui
  ondule un peu (hash/ondulation déterministe) + herbe haute du kit qui déborde sur les bords.
- Ancienne bande conservée derrière l'interrupteur splats.
- **Raccord au jardin** : jamais peint sur une tuile simulée. Vérifier au code si le quad des allées
  (`PoserAllees`) atteint le bord au droit du chemin : si oui, le chemin s'y raccorde (s'évase jusqu'au
  gravier) ; sinon il s'évase jusqu'au bord des tuiles.
- **Franchissements** : si le secteur du chemin est une `riviere` → le chemin est peint jusqu'à la berge des deux
  côtés et une **passerelle** (②, variante de portée la plus proche de la largeur du lit à cette abscisse) enjambe
  l'eau, dans l'axe du chemin ; si c'est une `falaise` → **marches taillées** (②) au droit du chemin dans la
  roche. Graines : chemin côté rivière 15 (est) / 17 (ouest), côté falaise 2 (ouest) / 4 (est).
- Arbres/sous-bois déjà exclus de la bande (`SurChemin`) : vérifier que les touffes du kit le sont aussi sur la
  bande de roulement (elles restent sur les bords).

## B. Saisons (R3, vue seule)
- **Flaques** dans les ornières pendant la pluie (`MeteoPlantes.Pluie`) : même logique « creux d'abord » que
  `tapis_eau.gdshaderinc` si la couche de lisière passe par un shader de tapis ; elles sèchent après l'épisode.
- **Neige** sur le chemin et le lit hors eau (`MeteoPlantes.SnowRaw`), cohérente avec la neige du jardin et du
  quad des allées (`TapisSol.SetNeige`).

## C. Bord du jardin sans vert uni (R5)
Le fond de fenêtre (`Palette16.GazonChemin`) apparaît en aplats là où ni tuiles, ni allées, ni lisière ne
couvrent : la frontière sinueuse de la lisière (±`AmplitudeCm`) découvre des liserés entre le rectangle des
tuiles et le décor, coins compris (captures : graine 7 rivière sud près du « S » ; graine 42 ×0,5 tout le tour).
Le sol de **chaque secteur** (son tapis du kit : prairie, ourlet de forêt, friche, pierrier ; pour la rivière, le
haut de berge) doit couvrir **jusqu'au bord des tuiles**, coins inclus (attribuer chaque coin à un secteur
voisin, déterministe). Choisir au code entre étendre le tapis du secteur vers l'intérieur jusqu'au rectangle
des tuiles, ou une sous-couche « sol de lisière » sous le décor ; la frontière sinueuse reste un effet du
décor (arbres/ourlet), pas un trou. Ne pas changer la couleur de fond elle-même (elle sert aussi au-delà).
Critère : sur les captures ×0,5, ×1, ×4 autour du jardin (graines 42 et 7, 4 orientations `-r`), **aucun pixel
`GazonChemin` visible dans le monde**.

## Vérification
Captures ×1/×4/×8 : graine 42 (chemin ouest, friche), 17 (chemin sur rivière), 2 (chemin sur falaise) ;
`-m "Pluie prolongée"` (flaques), neige si un moyen de la forcer existe (`-m`). Ouvre les PNG avec Read.

## Golden / build
Golden INCHANGÉ. `dotnet build` vert.

## Ne PAS faire
Ne pas peindre sur les tuiles simulées. Pas de modif moteur. Fichiers ≤ ~300 LDC.
