# Conception — Finitions de l'inventaire (D163 + D167)

Figée le 2026-12-17 avec Nico. Correctif inséré dans la série ATELIER & EAU (D153) entre
`sprint_appentis_visible` (②) et `sprint_atelier_batiment` (③). Sprint :
`sprints/joueur/outils/sprint_finitions_inventaire/`. Golden **intact** partout.

## Principe

Retours F5 du 2026-12-17 sur l'inventaire (`sprint_inventaire_outils`) et l'appentis
(`sprint_appentis_visible`). Rien de neuf côté écologie : on rend lisible ce qui existe.
Règle directrice de Nico : **un seul signe par chose** et **le même objet partout** (l'outil
rangé est l'outil du jardin, pas une icône ; le curseur est l'outil qu'on tient).

## Décisions

| # | Décision | Origine |
|---|---|---|
| D1 | Outils rangés à l'appentis = **les outils eux-mêmes** (pièces cuites + usure, comme au jardin), couchés sous l'abri — aucune cuisson neuve. | D167 (b) |
| D2 | Le **curseur devient l'icône de l'OUTIL armé**, redessinée avec son usure. Geste à mains nues → icône du geste (inchangé). | D163 (c) |
| D3 | **Un seul surlignage** : la palette garde celui du geste ; la case d'inventaire n'est plus surlignée et se **distingue visuellement** des cases de geste (cadre, fond, place). | D163 (b) |
| D4 | **Clic droit sur le jardin = désarmer** (aucun geste armé, la main gantée revient ; l'outil reste porté). Les clics droits d'interface (édition de slot, menu de case) restent. | D163 (d) |
| D5 | Choisir un outil dans l'onglet = le **saisir ET armer son geste principal**. Cliquer un outil couché à l'appentis fait de même. | D163 (e) |
| D6 | **Bug du ramassage** : on ne reprend un outil posé que si le clic tombe **sur lui** ; geste armé, la plante et le geste passent avant un outil voisin. | D163 (a) |
| D7 | **Panier offert (test)** : option de Paramètres (patron « Vigueur infinie ») qui pose un panier à l'appentis à l'init → 3ᵉ case testable avant l'Atelier bâti. | D163 (g) |
| D8 | **Pignon** de la maison raccourcie rétabli aux 4 vues. | D167 (a) |
| D9 | **Gestes de l'automate dessinés à l'échelle écran ×2** (comme le curseur), quel que soit le palier. | D167 (b) |
| D10 | (h) manche : **pas de recalibrage**. Gaston conseillera, dans la lettre de l'Atelier (sprint ③), quelle partie de quel arbre tailler pour un manche. | D163 (h) |
| D11 | (f) icônes des outils dans l'onglet Atelier : **absorbé par la règle générale D169** (icône à côté de tout objet listé dans un onglet), pas traité ici. | D163 (f) |

## Ce qui part ailleurs (idées neuves de Nico, une dette chacune)

- **D168** inventaire = palette (un bouton de choix de geste équipe les cases vides ; icône « main »
  qui ouvre le sous-menu des gestes manuels, certains à débloquer ; chaque outil gagne des finesses
  de gestes par palier de maîtrise).
- **D169** icône à côté de tout objet listé dans un onglet (Atelier, Magazine, Appentis, Courrier…).
- **D170** automate jardinier complet (commande et plante des graines, prend les colis, mène tout
  le cycle, favorise fruits et légumes).
- **D171** graines au magazine : en jeu, graines de base du potager commandables dès le départ
  (espèces rares toujours ouvertes par la maîtrise) ; en test, tout commandable.
- **D164** (existant) : paniers et brouette agrandissent l'inventaire **et jouent sur la Vigueur**.

## Tronçons

1. `01_inventaire.md` — D2 à D7 (vue + option de test au pont).
2. `02_appentis_automate.md` — D1, D8, D9 (vue pure) ; tronçon vue final avec banc et §F5.
