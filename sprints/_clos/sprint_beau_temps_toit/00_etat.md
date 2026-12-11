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
| ② | `02_anemometre_toit.md` — anémomètre au faîtage + banc `-i` 4 vues + §F5 + clôture | **FAIT** 2026-12-10 (golden intact, build vert) — voir §② |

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

## ② Anémomètre sur le faîtage (2026-12-10)
- `world/WorldView.Instruments.cs` : `BuildInstruments(apexA, apexB, x0, y0, x1, y1)` calcule la souche
  (`HouseNode.PosCheminee`) ET le pied de l'anémomètre (`PosAnemometre = 0.75f`, constante locale) ; l'anémomètre
  est enfant de `_house` après le coq (plus de `ZIndex`), `MondeCm` = centre de la maison (risée commune au coq).
  Constantes `AnemometreDecalCm/AvantCm` retirées. Appel mis à jour dans `WorldView.Maison.cs`. En-têtes « devant la
  porte » → « sur le faîtage » (Instruments + `AnemometreNode.cs`). LDC 54 code 🟢. Prescription kickoff vérifiée :
  `apexA/apexB` sont bien locaux à `_house` (`- anchor`, même repère que la souche).
- Banc `-b smoke -i` (×4, défaut) → `planche/instruments.png` : coupelles bien sur fond de toit aux 4 vues, poses qui
  changent ; coq inchangé (lacets = attendus, ±1 pose à force 1). Vignette recadrée sur la tête → pied hors champ :
  2ᵉ passe `-z 1` → `planche/instruments_x1.png` : verdict par vue [VM llvmpipe, n=1] —
  vue 0 : pied sur la ligne de faîte, mât dressé, cheminée loin (bord gauche) ✔ ; vue 1 : idem, faîte au pied ✔ ;
  vue 2 : pied sur le faîte, visible (caché avant) ✔ ; vue 3 : pied sur le faîte, visible (caché avant) ✔.
  Aucun chevauchement cheminée/coq. Mât 150 cm : proportion plausible sur le toit, pas démesuré → calibrage F5 seul.

## §F5 (Nico)
1. Par beau temps (encart météo) : gros soleil plein, SANS halo, ciel nu (aucun nuage).
2. Quand un composé approche (convergence) : les nuages reviennent ; soleil voilé + halo inchangé en temps couvert.
3. Anémomètre (Maj+P) sur le faîtage, au bout opposé à la cheminée, aux 4 orientations ; coupelles qui tournent
   plus vite quand le vent forcit ; taille du mât crédible sur le toit.
4. Recliquer les liens des lettres de Gaston « regarder le ciel » et « dresser l'anémomètre » (D150 a).

## REPRISE
**F5 VALIDÉ par Nico le 2026-12-11 → sprint archivé** : anémomètre, girouette, liens de Gaston OK. Retours → **D151**
(deux noms pour « ciel dégagé », pas de texte sous l'encart météo).

①② FAITS côté code (golden `bce813af…` intact, build vert). ② non commité par le sous-agent. Reste : **F5 de Nico**
(§F5 ci-dessus) ; DETTE D150 (b)(c) et BACKLOG mis à jour ; journal à écrire par l'orchestrateur.
