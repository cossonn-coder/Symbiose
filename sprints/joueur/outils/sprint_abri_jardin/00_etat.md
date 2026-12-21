# Sprint ABRI DE JARDIN (D185, 1ᵉʳ des 4 sprints) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§1). Suite, dans l'ordre :
`sprints/rendu/splatting/sprint_perspective_interieurs/` → `sprints/rendu/splatting/sprint_interieur_atelier/` →
`sprints/joueur/gestes/sprint_minijeux_atelier/`. Golden `bce813af…` **intact à tous les tronçons**.
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Décisions clés
- Trois lieux : appentis = RESSOURCES (bois, osier, feuilles, billot+hache, broyeur) ; **abri = OUTILS** (neuf,
  pignon OPPOSÉ à l'appentis, présent dès le départ, pris sur l'emprise → ni ombre ni vent neufs) ; atelier =
  construire / entretenir / réparer.
- `ranger` par défaut → abri ; pierre à aiguiser dans le kit de départ, à l'abri ; affûter à l'abri = pierre requise.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_abri.md` — lieu `abri`, rangement par défaut, pierre, affûtage, pont | **FAIT** (2026-12-20, non commité) |
| ② | `02_vue_abri_jardin.md` — l'abri en splats au pignon, clic → onglet, banc | **FAIT** (2026-12-21, non commité) |

## §① — fait (2026-12-20)
- `sim/abri_lieu.py` (neuf, 34 LDC) : `geometrie`/`poser`/`lire` (clé `abri_lieu`), pignon OPPOSÉ au `cote` de
  l'appentis, profondeur bornée à la demi-largeur de l'emprise (jamais de chevauchement, vérifié 12 seeds) ;
  `equiper(gs, player)` = pierre livrée `abri` + marqueur `posseder_pierre`. Pas d'occulteur.
- `sim/outils_usure.py` : `ABRI`, `ABRI_CLE`, `HACHE`, `PIERRE` ; `RANGES = (appentis, abri, atelier)` ;
  `abri_present`, `lieu_abri(gs, outil)` (livraison / démontage), `lieu_rangement(gs, player, outil)`,
  `refus_lieu(...)` ; `affuter` : monde à abri → lieu ∈ (abri, atelier) + pierre au même lieu, sinon
  « il te faudrait une pierre » AVANT dépense ; 1ᵉʳ affûtage à la pierre → fiche `pierre-à-aiguiser` découverte.
- `sim/outils.py` : entrée `pierre` (provenance NEUVE `depart`, `fiche`, sans geste ni pièce, `offre` False).
- `sim/outils_objets.py` : `ranger` passe par `refus_lieu` ; `LIEU_RANGEMENT` RETIRÉ (remplacé par `lieu_abri`
  dans `outils.acquerir_outil` et `catalogue._recevoir_outil`) ; `atelier_batiment.demonter` → `lieu_abri`.
- Voix : `outil_corpus` fiche 3 niveaux + `encyclopedie_types.ETABLI`.
- Pont 0.6.44 : `world.abri`, `commands` pose l'abri + `equiper` (mondes `full`/`propre`), `ranger_outil {lieu:"abri"}`.
- C# (minimal, pour ne pas casser l'existant avant ②) : `"abri"` traité comme `"appentis"` (rangé) dans
  `WorldView.Outils.cs` (grisé palette + saisie auto) et `AtelierPanel.cs` (Prendre / Affûter / libellé).
- Tests : `tests/test_abri.py` 22/22 ; adaptés : `test_ranger_lieu`, `test_appentis_lieu`, `test_atelier_batiment`,
  `test_outils_objets`, versions dans `tests/simserver/*` ; suites outils vertes, `test_sim_server` 414/414. Golden `bce813af…` INCHANGÉ ; `dotnet build` vert.

### Décisions / écarts au kickoff
- **Défaut de `ranger` dans un monde à abri = l'abri, même Atelier bâti** (conception §1 : « nouveau défaut ») ;
  l'Atelier se choisit (`lieu="atelier"`). Sans abri : règle G7 d'avant (atelier bâti sinon appentis).
- **Hache** : mécanisme = `lieu_abri`/`lieu_rangement` renvoient `appentis` pour `hache` ; `refus_lieu` refuse
  l'appentis à tout autre outil quand l'abri existe. La hache ne s'affûte pas au billot (à porter à l'abri).
- Démontage de l'Atelier : outils → `lieu_abri` (abri, hache à l'appentis) au lieu de l'appentis.
- `serialize.py` à 360 LDC (🟡, pré-existant à 359) : +1 ligne.

## §② — fait (2026-12-21)
- Cuisson `tools/splat/recettes/abri.js` (neuve) → `assets/splats/structures/abri*.{json,png}` (4 vues × ×0,5→×8, 4 lacets,
  couches bois/toit/porte) : cabane FERMÉE, planches horizontales à clin, porte fermée (écharpe en Z, loquet), toit à un
  pan de feutre sur liteaux, avant-toit 35 cm. Famille `abri` → `structures/` (`lib/rangement.js` + `SplatRangement.cs`).
  **Cuisson = 162 min CPU [VM, n=1]** (porte prévue 30 min) : une seule prise, non parallélisable par `--liste`.
- Vue : `visuals/AbriNode.cs` (neuf, 111 LDC) ; `world/WorldView.Abri.cs` (neuf, 74 LDC) : `CorpsAbri` rogne le corps de
  la maison côté abri (après `CorpsMaison` → rognée des DEUX côtés), `BuildAbri`, `AppliquerAbri`, `ClicSurAbri`,
  `AbriJardinSous` (survol). Branchements : `Maison.cs`, `Snapshot.cs`, `Controls.cs`, `ObjetsCliquables.cs`.
- Ombres des plantes sur l'abri : **branchées** (`OmbresRecues.Poser` boîte, patron Atelier) — dessus à l'égout (185 cm),
  approximation du pan ; coût = une boîte.
- **Chemin d'accès retenu** : clic sur l'abri → onglet hub « Abri » = `AppentisPanel { Abri = true }` (outils `lieu ==
  "abri"` en mots + bouton « Prendre » → saisir + geste armé, patron AtelierPanel). Onglet présent seulement si le monde a
  un abri. La pièce D166 de l'appentis est inchangée.
- Outils couchés : sous l'AVANT-TOIT, 30 cm devant la façade (patron AtelierNode), pas sous le toit (porte fermée) ;
  clic dessus = prendre. Rien quand la façade tourne le dos à la caméra.
- Banc : `tools/capture_vm.sh -b full -X -o DIR` → `abri_o{v}_{maison_x2,vide_x4,outils_x4,x8}.png` (WorldView.BancAbri.cs) ;
  planche dans `planche/`. Vues 0 et 3 : abri devant, 11 outils couchés, clic → abri ; vues 1-2 : derrière, rien posé.
- Golden `bce813af…` INCHANGÉ ; `dotnet build` vert. LDC : tout ≤ 111, sauf `WorldView.Snapshot.cs` 312 (🟡, +1).

### Décisions / écarts au kickoff
- Outils « sous l'abri » → **devant, sous l'avant-toit** : l'abri est fermé, les dessiner sur la pièce les montrerait sur
  les murs. Bouton « Prendre » ajouté à l'onglet Abri (le kickoff disait « lister ») pour garder la prise D5.
- Vue derrière la maison + touche H : le dos de l'abri est OUVERT (pas de mur du fond, comme l'appentis) — visible au banc.
- Banc : des plantes grimpantes (non masquées par le banc) cachent l'abri en vue 3 ×8.

## §F5 (Nico, en fin de série)
> Liste unique de la série D185, à jouer à la place de celle-ci : [`sprint_minijeux_atelier`](../../gestes/sprint_minijeux_atelier/00_etat.md) §F5.
1. L'abri au pignon opposé à l'appentis, distinct au premier regard (fermé, porte, toit noir à liteaux) ; teintes.
2. Corps de la maison raccourci des deux côtés : pignon, faîte, fenêtres cohérents aux 4 vues.
3. Clic sur l'abri → onglet « Abri » ; « Prendre » arme le geste ; `ranger` (défaut) → l'outil apparaît couché devant.
4. Clic sur un outil couché devant l'abri → pris. Longs manches qui mordent sur la façade ?
5. Ombres des plantes sur l'abri (plan à l'égout : décalage sur le pan ?).

## REPRISE
Sprint CLOS côté code (①②). Suivant : `/sprint-auto sprint_perspective_interieurs`. F5 en fin de série (§F5). Clés de pont réelles : `world.abri` {x0_cm, y0_cm, x1_cm, y1_cm, cote,
hauteur_cm} ; `player.outils[*].lieu == "abri"` ; outil `pierre` (lieu `abri`, `gestes` [], `pieces` {}).
