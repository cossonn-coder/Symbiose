# Sprint RELIQUATS INVENTAIRE — état (D172)

Phase : **FIGÉ le 2026-12-18** — conception `docs/joueur/outils/conception_reliquats_inventaire.md`, prêt pour `/sprint-auto`. Source : F5 partiel du
2026-12-17 de `sprint_finitions_inventaire` (`sprints/_clos/sprint_finitions_inventaire/00_etat.md`
§Verdict F5). Petit sprint correctif, inséré avant `sprint_atelier_batiment`. Pas de DeepSeek.

## Diagnostic au code (2026-12-17, lecture seule)
- (a) curseur ≠ outil : `SuivreGesteCurseur` (WorldView.Curseur.cs) ne montre l'outil QUE si un
  geste qui le demande est ARMÉ. Or ramasser l'outil au jardin (`ClicSurOutil`, WorldView.Outils.cs)
  ne l'arme pas (seuls « Prendre » et le clic sous l'abri passent par `ArmerOutilPris`), et un clic
  gauche sur une case d'inventaire (CaseOutil._GuiInput) ne fait que glisser. → « tenir le sécateur »
  = main gantée. Cause la plus probable (banc : geste armé à la main). Usure lisible à ×2 : à vérifier.
- (b) ramassage : `ClicSurOutil` cède au geste si `PointeUnePlante` (corps STRICT : ellipse de
  couronne/bois) — mais le geste vise LARGE (`FindSegmentGlobal` pour tailler, `FindPlant(PickRadiusCm)`
  sinon). Clic près d'une branche/plante, hors corps strict, outil à < 15 cm → l'outil est pris.
  Le moteur ne ramasse jamais seul (`ramasser_pour` = automate seul).
- (c) hache : PAS un bug — `abattre` est un geste de PAYSAGE au SECTEUR (décision D-1 du sprint
  PÉRIPHÉRIE D73, WorldView.Peripherie.cs) : il rase un bord entier (1/4 de la ceinture). Depuis la
  lisière en splats (arbres individuels), le joueur attend un arbre.
- (d) panier : `capacite()` (sim/outils_objets.py) ne compte que des cases (2 +1 panier) ; aucune
  compatibilité contenant ↔ outil. Le 3ᵉ outil, quel qu'il soit, tombe dans la case panier.

## Décisions arrêtées (Nico, 2026-12-18)
- **Q1 hache** : la hache abat UN arbre, jamais une forêt. La lisière doit être découpée en
  arbres et plantes individuels distinguables. Constat code : aujourd'hui les arbres de lisière
  sont de la VUE pure (`visuals/DecorLayer.Arbres.cs`, nombre ∝ `densite_ligneuse` du secteur) ;
  le moteur ne connaît que 4 secteurs agrégés (ombre `occulteurs`, abri `obstacles_abri`,
  repousse `tick_repousse`). → individualiser = chantier moteur (vérité Python), hors
  sprint correctif : à sortir en dette/conception propre (proposé à Nico, cf. Q4).
- **Q2 panier** : on attend D164. Généralisation voulue : logique **contenants ↔ contenus**
  (panier = un contenant parmi d'autres ; arrosoir = contenant de liquide au choix : eau, eau
  savonnée, vinaigre…, déversé là où l'on clique). → à verser dans D164.
- **Q3 ramassage** : tout objet cliquable est **surligné au survol** (comme un plot) — signaler
  que l'action est possible. Cliquer l'objet le **ramasse s'il y a de la place**, sinon
  **animation : l'objet retombe** à sa place.

- **Q4 hache sur la lisière** : on la LAISSE telle quelle pour l'instant (rase le secteur).
  La lisière en individus part en dette/conception séparée (à ouvrir au figeage).
- **Q5 geste armé** : outil en main → le clic gauche applique TOUJOURS le geste là où l'on
  clique, même sur un outil posé (absurde en jardinage, mais rien ne l'interdit — aucun effet
  jardin, l'outil n'est PAS ramassé). Pour ramasser : clic droit (déséquiper) PUIS clic gauche.
  → surbrillance d'objet ramassable seulement les mains libres (aucun geste armé).
- **Q6** : ramasser un outil (ou cliquer sa case) ARME son geste principal → curseur = outil + usure.

## Tronçons (pure vue C#, golden `bce813af…` intact, pont 0.6.38 inchangé)
| # | Kickoff | État |
|---|---|---|
| ① | `01_interaction.md` — R1 ramasser = armer, R2 outil en main = jamais de ramassage, R3 survol qui s'allume, R4 l'objet retombe | **FAIT 2026-12-18** (golden `bce813af…` intact, build vert 0 avert.) |
| ② | `02_banc_f5.md` — banc d'inventaire étendu, PNG lus, §F5, clôture DETTE/BACKLOG/journal | à faire |

## Verdict ① (2026-12-18)
- R2 : `ClicSurOutil` → `false` dès `_gesteIndex >= 0`. **Écart aligné** : `ClicSurBoite` et
  `ClicSurAppentis` captaient le clic même geste armé → alignés sur la même règle (Q5 « objet
  cliquable = mains libres ») : la boîte/l'abri ne s'ouvrent plus geste armé (clic droit d'abord).
- R1 : saisie au jardin acceptée → `ArmerOutilPris` via `ApresPriseOutil` (déplacé
  d'Appentis.cs vers Outils.cs, sert jardin + abri). `CommandeOutil` renvoie désormais `bool`
  (partie ou non) : corrige au passage une course latente de l'abri (`_armerApresPrise` posé même
  quand le créneau était occupé → aurait armé sur la réponse d'une AUTRE action). Clic simple sur
  une case `CaseOutil` (relâché dessus, < 8 px) → `OnClic` → `ArmerOutilPris` ; glisser intact.
- R3 : nouveau `world/WorldView.ObjetsCliquables.cs` (cible = mêmes tests que le clic, même
  ordre boîte → outil → abri) + `visuals/ObjetSurligne.cs` (losange iso du plot, à la taille de
  l'objet ; le losange du plot s'efface pendant ce temps). Zone d'un outil au jardin = rectangle
  englobant de sa silhouette dessinée (`OutilNode.Silhouette`, via `LotTriangles.Bornes()`),
  plancher 6 px ; outils sous l'abri : rayon 15 cm inchangé (consigne « ne pas toucher l'abri »).
  Mémoïsé : clé de survol T3 + `OutilNode.Generation` (redessin) + début/fin de pose.
- R4 : saisie au jardin refusée → Tween du nœud (monte 5 px en 0,12 s, retombe en rebond 0,28 s)
  + message moteur inchangé ; aucune commande.
- Taille : `WorldView.cs` 324 LDC (🟡, préexistant 323, +1 ligne d'appel). Autres ≤ 300.
- F5 à juger : taille/lisibilité du losange d'objet (l'abri entier = grand losange), rectangle
  englobant d'un outil COUCHÉ en diagonale (coins vides cliquables), rebond de la retombée.

## §REPRISE
① fait (non commité par le sous-agent). Suite : ② `02_banc_f5.md` (`/sprint-auto sprint_reliquats_inventaire`).
Ailleurs : D164 enrichie (contenants ↔ contenus), D173 ouverte (lisière en individus).
