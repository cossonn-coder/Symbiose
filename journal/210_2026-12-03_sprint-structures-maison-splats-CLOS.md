## 2026-12-03 — Sprint STRUCTURES + MAISON en splats (famille (d)) CLOS côté code

`/sprint-auto sprint_structures_maison_splats`, six tronçons, golden `bce813af…` **intact à chaque tronçon**
(vue + outillage, `data/code/` et pont jamais touchés). Build C# vert, 0 avertissement.
Sprint : `sprints/rendu/splatting/sprint_structures_maison_splats/`.

| # | Commit | Fait |
|---|---|---|
| ① | `8b253d7c` | Bois scié + bac à compost en couches + tête de tuteur ; porte de décision PASSÉE. |
| ② | `774442ad` | Pile, ruche 1→3 hausses, pot, bac, supports, bûche percée, racines, voile, filet, voile fongique. |
| ③ | `1191e3ee` | Maison : murs pavés 2D (`lib/mur.js`, repère cisaillé), moellons, chaînage, essentage, ardoise, fenêtre, porte, lucarne, cheminée, faîtage ; porte atlas ×32 PASSÉE. Commité à la reprise (run précédent interrompu avant commit, golden revérifié). |
| ④ | `463ef866` | Vue petites structures : `StructuresSplats` + 5 partials `*.Splats.cs`, `_Draw` en repli ; shader replie le texel (pavage). |
| ⑤ | `df5cc48d` | Vue maison : `MaisonSplats` + `HouseNode.Splats.cs`, soleil réel, filtre de couche (canal B) au shader, pot intérieur devant la vraie fenêtre ; repli Maj+F11. |
| ⑥ | `f4235ed1` | Revue ×0,5→×32 (`mesures/vue6/`), **liste F5 (d)** (sections 24-29 du `00_etat.md`), D144 complétée. |

**Écarts au kickoff :** pas de croupe (les pignons sont verticaux, vérifié au code) ; pente cuite 22/39 mais vue à la
pente moteur 0,57 (< 1°) ; B = n° de couche (canal neuf) ; à ×32 la lucarne reprend la pièce ×16 en texels doublés.

**Mesures [VM llvmpipe, n=1] :** petites structures +5 draw calls à ×16 (avant +12) ; maison +15 à +21 (avant +1) ;
mémoire maison ≈ 124 Mo à ×16, ≈ 400 Mo à ×32 [calcul sur tailles d'atlas] ; `assets/splats/` 101 Mo (dont 6,5 Mo (d)).

**Restes (au F5, non ouverts en dette) :** taille des abeilles à la ruche (échelle faune vs réelle) ; voile fongique
de la pile devant le rondin à ×32 ; bac N×M, tuteur, treillis, pergola, ombrière jamais vus (aucun banc ne les pose) ;
mémoire ×32 de la maison (piste : pièces visibles seules ou plafond ×16) ; toit de lucarne très sombre ; essentage
bas du mur ouest + pignons. **Prochain : `/conception` de (f) icônes.**
