# ④ Vue Godot — l'abri et l'appentis en perspective (sprint PERSPECTIVE DES INTÉRIEURS, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§①-③ : noms de familles, ancres, places), conception §1-§3,
`sprint_interieur_appentis/00_etat.md` §④ (nœud de pièce, table de places, banc). Vue C#. Golden **INCHANGÉ**.

## À faire
1. **Chargement** : pièces posées par leur **ancre écran** du manifeste (plus d'attache « centre du cadre »
   uniforme) — adapter `visuals/InterieurSplats.cs` / `world/PieceInterieure.cs` sans casser le contrat `IContenuPiece`.
2. **Table de l'abri** (ex. `world/PlacesAbri.cs`) : outils `lieu == "abri"` présents à leur place ; possédés ailleurs
   → silhouette + bulle « où » ; jamais possédés → rien ; menus Prendre / Affûter (si émoussé ET pierre présente) /
   Ranger ici (`lieu: "abri"`).
   **CHAQUE outil présent est sélectionnable et ouvre son menu** (Nico, 2026-12-21) : tous, arrosoir au sol compris ;
   survol = nom + état. Les outils sont petits (greffoir ≈ 20 px d'art) : tolérance de clic autour de la silhouette, le
   plus proche gagne en cas de chevauchement (pioche / bêche). « Prendre » → outil en main + geste armé. Manche cassé →
   ligne « Emmancher » présente mais inactive, avec le lieu où cela se fait, en mots (le moteur exige l'atelier).
   Banc : vérifier par script que chaque outil répond au clic (un clic simulé par place).
3. **Table de l'appentis** (`world/PlacesAppentis.cs` réduite aux ressources + hache + broyeur) : bulles du stock
   comme D166 ; hache : Prendre / Ranger ici (`lieu: "appentis"` si le ① de l'abri l'a gardé ainsi — relire son §①).
4. **Accès** : clic sur l'abri au jardin + onglet « Abri » → pièce de l'abri ; clic sur l'appentis + onglet
   « Appentis » → pièce de l'appentis (remplace le chemin provisoire du sprint ABRI ②).
   **Plus aucun outil RANGÉ dessiné dehors** devant l'abri ni l'appentis (Nico, F5 du 2026-12-21 : « c'est bizarre, les
   outils rangés en dehors ») : ils se voient et se prennent dans la pièce. Retirer l'appel de dessin et le clic
   « outil couché » de ces deux bâtiments, garder le code (règle « ne jamais jeter »). Un outil POSÉ au jardin reste
   visible ; hache au billot et tas de bois de l'appentis (ouvert) restent visibles dehors.
5. **Banc** `tools/capture_vm.sh -b full --interieur abri|appentis` (états vide / plein / mêlé + bulle + menu) →
   `planche/piece_abri_*.png`, `planche/piece_appentis_*.png`. LIRE les images.
6. **Clôture** : `00_etat.md` §④ + **§F5** exhaustive (accès ×2 par pièce, pause, places, silhouettes, bulles, menus,
   perspective ressentie, grandes résolutions) ; LDC ; `DETTE.md` (D185 : sprint 2/4 clos côté code) ; `BACKLOG.md` ;
   journal.

## Ne PAS faire
Pas de moteur ; pas d'atelier ; ne pas supprimer `AppentisPanel` ni le code D166 supplanté.

## Vérifier
Golden `bce813af…` ; `dotnet build` vert, 0 avertissement neuf ; images lues.
