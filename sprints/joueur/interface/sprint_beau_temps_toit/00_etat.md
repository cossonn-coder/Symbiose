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
| ① | `01_encart_beau_temps.md` — cuisson `ciel_soleil` + `SkyVignette` + banc `-Z ciel` | **FAIT** 2026-12-10 (golden intact, build vert) — voir §① |
| ② | `02_anemometre_toit.md` — anémomètre au faîtage + banc `-i` 4 vues + §F5 + clôture | à faire |

## ① Encart beau temps (2026-12-10)
- Cuisson : forme `soleil` dans `recettes/ciel.js` (ellipsoïde 8×8×1,6 px, couche `astre`, `RAYON_PX` 10,
  1 variante) + `recettes/ciel_soleil.js` → `assets/splats/ciel/ciel_soleil{.json,_x4.png,_x8.png}` (+ `.import`).
  Pièce ×8 = 17×17, attache (8,8). Aucune autre pièce `ciel_*` recuite (git : 0 modifié).
- Peintre `world/SkyVignette.cs` : `BeauTempsSeuil = 0.18f` ; `charge < seuil` → 0 nuage ; `neb < seuil` →
  pièce `soleil` en (44,11), base `SoleilPlein` (1, 0,93, 0,62) NON mélangée au ciel, sans halo ; fallback astre.
  Borne basse du voilé passe sur la constante (même valeur). LDC 157 code 🟢.
- Nota : seuils appliqués aux CRANS (pas 1/8) → seuil effectif neb ≤ 0,1875 ; `conv` du peintre = conv/ConvRef.
- Banc `-Z ciel` : 7ᵉ état « beau mais ça converge » (0,08 / 0,5) en 3ᵉ rangée gauche → soleil plein + 3 nuages.
- Planches lues (`planche/`) : `planche_ciel.png` (soleil plein, uniforme, sans anneau) ; `encart_avant.png` (HEAD) /
  `encart_apres.png` capturées avec `-n 30` (les 3 frames par défaut = 0,3 s, transitions des crans pas finies) :
  « dégagé » = ciel nu + gros soleil ; 6 autres états identiques à l'avant.

## REPRISE
① FAIT (non commité par le sous-agent). Suite : ② `02_anemometre_toit.md`. Chaque tronçon : build vert, golden intact,
planche lue, maj de ce fichier, commit.
