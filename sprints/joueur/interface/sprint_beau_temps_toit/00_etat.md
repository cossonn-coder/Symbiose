# Sprint BEAU TEMPS & ANÉMOMÈTRE SUR LE TOIT — état partagé (D150 b, c)

Conception FIGÉE le 2026-12-10 : `docs/joueur/interface/conception_fenetre_meteo_rose.md` **§7**.
Source : D150 (retours F5 de `sprint_fenetre_meteo_rose`, cf. son `00_etat.md` §④ §⑤ §⑥). Vue pure,
golden **`bce813af…` INTACT à tous les tronçons**. Pas de DeepSeek. D150 (a) (lien des lettres) déjà
corrigé : à recliquer au F5, hors de ce sprint.

## Décisions (Nico, 2026-12-10)
- Beau temps = charge (neb + ½·conv) < 0,18 → **zéro nuage** + **gros soleil plein sans halo**, pièce
  neuve `ciel_soleil` (~16 px d'art). La convergence ramène les nuages (préavis du composé intact).
- Soleil voilé 0,18-0,72 (astre 10 px + halo) **inchangé**.
- Anémomètre **sur le faîtage**, bout opposé à la cheminée (~0,75 du faîte), enfant de la maison comme le coq.

## Constats vérifiés au code (2026-12-10)
- `world/SkyVignette.cs` `Peindre` : `n = round(1 + 7·charge)` ; astre+halo si 0,18 < neb < 0,72.
- Moteur : « Beau temps » neb ≈ 0,05-0,10 ; neb < 0,18 = 131/208 et 142/208 semaines [n=2 seeds].
- `world/WorldView.Maison.cs:138` appelle `BuildInstruments(apexA.Lerp(apexB, HouseNode.PosCheminee), …)` ;
  `world/WorldView.Instruments.cs` pose le coq dans `_house` (+168 cm), l'anémomètre dans `_objects`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_encart_beau_temps.md` — cuisson `ciel_soleil` + `SkyVignette` + banc `-Z ciel` | à faire |
| ② | `02_anemometre_toit.md` — anémomètre au faîtage + banc `-i` 4 vues + §F5 + clôture | à faire |

## REPRISE
Lancer `/sprint-auto sprint_beau_temps_toit` (① puis ②). Chaque tronçon : build vert, golden intact,
planche lue, maj de ce fichier, commit.
