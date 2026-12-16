# Sprint RETOUCHES RIVIÈRE & CHEMIN (D157) — état partagé

Ouvert le 2026-12-16 par `/conception` (retours F5 de D155, cf.
`sprints/rendu/splatting/sprint_riviere_chemin_splats/00_etat.md` §F5). **Phase A (dialogue).**

## Constat au code (2026-12-16)
- **Bord du chemin** : `data/code/sim/boite_aux_lettres.py` `geometrie()` tire le côté de la maison
  (nord/sud/ouest/est) par `_hash_noise(seed, 0, 7927, 0)`, SANS regarder la ceinture → peut tomber
  côté falaise. Exclusion falaise = changement Python (pont : position de la boîte), golden non
  concerné (le smoke n'a ni ceinture ni boîte). Toujours ≥ 1 côté non-falaise (une falaise n'existe
  qu'à côté d'une rivière, `fields/peripherie.generer_ceinture` passage 2).
- **Rivière** : bandes de ceinture en `u ∈ [0, W]` seulement (`DecorLayer.EdgeMonde`) ; `RubanLit`
  s'arrête aux carrés de coin (`DrawAssise` fin : aplat de fond 36 m × 36 m). « Bord à bord » =
  prolonger lit + eau + berges dans les deux carrés de coin jusqu'à `FondCm` (vue seule ; les coins
  ne sont pas simulés). Configurations [2000 graines, générateur actuel] : 0 rivière 31 %, 1 : 44 %,
  2 adjacentes 12,3 %, 2 opposées 7 %, 3 : 5,1 %, 4 : 0,6 % → ~18 % des graines ont 2 rivières qui
  se rencontrent dans un coin.
- **Passerelle** : `tools/splat/recettes/lisiere_passerelle.js`, garde-corps côté −z seul.
- **Chemin** : `visuals/chemin_lisiere.gdshaderinc` (CH_HERBE 0,23, CH_ORNIERE 0,64 ± 0,10),
  évasement 90 cm/côté sur 200 cm (`DecorLayer.Franchissements.cs` / `Chemin`), largeur 2,2 m.
- Pas de cycle jour/nuit en vue (grep) → lampions sans lumière émise.

## Décisions arrêtées (Nico, lot 1, 2026-12-16)
- Q1 **Confluence** : 2 rivières qui se rencontrent dans un coin → la mieux classée (rang au hash
  `SeedSecteur`) va de bord de carte à bord de carte ; l'autre est un AFFLUENT qui finit dans le coin
  en s'y jetant (son courant coule vers la confluence). Rivières opposées = 2 rivières parallèles
  complètes. Cas rare d'une rivière moins bien classée que ses deux voisines (3-4 rivières, ~2 %) :
  bras entre deux rivières, accepté.
- Q2 **Piste à 2 traces très effacées** : esprit « petit chemin carrossable » gardé (colis), traces de
  roues à peine lisibles et intermittentes, herbe presque partout, largeur ~1,8 m (2,2 m avant),
  évasement au bord du jardin ~30 cm (90 avant). Passerelle inchangée en largeur.
- Q3 **(d) maintenant**, vue seule (lit + eau + berges prolongés dans les carrés de coin jusqu'à
  `FondCm`) ; D158 la reposera sur le relief.
- Défauts agent (non contestés) : 2ᵉ garde-corps symétrique ; lampions ÉTEINTS et fixes aux deux bouts
  (pas de jour/nuit) ; marches plus jamais posées mais code + recette CONSERVÉS en dormance (règle
  « conserver le code ») ; banc `chemin_falaise` → banc TÉMOIN (falaise présente, chemin ailleurs).
- Règle du bord : tirage au hash inchangé ; si le côté tiré est une falaise → GLISSEMENT au prochain
  côté non-falaise en sens horaire (les graines sans falaise gardent leur boîte au même endroit ; le
  banc `chemin_riviere`, qui tourne la ceinture vers le chemin, reste stable). Sans clé `ceinture` :
  comportement actuel.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_bord_chemin.md` — Python : chemin jamais côté falaise (glissement horaire) + tests + banc témoin | **FAIT** 2026-12-16 (non commité) |
| ② | `02_recettes_passerelle_lampion.md` — 2ᵉ garde-corps + recette lampion, cuisson | **FAIT** 2026-12-16 (non commité) |
| ③ | `03_vue_chemin_passerelle.md` — piste forestière effacée, lampions posés, marches en dormance | à faire |
| ④ | `04_vue_riviere_bord_a_bord.md` — rivière prolongée dans les coins + confluence | à faire |
| ⑤ | `05_banc_cloture.md` — bancs, planche, perf, §F5, clôture | à faire |

## Mesures
- ① `sim/boite_aux_lettres._cote_chemin` : tirage historique gardé, glissement horaire dans l'ordre
  ceinture (`NOMS_COTES` nord/est/sud/ouest, vérifié au code). 184 graines sur 1000 glissent
  [`generer_ceinture`, graines 0-999] ; 0 côté falaise ; graines sans falaise et monde sans ceinture :
  bord identique. Banc `chemin_falaise` = témoin (chemin sur la rivière voisine) [graines 0-49],
  `chemin_riviere` inchangé. Suite `tests/test_boite_chemin.py` 7/7 ; catalogue_objets 45/45,
  fleurs_lisiere 29/29, outils_objets 36/36, acquisition_outils 31/31. Golden INCHANGÉ `bce813af…`.
  Pont : aucune clé, aucun bump.
- ② `lisiere_passerelle.js` : garde-corps doublé (z = ±46), tous deux AJOURÉS (poteau + main courante),
  poses/segment/largeur/attache inchangés. Nouvelle `lisiere_lampion.js` : poteau 120 cm, potence (bras +
  jambe de force), globe de papier pendu (bas ≈ 80 cm), poses `a` (ronde, bras 30) / `b` (oblongue, poteau
  penché, bras 24), 4 lacets (la lanterne pend vers +x = le lacet), attache = pied du poteau. Couches
  `charpente` (déjà teintée `EcorceBrune` par `OuvragesLisiere.Teinte`) + **`papier` (NEUVE : le ③ doit
  l'ajouter à `OuvragesLisiere.Teinte`, sinon repli roche)**. Cuites ×0,5→×8, 4 vues : 5 prises en parallèle,
  ~1 h 45 [VM, n=1, charge ~10]. Planche `controle_lisiere_ouvrages.js` (lampion ajouté, rampe témoin
  papier `#d8a058`) relue : 2 garde-corps lisibles, tablier visible entre eux, lampion lisible (ni bougie ni
  réverbère), sans contour, ombres cohérentes. Golden INCHANGÉ `bce813af…`, aucun C#.

## Coût perf estimé
Zéro au tick ; maille du décor un peu plus grosse (prolongements de ruban), reconstruite au changement de
palier seulement. À mesurer au ④ et au ⑤.

## REPRISE
① commité. ② FAIT (à commiter par l'orchestrateur : 2 recettes, planche, README, pièces cuites
`assets/splats/lisiere/lisiere_passerelle*` + `lisiere_lampion*` y compris `.png.import`). Prochaine étape :
③ `03_vue_chemin_passerelle.md` — penser à la couche `papier` du lampion dans `OuvragesLisiere.Teinte`.
