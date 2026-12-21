# ④ Vue Godot — la pièce de l'atelier (sprint INTÉRIEUR ATELIER, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§①-③ : clés de pont, places), conception §3-§5,
`sprints/rendu/splatting/sprint_perspective_interieurs/00_etat.md` §④ (tables de places, banc). Vue C#. Golden **INCHANGÉ**.

## À faire
1. **Table de places** (ex. `world/PlacesAtelier.cs`) sur le nœud de pièce : outils de jardin (présents / silhouette /
   rien, comme l'abri) ; objets d'établi possédés à leur place, absents = place vide ; outils d'atelier en décor (bulle).
2. **Menus** (aucune règle côté vue, le moteur juge et répond en mots) : outil rangé ICI → Prendre, Affûter (pierre /
   meule : choix si les deux), Dérouiller (si brosse et rouillé), Huiler (si huile et manche), Emmancher (si étau ;
   choix du fagot) ; silhouette d'un outil sur soi → Ranger ici (`lieu: "atelier"`) ; **établi** → Construire (panier,
   tuteurs : fagots qui conviennent), Démonter l'atelier (confirmation). Toutes les actions envoient **`q = 1`** (les
   mini-jeux arrivent au sprint suivant : laisser un point d'entrée unique « action → mini-jeu → q »).
   Reprendre les appels et messages de `world/AtelierPanel.cs`.
   **Chaque outil et chaque objet d'établi est sélectionnable** (Nico, 2026-12-21, même règle et même tolérance de clic
   que l'abri) ; bêche au manche cassé → « Emmancher » depuis son propre menu, sans passer par une liste.
3. **Accès** : Atelier BÂTI → clic sur le bâtiment (`world/WorldView.Atelier.cs`) et onglet ouvrent la pièce ; NON
   bâti → page texte actuelle (`AtelierPanel` gardé). Absorbe D178 (b).
   Atelier bâti : **plus d'outils rangés couchés dehors** sous l'avant-toit (Nico, F5 du 2026-12-21, même règle que
   l'abri) — dessin débranché, code gardé ; ils se voient et se prennent dans la pièce.
4. **Banc** `--interieur atelier` (bâti, établi vide / plein / mêlé + menu) → `planche/piece_atelier_*.png`. LIRE.
5. **Clôture** : `00_etat.md` §④ + **§F5** exhaustive ; LDC ; `DETTE.md` (D185 : sprint 3/4 ; D166 CLOSE côté code ;
   D178 (b) fermée) ; `BACKLOG.md` ; journal.

## Ne PAS faire
Pas de moteur ; pas de mini-jeu ; ne pas supprimer `AtelierPanel` ; pas de dehors (D179).

## Vérifier
Golden `bce813af…` ; build vert ; images lues.
