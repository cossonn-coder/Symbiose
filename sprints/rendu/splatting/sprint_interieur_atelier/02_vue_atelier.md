# ② Vue Godot — la pièce de l'atelier + banc + clôture (sprint INTÉRIEUR ATELIER, D166)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_interieurs_splats.md` §4-§5, et
`sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md` §④ (nœud de pièce, table de places, banc).
Vue C#. Golden **INCHANGÉ**. Filet `dotnet build Symbiose.csproj`.

## À faire
1. **Table de places de l'atelier** (ex. `world/PlacesAtelier.cs`) sur le nœud de pièce générique : outils de jardin au
   mur/râtelier aux mêmes règles que l'appentis (rangés `atelier` = présents ; ailleurs = silhouette ; jamais possédés =
   rien) ; outils d'atelier en décor (bulle seule : textes de décor courts, en mots — s'ils n'existent pas au pont,
   des libellés C# fixes sont admis pour ce seul décor, à signaler).
2. **Menus** : outil rangé ICI → Prendre, Affûter ; silhouette d'un outil sur soi → Ranger ici (`lieu: "atelier"`) ;
   **établi** → Construire (panier, tuteurs : un choix par fagot qui convient, `player.appentis.fagots[*].recettes`),
   Emmancher (outil rangé ici au manche cassé/usé → choix du fagot), Démonter l'atelier (confirmation). Reprendre les
   appels et messages d'`world/AtelierPanel.cs` (aucune règle côté vue : le moteur juge et répond en mots).
3. **Accès** : Atelier BÂTI → le clic sur le bâtiment (`world/WorldView.Atelier.cs`, aujourd'hui
   `OuvrirConsultation("Atelier")`) et l'onglet ouvrent la pièce ; NON bâti → l'onglet garde la page texte actuelle
   (lettre, « Bâtir l'atelier au jardin… »). Absorbe D178 (b) : les outils rangés à l'atelier deviennent cliquables dans
   la pièce.
4. **Banc VM** : étendre l'option du banc de l'appentis (ex. `--interieur atelier`) : atelier bâti (debug Maj+F10 /
   op existante), 3 états comme l'appentis + menu de l'établi ouvert ; `planche/piece_atelier_*.png`. LIRE les images.
5. **Clôture** : `00_etat.md` §② + **§F5** exhaustive ; LDC (`tools/compte_ldc.py`, rien > 400) ; `DETTE.md` (D166
   CLOSE côté code, D178 (b) fermée) ; `BACKLOG.md` ; journal.

## Ne PAS faire
Pas de moteur ; ne pas supprimer `AtelierPanel` (il sert avant la construction) ; pas de dehors (D179).

## Vérifier
Golden `bce813af…` ; build vert ; images lues.
