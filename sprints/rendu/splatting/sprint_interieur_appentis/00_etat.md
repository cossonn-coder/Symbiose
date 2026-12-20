# Sprint INTÉRIEUR APPENTIS (D166, 1ᵉʳ sprint) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/rendu/splatting/conception_interieurs_splats.md`. Suite :
`sprints/rendu/splatting/sprint_interieur_atelier/` (2 tronçons). Golden `bce813af…` **intact à tous les tronçons**.
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Décisions clés (Nico, 2026-12-20 ; détail §2 du doc)
- I1 vue DE FACE ; I2 la pièce REMPLACE le texte (bulle au survol, menu au clic) ; I3 appentis puis atelier (abri,
  poulailler plus tard) ; I4 accès = clic au jardin OU onglet ; I5 rangement de bon sens (petits outils au mur avec
  silhouette, gros objets au sol, étagère/billot/râtelier) ; I6 lumière fixe, pas de dehors (→ D179).
- Seul changement moteur : `ranger(..., lieu=None)` (①).
- Grain 1 px d'art = 4 px écran, pièce ≈ 480×270 px d'art ; porte de cuisson ≤ 30 min CPU [VM] par pièce.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — ranger à un lieu choisi, pont +1 patch | **FAIT** 2026-12-20 (pont 0.6.43, golden intact) |
| ② | `02_cuisson_decor_outils.md` — décor en panneaux + 11 outils debout de face | **FAIT** 2026-12-20 (golden intact, build vert) |
| ③ | `03_cuisson_stock.md` — fagots, osier, bois mêlé, feuilles, objets d'étagère | **FAIT** 2026-12-20 (golden intact, pas de C#) |
| ④ | `04_vue_piece.md` — nœud de pièce générique, places, silhouettes, bulles, menus, banc, §F5 | **FAIT côté code** 2026-12-20 (golden intact, build vert, F5 attendu) |

## Mesures / verdicts
- **①** : `sim/outils_objets.ranger(..., lieu=None)` — `lieu` ∈ `RANGES` ; `atelier` refusé (« pas d'atelier bâti »)
  s'il n'est pas bâti ; `appentis` toujours accepté (c'est déjà le lieu par défaut de tout monde, opt-in
  `appentis_lieu` ou non) ; refus AVANT dépense. Pont `ranger_outil {outil?, lieu?}` (type invalide → erreur).
  Bloc joueur : `outils[*]` avait déjà id/lieu/etat (mots) ; pots/voile/composteur SONT des objets (livrés par
  colis) ; manquaient les possédés SANS objet → clé neuve `player.materiel_possede` = [noms] (tuteurs construits,
  girouette ; `OO.possedes_sans_objet`). Pont **0.6.43**. Test `tests/test_ranger_lieu.py` 14/14 ; suites
  outils vertes ; golden `bce813af…` intact.

- **②** (pure cuisson, golden `bce813af…` intact, `dotnet build` vert — seul `.cs` touché : miroir `SplatRangement`) :
  - **Échelle retenue : palier Z = 2,66** (pas ×8 : à ×8 1 cm = 4,41 px → 1 324 px de large). À 2,66 : 1 cm =
    1,467 px d'art, 300 cm = 440 px, cadre 480 × 270 px = 327 × 184 cm ; planches `*_x2_66.png`, lues à 1 texel =
    1 px d'art, agrandies ×4 par la vue. Constantes dans `tools/splat/recettes/interieur.js` (Z, PX_CM, SOLEIL,
    repère scène cm : x droite, y haut, z vers l'œil, origine = centre du cadre). ③ et l'atelier les reprennent.
  - **Famille `interieur`** → `assets/splats/interieur/` (ajoutée à `lib/rangement.js` ET `visuals/SplatRangement.cs`).
  - **Décor** `interieur_appentis` : 9 poses = panneaux, TOUTES à l'attache = centre du cadre ; ordre de pose
    (manifeste `notes.ordre`) : mur → toit → sol → planche → etagere → ratelier → billot → pierre → objets/outils →
    **cadre** (poteaux + sablière, devant tout). Couches `bois, terre, metal, pierre, ecorce, bout`. Sol et pan vus
    en raccourci (plans inclinés de 20°). Mobilier dans `recettes/interieur_meubles.js` (réutilisable à l'atelier).
  - **Table des places** = `notes.places_cm` / `notes.places_px` du manifeste (source unique : les crochets et
    encoches sont sculptés aux x de cette table). Outils : crochets y 27 cm (coupe-branches, scie, serpe, sécateur,
    greffoir), râtelier (pioche, bêche, grelinette, bout du manche au sol), sol (arrosoir, broyeur), hache sur le
    billot. Places ③ PROPOSÉES (pots, paniers, voile, tuteurs sur l'étagère ; fagots, bois mêlé, osier, feuilles).
  - **Outils de face** `interieur_outil_<nom>` (11) : fabrique `recettes/interieur_outil.js` qui RÉUTILISE
    `outil_formes.js` (aucune forme dupliquée) par un `P`/`S` qui rotent le repère de la forme (et détassent
    l'OBLIQUE). Mêmes poses/couches qu'au sol. Orientations : `pendu` (manche en haut), `ratelier` (tête en haut),
    `debout`, `plantee` (hache, taillant dans le billot, manche à gauche à 30°). **Attache = ancre** (`notes.ancre_cm`,
    `notes.attache`) : crochet / bout du manche au sol / pied / fil du taillant. Manche cassé = la tête reste à sa
    hauteur (tenue par le râtelier ou le crochet), le moignon dessous.
  - **Temps** [VM, n=1, charge 1,6-2,5 hors cuisson, `-P 12`] : 43 prises, **64 min CPU** au total, ~8 min murales ;
    pièce la plus chère = **mur 7,1 min CPU** (porte 30 min tenue) ; autres panneaux 3,4-4 min ; outils 8 s-1,7 min.
    Leçon : grain d'une boîte = sa dimension MÉDIANE (sur l'épaisseur : > 2 min de sculpture pour le seul mur), tubes
    ≥ 1,5 mm. Coût photo ∝ pixels de la toile (~40 µs/px suréchantillonné), pas aux splats.
  - **Poids** : `assets/splats/interieur/` = **71 742 o** (36 fichiers ; PNG 38 555 o). Planche
    `planche/decor_outils.png` 83 136 o.
  - **Vérif à l'octet** : `outil_secateur` recuit (4 vues, ×0,5 → ×8) = identique à `assets/` (59 fichiers).
  - Planche : `node tools/splat/controle_interieur.js sprints/rendu/splatting/sprint_interieur_appentis/planche/decor_outils.png`.
    Lue : échelles cohérentes (sécateur ≈ 32 px = 22 cm, bêche ≈ 147 px), outils reconnaissables, lumière homogène.
  - **Écarts au kickoff** : palier 2,66 au lieu de ×8 (prévu par le kickoff) ; soleil re-réglé plus rasant après la
    1ʳᵉ lecture (trop frontal : tout en clair/éclat) ; poteau central de l'appentis omis (il masquerait la planche :
    « 4ᵉ mur » de théâtre) ; la hache plantée pose son taillant SUR le billot (pas enfoncé : la vue la dessine après).
  - **Pour ④** : le broyeur (devant le râtelier) masque le bas des manches ; la pioche est ~3 cm sur le coin de la
    bêche — lisible à la planche, à juger au F5. Rampes de la planche = témoins, la palette par couche vient de la vue.

- **③** (pure cuisson, golden `bce813af…` intact, aucun `.cs` touché) — 5 recettes, famille `interieur`, palier 2,66,
  soleil et repère de `recettes/interieur.js`, **attache = PIED** de chaque objet (milieu du dessous) → la vue pose
  l'attache sur `notes.places_px[…]` de `interieur_appentis` (places ③ du ② gardées telles quelles) :
  - `interieur_fagot` : **10 poses** `<grosseur>_<droit|tordu>` ; couches `bois, bout, lien`. **Le pont a 5 mots de
    grosseur, pas 3** (`_grosseur` : brin / doigt / manche / poignet / cuisse, table `notes.grosseur_mots`) → kickoff
    corrigé. vert/qui sèche/sec = teinte de `bois`+`bout`. `notes.hauteur_cm[grosseur]` = pas d'EMPILEMENT des bottes
    à la place `fagots`. court/long NON dessiné (longueur visuelle fixe 56 cm, la place fait ~54 cm).
  - `interieur_osier` : 1 pose `botte` (124 cm debout contre le mur, tête en gerbe) ; couches `osier, lien`. Sert
    aussi aux fagots dont le texte commence par « osier, » (le pont les range parmi les fagots).
  - `interieur_bois_mele` / `interieur_feuilles` : poses `petit, moyen, gros`. **Mots → tailles** (`notes.taille_de`,
    sur le mot de `quantite_en_mots`, après le « — » pour le bois mêlé) : une pincée, une poignée → petit ; une
    brassée → moyen ; un panier plein, une pleine charretée → gros. encore solide / vermoulu = teinte. Feuilles :
    couches `feuille, feuille_claire`.
  - `interieur_objets` : poses `panier, pots, voile, tuteurs` (une pièce chacun) ; couches `osier, pot, voile, bois,
    bout, lien` ; place = `notes.places` (panier → place `paniers` : la vue répète le panier `paniers` fois, décalé).
    Voile et tuteurs couchés EN PROFONDEUR (l'étagère n'a que ~16 cm entre places).
  - Briques communes (botte en spirale de Vogel, liens, coupes) : `recettes/interieur_stock.js` (non cuit).
  - **Temps** [VM, n=1, `-P 12`, charge 2,1 avant / 2,7 après] : 21 prises, **17,2 min CPU** au total, ~4,5 min
    murales ; plus chère = **osier 4,4 min** (cadre 130 cm de rayon, attache au pied) puis fagot `brin_tordu` 3,3 min
    — porte 30 min tenue partout. Leçon : coût ∝ brins fins (60 brins de 1 cm = 3 min, 5 rondins = 22 s).
  - **Poids** : 15 fichiers **30 852 o** (PNG 16 385 o). Planche `planche/stock.png` 117 755 o :
    `node tools/splat/controle_interieur_stock.js sprints/rendu/splatting/sprint_interieur_appentis/planche/stock.png`
    (ligne 1 = l'appentis composé avec tout le stock ; lignes 2-3 = toutes les poses, sécateur + bêche en étalon).
    Lue : échelles cohérentes (osier ≈ bêche), coupes claires visibles au bout gauche des bottes, panier/pots
    lisibles ; `cuisse_tordu` un peu pâteux ; voile lu comme « rouleau blanc » (spirale illisible à ce grain).
  - **Brouette / autres objets incarnés** : aucun au moteur à cette date (`brouette` n'apparaît qu'en commentaire de
    `sim/outils_objets.py`, « au sprint ④ » d'ATELIER & EAU) → rien de cuit ; la table de places du ④ doit tolérer
    un objet absent de la table.
  - **Pour ④** : empiler les fagots par `hauteur_cm × px_par_cm` (vert en haut = le dernier rangé ?) ; la pile de
    3 bottes déborde déjà sur l'osier et monte à mi-mur ; au-delà de ~4 bottes, plafonner ou décaler (à décider) ;
    tuteurs et voile se chevauchent un peu sur l'étagère.

- **④** (vue C# seule + banc, golden `bce813af…` intact, `dotnet build` vert, 0 avertissement) :
  - **Nœud générique** `world/PieceInterieure.cs` (CanvasLayer 10, ProcessMode Always, pause comme les onglets,
    échelle ENTIÈRE k = ⌊min(écran/480, écran/270)⌋ → 4 en 1920×1080, 5 en 2560×1440, bandes de fond ; survol =
    voile blanc translucide sur les SEULS pixels visibles de l'objet + bulle ; clic = menu ; Échap / clic droit
    hors objet / « ✕ » ferment ; redessin seulement si la clé du bloc joueur change). Contrat `IContenuPiece`
    (Cadre, Cle, Composer) → l'atelier n'écrira qu'une autre table. Chargeur `visuals/InterieurSplats.cs`
    (tons cuits PLATS : orientation 8 vérifiée sur décor/bêche/fagots → ton lu tel quel), toile
    `visuals/ToileInterieure.cs` (RGBA + tampon d'identités = hit-test au pixel, rampes = formule de la planche ②).
  - **Table** `world/PlacesAppentis.cs` : coordonnées LUES dans `notes.places_px` (pas dupliquées) ; outils rangés
    composés par les aides EXTRAITES d'`OutilNode` (`PoseManche`, `PoseTete`, `TeinteCouche` — plus de logique en
    double) ; silhouettes (mur/râtelier/billot) en `2a2226` ; composteur, girouette, tout id inconnu → 1 ligne au
    journal, ignoré. Accès : `ClicSurAppentis` et onglet « Appentis » (rappel `ConsultationPanel.SurOnglet`,
    différé) → `world/WorldView.PieceAppentis.cs` ; `AppentisPanel` non branché, gardé avec en-tête.
  - **Points tranchés au ④** : pile de fagots **plafonnée à 100 cm** (≈ 147 px, mi-mur ; au-delà la pile s'arrête et
    la bulle de la botte du HAUT liste « — empilés derrière — » + les mots du pont des autres) ; ordre = ids
    croissants, la plus ancienne en bas ; **paniers : 3 au plus**, décalés de 6 px ; vert / qui sèche (mi-chemin) /
    sec et vermoulu = base de couche ; osier = 1 botte si au moins un fagot « osier, » (bulle = leurs mots).
  - **Prescriptions corrigées** : `SimBridge.RangerOutil` n'avait PAS de `lieu` côté C# (le ① ne touchait que le
    pont) → paramètre optionnel ajouté. L'état des outils au pont est en CODES (`emousse`…) : la bulle les met en
    mots par `AtelierPanel.EtatEnMots`/`Lieu` (passés `internal`, mêmes phrases que l'onglet Atelier). Textes C#
    neufs : verbes (Prendre, Affûter, Ranger ici), « feuilles — … », phrase des paniers (reprise d'AppentisPanel).
  - **Banc** `tools/capture_vm.sh -b full --interieur appentis` (`world/WorldView.BancPiece.cs`, blocs plein/mêlé
    FORGÉS côté vue, vide = vrai pont) → `planche/piece_{vide,plein,plein_bulle,mele,mele_bulle,mele_menu}.png`.
    Lues : rendu identique à la planche ③ ; départ = sécateur + bêche en silhouette (au jardin), arrosoir absent ;
    mêlé : scie émoussée (menu Prendre/Affûter), serpe et hache rouillées, bêche au moignon, 4 silhouettes.
  - LDC [compte_ldc] : PlacesAppentis 216, PieceInterieure ~200, autres < 140 — tout 🟢.

## F5 (checklist, Nico)
1. Accès ×2 : clic sur l'abri au jardin → pièce ; clic sur un OUTIL couché sous l'abri → toujours « prendre » (inchangé).
2. Hub (clic maison) → onglet « Appentis » → la pièce s'ouvre à la place du conteneur ; à la fermeture on revient au jardin.
3. Pause : sim figée pièce ouverte ; pause d'avant restaurée (tester ouvert en saison ET en planification).
4. Places : chaque outil à son crochet / encoche / sur le billot ; arrosoir + broyeur au sol droit ; feuilles à droite ;
   osier, fagots empilés, bois mêlé à gauche ; pots, paniers, voile, tuteurs sur l'étagère.
5. Silhouettes : outil possédé ailleurs → ombre sombre à sa place ; jamais possédé → rien ; arrosoir/broyeur absents → vide.
6. Bulles : outil rangé (nom — état en mots), silhouette (nom — où il est), fagot (mots + quantité), tas, paniers, tuteurs.
   Pile au plafond : la botte du haut dit les fagots empilés derrière.
7. Menus : Prendre (la pièce se ferme, l'outil en main, son geste armé) ; Affûter (si émoussé, message du moteur,
   l'outil redessiné net) ; Ranger ici sur la silhouette d'un outil en main / porté (il apparaît à son crochet).
8. Refus du moteur (Vigueur…) : message bref en bas à gauche, pièce inchangée.
9. Fermeture : Échap (ferme d'abord un menu ouvert), clic droit hors objet, bouton « ✕ » en haut à droite.
10. Grandes résolutions / fenêtre redimensionnée : grain entier, image centrée, bandes sombres, clic toujours juste.
11. Ressenti : image très claire (tons 4 dominants, comme la planche ③) ; broyeur qui masque le bas des manches ;
    pioche sur le coin de la bêche ; voile « rouleau blanc » ; tuteurs/voile qui se chevauchent ; plafond de pile.

## REPRISE
①②③④ FAITS côté code, sprint CLOS côté code le 2026-12-20 (golden intact, build vert, F5 attendu — checklist §F5). DETTE.md, BACKLOG.md et journal (246) reportés. (D166 :
appentis CLOS côté code) / BACKLOG.md / journal par l'orchestrateur, puis `/sprint-auto sprint_interieur_atelier`
(l'atelier = une autre table `IContenuPiece`, mêmes `PieceInterieure`, `InterieurSplats`, `ToileInterieure`).
