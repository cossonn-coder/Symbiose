## 2026-12-02 — Sprint SOL, LITIÈRE, EAU, NEIGE, MÉTÉO en splats (famille (e)) CLOS côté code — POC ×64 fait

`/sprint-auto sprint_sol_meteo_splats`, neuf tronçons, golden `bce813af…` **intact à chaque tronçon**
(vue + outillage, `data/code/` et pont jamais touchés). Build C# vert, 0 avertissement.
Sprint : `sprints/rendu/splatting/sprint_sol_meteo_splats/` ; conception (figée le 2026-11-26, commit
`a1b93a25`) : `docs/rendu/splatting/conception_sol_meteo_splats.md`.

| # | Commit | Fait |
|---|---|---|
| ① | `7c9471e2` | Atelier des matériaux pavables (`cuire_tapis.js`, `lib/tore.js`) : tore iso, variantes par case monde, couture 0 texel ; porte de décision PASSE. |
| ② | `17f3af54` | Bibliothèque : 11 géométries × 7 paliers (terres, sable, herbe, paille, BRF, aiguilles, feuilles, neige, craquelé, flanc), 10,1 Mo. |
| ③ | `bfd01f3e` | Shader du tapis (`tapis_sol.gdshader`) + carte des champs par tuile (`TapisSol.cs`), seuil par hauteur (E6), Maj+F11. |
| ④ | `ed96ebdb` | Eau au shader (`tapis_eau.gdshaderinc`) : flaques dans les creux, marais, berge vase, craquelé ; mare inchangée. |
| ⑤ | `184194fa` | Objets épars en pièces (`PiecesSol.cs`) : feuilles mortes, tiges, bois mort, mottes, crêtes, empreintes. |
| ⑥ | `c60f63b3` | Météo cuite : gouttes (3 inclinaisons + miroir), flocons, grêlons, couronnes ; plancher de lisibilité ≥ 3 texels, plafond ×8. |
| ⑦ | `632f7f39` | Écorce cuite à ×0,5/×1/×2 (jardin et lisière), jamais la ×4 réduite (E7). |
| ⑧ | `d0f5bff9` | POC ×64 au banc (`SYMBIOSE_X64=1`) : chanvre + tapis cuits à ×64, captures et mesures. |
| ⑨ | (orchestrateur) | Revue ×0,5→×32 (4 saisons, neige, pluie, orage, sécheresse, paillis, rotation) ; `assets/splats_x64/` exclu de l'export ; **liste F5 (e)**. |

**Écarts aux kickoffs (tranchés en tronçon) :** variante du tapis choisie par case monde (①) ; seuil E6 sur
la bosse propre + celle du dessous (③) ; aplats de traces gardés dans la palette (⑤) ; la variante météo est
une pose choisie par la vue, pas un hash (⑥) ; prémisse fausse au ⑦ (le jardin ne dessinait pas de tube
sous ×4) ; ⑧ capture native agrandie plutôt qu'une mosaïque.

**Verdict ×64 (proposé, décision à Nico) :** ×64 hors jeu — les limbes montrent leurs splats un par un ;
cuire tout le catalogue = 60-410 h CPU et ~7-8,5 Go de planches [estimé de n=2 recettes] pour un budget de
précuisson de 1 Go. Le banc reste (`SYMBIOSE_X64=1`).

**Mesures :** voir les comptes rendus ①→⑨ du `00_etat.md` [VM llvmpipe, non transposables au PC].
`assets/splats/` 84 Mo, `assets/splats_x64/` 5,3 Mo.

**Restes (non ouverts en dette — à trancher au F5) :** à-coup au 1ᵉʳ passage ×16/×32 (tapis + pièces au
sol) ; grands aplats « camouflage » du tapis de terre à ×32 ; flaque débordant de son plot ; chute de brins
du paillis posé perdue ; souche moussue jamais capturée ; aucun banc ne fait monter une flaque ; draw calls VM
×4 = 213 et ×32 = 781 avec splats, au-dessus de la référence PC 143 [n=1, cuisson inachevée ; le sol n'ajoute que
+1 à +3 envois] → à lire au rapport C du PC.

**F5 :** liste (e) dans le `00_etat.md` du sprint, à jouer AVEC la liste exhaustive S1-S3 quand les familles
(c), (d), (f) seront faites (F5 complet différé tant que le style n'est pas homogène partout).
**Prochain : `/conception` d'une famille restante — (c) faune + champignons, (d) structures + maison, ou
(f) icônes.**
