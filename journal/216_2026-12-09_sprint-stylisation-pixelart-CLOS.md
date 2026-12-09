# 2026-12-04 → 2026-12-09 — sprint STYLISATION PIXEL-ART « style tomate » CLOS côté code

`/sprint-auto sprint_stylisation_pixelart`, ①→⑥ enchaînés (interruption du 5 au 9 décembre au ④ : limite
d'usage hebdomadaire, sous-agent repris avec son contexte). Golden **`bce813af…` intact** à chaque tronçon ;
`data/code/` et pont jamais touchés ; build C# vert partout. D145 close côté code, F5 attendu au nouveau PC.

- ① `a1ca5e0f` — cuiseur au soleil cuit (`tools/splat/lib/soleil.js` : sud 45°, fixe au monde, 4 orientations de
  vue, tramage léger) ; densité max ×4 ; famille témoin feuilles recuite. Porte de décision : ×3,8 par recette
  [VM, n=1], recuisson complète estimée sous 12 h → on continue.
- ② `51a54dfc` — vue : pixel 4 px écran dès ×2, ×16/×32 = agrandissement de la cuisson ×4 ; un jeu de pièces par
  orientation (`_o<o>`), rechargé à la rotation. Prémisse réfutée : `Densite` appliquée deux fois. VRAM ×8
  223 → 105 Mo [VM, n=1].
- ③ `99355063` — toutes les pièces de plantes recuites (45 min murales [VM, n=1]) ; manifestes compactés ; kit qui
  lisait la seule vue 0 corrigé. Écorces/limbes non ensoleillés (bande sur tube d'orientation libre).
- ④ `c1d4be50` — décor, faune, carpophores (taille nature), sol, météo, maison recuits (2 h 10 [VM, n=1]) ;
  lisière + pluie/neige au pixel 4 px ; manifestes carpo réparés.
- ⑤ `ee413a92` — soleil visuel FIXE sud 45° (ombre maison + modelé shader des matières non cuites ; mobile gardé
  derrière `-j`) ; ombre au sol en silhouette par plante cuite (`ombre_silhouette.gdshader`). Prémisse réfutée :
  pas d'ombre par organe (la vue n'a que l'image cuite) → hauteur lue par ligne écran. LightField intact.
- ⑥ — planche jeu ↔ maquette (`planche/06_jeu_vs_maquette_x*.png`) : taille de pixel conforme ; jeu plus clair et
  moins contrasté, ombres pâles (opacité 0,2 héritée) → à trancher au F5. Reliquats versés en D146 (g)-(j).

Refactor de fin de sprint : aucun fichier touché au-dessus de 300 LDC → rien à scinder.
Retour Nico pendant le sprint : godets de semis d'intérieur dessinés sur la maison jugés laids → **D148** (onglet
« Semis intérieur » du `ConsultationPanel`).

État et checklist F5 : `sprints/rendu/splatting/sprint_stylisation_pixelart/00_etat.md` §F5.
