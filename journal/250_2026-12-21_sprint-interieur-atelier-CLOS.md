# 2026-12-21 — Sprint INTÉRIEUR ATELIER clos côté code (D185, série 3/4)

`/sprint-auto sprint_interieur_atelier`. Détail, mesures et checklist F5 :
`sprints/rendu/splatting/sprint_interieur_atelier/00_etat.md`.

## ① moteur
Meule, étau, brosse, huile de lin, enclumette, lime : commandés au catalogue une fois l'Atelier bâti, livrés là. Actions neuves `derouiller` et
`huiler` ; `affuter` à la pierre ou à la meule (juste emploi) ; étau exigé pour emmancher. Chaque action reçoit une qualité `q`. Pont 0.6.45.

## ②③ cuisson
Décor de l'atelier (établi à gauche, fenêtre, crochets, râtelier, cinq outils d'atelier), sept objets d'établi et dix outils, chacun à sa place.

## ④ vue
- `world/PlacesAtelier.cs` (places) et `world/GestesEtabli.cs` (verbes, point d'entrée unique « action → mini-jeu → q », aujourd'hui q = 1).
- Atelier bâti : clic sur le bâtiment ou onglet → la pièce. En chantier : la page en texte, gardée. Plus d'outil couché dehors.
- L'établi est cliquable : construire, ranger ici ce qui n'a pas de silhouette, démonter (avec confirmation). Un objet posé dessus passe avant lui.
- Corrigé en route : un outil rangé à l'atelier n'était ni grisé « rangé » dans la palette, ni pris en armant son geste.
- Banc vert ; pièces de l'abri et de l'appentis identiques à l'octet. Emmancher, panier et tuteurs : seul le refus en mots a été vu, le succès est à
  vérifier au F5.

**Questions :** place du broyeur à l'atelier ; un démontage renvoie l'étau et la meule à l'abri, où rien ne les montre ; « Ranger à l'Atelier » de
l'inventaire range en fait à l'abri.

Dettes : D166 close côté code, D178 (b) fermée, D188 et D189 ouvertes au ①. Golden `bce813af…` intact, build C# vert. F5 en fin de série.
