# ④ Vue Godot — la pièce de l'appentis + banc + clôture (sprint INTÉRIEUR APPENTIS, D166)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§①②③), `docs/rendu/splatting/conception_interieurs_splats.md` §1-§4, §6.
Vue C# seule (+ banc). Golden **INCHANGÉ**. Filet : `dotnet build Symbiose.csproj`. F5 visuel = Nico.

## Objectif
Clic sur l'appentis au jardin OU onglet « Appentis » → la PIÈCE plein écran (I1, I2, I4) : objets à leur place,
silhouettes, bulle au survol, menu au clic, pause.

## Contexte vérifié (2026-12-20)
- Aujourd'hui : `world/WorldView.Appentis.cs` `ClicSurAppentis` → `OuvrirConsultation("Appentis")` ; un clic SUR un
  outil couché sous l'abri le prend (FINITIONS INVENTAIRE ②) — à garder. L'onglet est bâti dans `world/WorldView.Hub.cs`
  (`OngletVoix("Appentis", new AppentisPanel …)`) ; `world/AppentisPanel.cs` = texte seul.
- `world/ConsultationPanel.cs` gère la pause par onglet et restaure l'état d'avant (patron à suivre pour la pièce).
- Composition d'un outil selon son état : `visuals/OutilNode.cs` (manche/moignon, tête nette/émoussée, rouille =
  teinte `metal`) — réutiliser la logique (extraire une aide partagée si besoin, pas de copie).
- Lecture des pièces au grain d'art : `visuals/CielSplats.cs`. Actions déjà au pont : `SimBridge` saisir/prendre (voir
  ce qu'utilise le « Prendre » d'`AtelierPanel`), `affuter`, `ranger_outil` (+ `lieu` depuis le ①).

## À faire
1. **Nœud de pièce générique** (ex. `world/PieceInterieure.cs` + une TABLE DE PLACES par lieu, ex.
   `world/PlacesAppentis.cs`) : CanvasLayer plein écran, image composée au grain 1 px d'art = 4 px écran, Nearest,
   centrée (bandes de fond si l'écran n'est pas 16:9). Redessin au changement du bloc joueur SEULEMENT. Conçu pour
   être repris par l'atelier (sprint 2) : la table de places et le décor sont des paramètres.
2. **Places** (I5, plan du doc §3) : une place fixe par objet ; mur = sécateur, greffoir, coupe-branches, serpe,
   scie ; râtelier = bêche, grelinette, pioche ; billot = hache ; sol droit = broyeur, arrosoir, feuilles ; gauche =
   bottes de fagots empilées (une par fagot, ordre stable par id ; au-delà de la place disponible, la pile s'arrête
   et la bulle du tas le dit), bois mêlé, osier ; étagère = pierre, pots, paniers, voile, tuteurs. Objet inconnu de la
   table (ex. brouette d'un sprint futur) : ignoré proprement (journal), jamais de plantage.
3. **Silhouettes** : outils mur/râtelier/billot POSSÉDÉS mais pas à l'appentis → masque de la pièce re-teinté sombre.
   Jamais possédé → rien. Gros objets au sol absents → place vide.
4. **Survol** : surlignage léger + bulle en mots (pont uniquement ; seuls textes C# admis : les verbes du menu et les
   lieux « au jardin / en main / porté / à l'atelier / dans son colis » s'ils ne viennent pas déjà du pont — préférer le
   pont s'il les a).
5. **Clic** → menu : outil rangé ici → Prendre, Affûter (si émoussé) ; silhouette d'un outil sur soi → Ranger ici
   (`lieu: "appentis"`) ; sinon rien. Réponse du pont → message bref + snapshot joint appliqué au monde (patron
   `AtelierPanel.SurReponse`) → pièce redessinée. « Prendre » ferme la pièce et arme le geste (patron `SurPris`).
6. **Pause** comme les onglets ; fermer par Échap / clic droit hors objet / bouton discret.
7. **Accès** : `ClicSurAppentis` ouvre la pièce (hors clic sur un outil couché, inchangé) ; l'onglet « Appentis » du
   hub ouvre la même pièce (le contenu texte `AppentisPanel` n'est plus affiché — ne pas supprimer le fichier, règle
   « conserver le code » : le laisser non branché avec un commentaire).
8. **Banc VM** : option de `tools/capture_vm.sh` (ex. `--interieur appentis`) qui ouvre la pièce dans 3 états
   (vide de départ ; plein : tous outils + stock gros ; mêlé : outils ailleurs → silhouettes, un rouillé, un émoussé,
   un manche cassé) via ops debug existantes ou neuves du pont, captures → `planche/piece_*.png`. LIRE les images.
9. **Clôture** : `00_etat.md` §④ + **§F5** checklist exhaustive (accès ×2, places, silhouettes, bulles, menus,
   Prendre/Affûter/Ranger ici, pause, fermeture, grandes résolutions) ; LDC via `tools/compte_ldc.py` (aucun fichier
   > 400 ; sinon `/refactor`) ; `DETTE.md` (D166 : appentis CLOS côté code) ; `BACKLOG.md` ; `journal`.

## Ne PAS faire
Pas de changement moteur (sauf op debug de banc, golden-neutre) ; pas d'atelier (sprint 2) ; pas de dehors (D179).

## Vérifier
Golden `bce813af…` ; build vert ; images de banc lues.
