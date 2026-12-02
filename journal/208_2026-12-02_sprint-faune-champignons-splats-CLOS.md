## 2026-12-02 — Sprint FAUNE + CHAMPIGNONS en splats (famille (c)) CLOS côté code

`/sprint-auto sprint_faune_champignons_splats`, huit tronçons, golden `bce813af…` **intact à chaque tronçon**
(vue + outillage, `data/code/` et pont jamais touchés). Build C# vert, 0 avertissement.
Sprint : `sprints/rendu/splatting/sprint_faune_champignons_splats/` ; conception :
`docs/rendu/splatting/conception_faune_champignons_splats.md`.

| # | Commit | Fait |
|---|---|---|
| ① | `3df96bdc` | Atelier de cuisson faune (`recettes/faune.js`) + 3 témoins (coccinelle, merle, abeille) ; porte PASSE. |
| ② | `7f362efa` | 13 invertébrés et butineurs + pollen cuits (lombric : recette portrait seule). |
| ③ | `4cf3599e` | 7 vertébrés cuits, poses repos et alerte. |
| ④ | `bddcea13` | 13 champignons cuits, 4 stades × 3 classes (`recettes/carpo.js`). |
| ⑤ | `f2e95e11` | Vue faune en pièces (`FaunePieces`, MacroLife, ForagerLayer, nuée) : alerte sur place, vol à 7 Hz. |
| ⑥ | `e359b2c1` | Vue champignons en pièces, palette indexée, pousse et putréfaction jouées, seuil ×2. |
| ⑦ | `f49ea68a` | 36 portraits d'encyclopédie (23 faune + 13 champignons). |
| ⑧ | (orchestrateur) | Revue au banc VM, mesures, part `pièces` au rapport C (`BudgetCuisson.Ligne`), **liste F5 (c)**. |

**Mesures [VM llvmpipe, n=1] :** +14 à +17 draw calls pour la faune à ×4-×8 (un envoi par espèce posée dans le
cadre) ; atlas de faune 3,7 Mo à ×4, 34 Mo à ×16 ; `assets/splats/` 94 Mo (dont 8,9 Mo faune + champignons).

**Restes (à trancher au F5, non ouverts en dette) :** butineurs à taille « vue » exagérée (abeille ≈ moitié d'un
merle) ; rapace posé au sol (66 cm d'envergure) ; aucun champignon dans le monde `full` à l'automne an 1 (an 2 : 4
espèces) ; rotation, ×16-×32 et nuée jamais vus à l'œil sur la VM ; planche `-K` qui déborde à ×16 (banc). D144
(rangement `assets/splats/`) complétée.

**F5 :** liste (c) (sections 18-23) dans le `00_etat.md` du sprint, à jouer avec S1-S3 et (e) quand (d) et (f)
seront faites. **Prochain : `/conception` de (d) structures + maison ou de (f) icônes.**
