# 2026-12-20 — sprint INTÉRIEUR APPENTIS (D166, 1ᵉʳ sprint) clos côté code

Conception `docs/rendu/splatting/conception_interieurs_splats.md`. Golden `bce813af…` intact aux quatre
tronçons ; pont 0.6.42 → 0.6.43 (①). Exécuté par `/sprint-auto` d'une traite.

- **① moteur + pont** (`4a458e94`) : `ranger(..., lieu=None)` — lieu au choix parmi `RANGES`,
  atelier refusé s'il n'est pas bâti, refus avant toute dépense ; clé `player.materiel_possede`
  (tuteurs, girouette : possédés sans objet au jardin). Test `tests/test_ranger_lieu.py` 14/14.
- **② cuisson décor + outils** (`2d371845`) : palier **2,66** (1 cm = 1,467 px d'art) au lieu de ×8,
  repli prévu par le kickoff ; décor en 9 panneaux (mur, toit, sol, planche, étagère, râtelier,
  billot, pierre, cadre) dont le manifeste porte les places ; 11 outils debout de face par
  réutilisation des formes couchées. 64 min CPU [VM, n=1], pièce max 7,1 min.
- **③ cuisson stock** (`66b8abcc`) : fagots 10 poses (5 grosseurs du pont × droit/tordu ; vert/sec
  par teinte), osier, bois mêlé et feuilles 3 tailles, objets d'étagère. 17,2 min CPU [VM, n=1].
- **④ vue** (`f8acf401`) : nœud de pièce générique `world/PieceInterieure.cs` (sim en pause, grain
  entier, centré), table `world/PlacesAppentis.cs` lue du manifeste, silhouettes des outils absents,
  bulle au survol, menu Prendre / Affûter / Ranger ici ; accès clic sur l'abri OU onglet Appentis ;
  `AppentisPanel` débranché mais conservé ; banc `tools/capture_vm.sh -b full --interieur appentis`.

Écarts : soleil plus rasant, poteau central omis, hache posée sur le billot ; pas de longueur
court/long des fagots ; pas de brouette (absente du moteur) ; pile de fagots plafonnée à 100 cm
(la botte du haut nomme les autres) ; 3 paniers dessinés au plus ; `SimBridge.RangerOutil` reçoit
`lieu` côté C#. F5 attendu : 11 points au §F5 de `sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md`.
Prochain : `/sprint-auto sprint_interieur_atelier`.
