# 2026-12-21 — Sprint PERSPECTIVE DES INTÉRIEURS clos côté code (D185, série 2/4)

`/sprint-auto sprint_perspective_interieurs`. Détail, mesures et checklist F5 :
`sprints/rendu/splatting/sprint_perspective_interieurs/00_etat.md`.

## ①②③ cuisson
Une caméra commune (œil 170 cm, point de fuite au tiers droit, fond à 75 %) ; décor de l'abri et de l'appentis ; 11 outils, la pierre,
les objets d'étagère et le stock cuits chacun à sa place ; pile de fagots cuite à trois niveaux.

## ④ vue
- `world/PlacesPiece.cs` (commun), `world/PlacesAbri.cs` (outils), `world/PlacesAppentis.cs` (ressources, hache, broyeur) ; objets posés par
  l'ancre de leur manifeste. L'ancienne table de face est gardée, débranchée (`world/PlacesAppentisFace.cs`).
- **Décision (Nico, F5 du 2026-12-21)** : plus d'outil rangé dessiné dehors, devant l'abri ni l'appentis (sauf la hache) ; chaque outil est
  sélectionnable et ouvre son menu. Clic tolérant à 6 pixels d'art.
- Clic sur le bâtiment ou onglet du hub → la pièce, pour les deux lieux.
- Banc : un vrai clic par objet, puis chaque outil pris et rangé au vrai pont (14 sur 14). Il a trouvé deux défauts datant de D166,
  corrigés : bulle courte écrite à la verticale, bulle qui avalait le clic sur l'objet voisin.

## ⑤ retouches
Hache plantée de 5 cm dans le billot, entaille portée par le décor ; roue du broyeur à rayons dans la pièce (celle du jardin garde son disque plein).

**Question :** le moteur range le broyeur à l'abri, la conception le place à l'appentis (la vue l'y dessine) ; la hache émoussée ne peut pas
être affûtée avant l'atelier. À trancher au sprint suivant.

Golden `bce813af…` intact, build C# vert. F5 en fin de série.
