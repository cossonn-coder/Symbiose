# Planche ancien ↔ splats (D147 R8-R9, `sprint_rapport_perf` ③)

Base de jugement de la `/conception` **D145** (« pixel-art dessiné ou réduction 3D ? », famille par famille).
Chaque PNG : bandeau + **ancien à gauche** (Maj+F11 éteint : dessin vectoriel, sol `SolTexture`, lisière
générée) | **splats à droite**, même cadrage, même palier. 1920 × 572 px, chaque moitié = le monde rendu
(960 × 540, recadré à 956 au centre), **avant** l'agrandissement ×2 de l'écran. Icônes exclues (R8).

Lecture : captures VM (llvmpipe), une capture par cas [n=1, jugées par l'agent, pas par Nico]. Le vent est
calmé (`-v 0`) ; la faune bouge entre les deux moitiés (positions différentes = normal).

## Régénérer

Depuis la racine du dépôt (~2 min par famille, VM chargée) puis copie ici :

```bash
S=/tmp/planche; P=sprints/meta/outillage/sprint_rapport_perf/planche
tools/capture_vm.sh -o $S/plantes    -b full            -c 1720,720  -v 0 -V plantes,plante
tools/capture_vm.sh -o $S/maison     -b smoke           -c 1027,1155 -v 0 -V maison
tools/capture_vm.sh -o $S/structures -b gestes_lisibles -c 1925,1625 -v 0 -w 0 -V structures
tools/capture_vm.sh -o $S/sol        -b sol_canvas      -c 1700,1650 -v 0 -w 0 -V sol
tools/capture_vm.sh -o $S/faune      -b gestes_lisibles -c 1575,1825 -v 0 -w 0 -V faune,carpo
cp $S/*/*_x*.png $P/
```

`,plante` : cadrage sur la plus grande plante à ≤ 3 m du point visé (ici un **aulne**, avec cerisier,
houx-saule et herbacées dans le champ). `,carpo` : 4 carpophores **synthétiques** (pleurote, coprin, cèpe,
amanite tue-mouches) posés côté vue seulement autour du point visé : aucun champignon en jeu les
premières années (D110 h). Le journal `godot.log` dit `paire identique : False` pour chaque palier (la
bascule a pris partout).

**Écart au kickoff** : 5 familles (30 PNG) au lieu de 4 (24). Aucun banc ne pose d'objet près de la
maison (bac/pile/ruche/pot du banc `gestes_lisibles` sont à ~5 m du mur) : un cadrage commun aurait donné
du sol nu dès ×4. **maison** et **structures** sont donc deux cadrages séparés. On voit la maison avec
les objets à ×1 dans `structures_x1` et `faune_x1`.

## Constats par famille

### Plantes (`plantes_x*.png`, monde full, été an 1)
- **×1** : arbres et herbacées presque pareils des deux côtés. Ce qui change à l'œil, c'est le sol (carreaux
  roux nets à gauche, grain orangé à droite) et la maison (aplats clairs à gauche, moellons à droite).
- **×2** : les houppiers (cerisier, aulne) restent très proches. Les splats ne portent presque rien sur les
  plantes à ce palier.
- **×4** : première vraie différence sur les plantes. Chatons de l'aulne en grappes rose-orangé denses à
  gauche, pendants violets fins à droite. À gauche le houppier est plus chargé et plus lisible en masse.
- **×8** : mêmes feuilles vectorielles des deux côtés. Les splats donnent des chatons allongés et un
  feuillage un peu plus pâle et plus uniforme. La faune (bourdon) passe d'une icône à une bête modelée.
- **×16** : à gauche, feuilles en aplats aux bords nets et chatons en perles. À droite, nervures claires
  et texture légèrement floue. Le tronc est identique (vectoriel des deux côtés).
- **×32** : les feuilles sont **les mêmes** des deux côtés (pas de pièce splat sur le limbe à ce cadrage).
  Le tronc est identique. Tout l'écart vient du sol : grosse mosaïque à gauche, galets modelés à droite.

### Maison (`maison_x*.png`, banc smoke, mur sud)
- **×1** : l'ancien est lisible et plat (gros blocs gris, toit en bandes), avec une porte. Les splats font
  de vrais moellons, des encadrements, une lucarne et un toit d'ardoise fin. Le gain de richesse est net.
  La porte est présente **des deux côtés** à ce cadrage (cf. D146 a, vue au PC sur une autre face ?).
- **×2** : même lecture. Les splats sont plus chargés mais restent nets. L'ancien reste schématique (pierres
  peintes en rectangles).
- **×4** : à gauche, de grands aplats sans matière. À droite, appareillage de pierres avec chaînage d'angle
  et fenêtre à petits bois. Les splats l'emportent clairement.
- **×8** : à gauche, il ne reste plus que 3-4 aplats à l'écran. À droite, les pierres ont un grain moucheté
  (bruit de splat visible dans chaque pierre) et l'encadrement est propre.
- **×16** : ancien = 4 aplats. Splats = encadrement modelé net, mais les pierres sont **tachetées et
  mousseuses**. C'est là que l'effet « réduction 3D » se voit le plus.
- **×32** : ancien = 3 aplats. Splats = arêtes d'encadrement nettes, joints de pierre baveux.

### Structures (`structures_x*.png`, banc gestes_lisibles : pot, ruche, pile, bac)
- **×1** : objets minuscules des deux côtés. La ruche se repère mieux à droite (toit clair). La maison et
  la lisière sont dans le champ.
- **×2** : pot, ruche, pile et bac se lisent des deux côtés. L'ancien est en volumes simples et sombres, les
  splats sont plus clairs et détaillés (rondins, planches).
- **×4** : ancien = caisses brunes à 2 tons (le bac et le pot se ressemblent). Splats = bac à planches, pot
  évasé, ruche à toit de tôle avec abeilles, pile de rondins. Ils sont bien plus identifiables.
- **×8** : à gauche, la pile est un escalier de planches et les abeilles des ronds jaunes. À droite, de
  vrais rondins, des abeilles modelées et un bac planché. Net avantage aux splats.
- **×16** : à gauche, la pile = 3 planches plates à 2 tons. À droite, des rondins cylindriques avec bouts
  coupés, propres.
- **×32** : à gauche, 2 tons et des bords nets. À droite, les rondins restent nets, avec de fines lignes
  d'écorce et des cernes en bout. C'est le meilleur cas de la planche pour les splats.

### Sol (`sol_x*.png`, banc sol_canvas : traces, paillis, cuvettes, sec)
- **×1** : à gauche, damier brun-rose net (plots lisibles un par un). À droite, sol beige marbré : les plots
  se lisent moins bien, mais paillis et objets ressortent mieux. La **lisière** (prairie autour) est quasi
  identique des deux côtés à ×1-×2, alors que la bascule a bien pris (journal : « kit généré »).
- **×2** : les traces (raies de grelinette, cuvettes, empreintes) se lisent des deux côtés. Les paillis sont
  plus riches à droite. La mosaïque de gauche est plus « pixel-art ».
- **×4** : à gauche, plots en carrés à texture fine, avec traces et paillis en petits sprites. À droite, sol
  bosselé à mottes et paillis en masses texturées. L'aspect « paillé partout » de D146 c y est déjà
  visible.
- **×8** : à gauche, la texture du sol est agrandie en **gros pixels** (bloc de ~8 px), donc pixel-art
  grossier mais cohérent. À droite, mottes et galets en relief avec ombre douce.
- **×16** : à gauche, gros carrés (~16 px) et cuvettes en disques à paliers. À droite, **galets en bosses
  molles** (les « tas de patates » de D145) sur un aplat marbré.
- **×32** : à gauche, mosaïque de carrés de ~32 px (texture basse définition très agrandie). L'ancien sol
  n'a **aucun détail propre au grand palier**, il agrandit seulement (constat R9 : pas cassé mais vide).
  À droite, galets ovoïdes à bord doux, pas du pixel-art.

### Faune / champignons (`faune_x*.png`, banc gestes_lisibles, limaces + 4 carpophores synthétiques)
- **×1** : aucun carpophore ni aucune bête visible des deux côtés (sous le seuil LOD). Seul le sol diffère.
- **×2** : à gauche, **aucun carpophore**. À droite, 4 carpophores minuscules. Seuil de LOD différent :
  l'ancien attend ×4.
- **×4** : à gauche, carpophores en icônes pixel-art **grandes et franches** (cèpe, amanite à pois, coprin,
  pleurotes gris). À droite, les mêmes espèces modelées, **2× plus petites**. Les limaces sont à peine
  visibles des deux côtés.
- **×8** : à gauche, très lisibles, mais en aplats à 2-3 tons avec bords en escalier. À droite, volumes
  modelés (chapeau à lamelles, pied bulbeux) qui restent nets.
- **×16** : à gauche, amanite = 3 aplats et 2 carrés blancs (pixel-art dessiné et assumé). À droite, chapeau
  rouge en anneaux et verrues en boules, net. La limace est un trait des deux côtés.
- **×32** : seule la limace est au centre. Elle est fine et à la même taille des deux côtés (elle ne grandit
  pas avec le palier). À droite, son corps est plus modelé.

## Synthèse pour D145 (lecture de l'agent, à confronter à l'œil de Nico)
- **Les splats gagnent** sur la maison à ×1-×4 et sur les structures à tous les paliers : volumes
  identifiables, matière lisible.
- **Les splats perdent leur caractère pixel-art** au-delà de ×8 sur les **matières de surface** : grain des
  pierres de la maison, galets du sol. On y voit des bosses molles et un moucheté. C'est exactement le
  soupçon de Nico.
- **Plantes** : les splats changent peu de chose. Feuilles et troncs restent vectoriels aux deux bouts ;
  seuls les organes (chatons) et le sol autour changent.
- **Ancien sol** : il n'a pas de détail propre aux grands paliers, seulement une texture agrandie (R9 :
  « vide », pas cassé). **Ancien carpophores** : pixel-art dessiné franc et plus gros, mais invisible à ×2.
- Aucun ancien rendu **absent ou cassé** sur les 5 familles. Le seul trou vu (carpophores absents à gauche
  au 1er essai) était un artefact du banc : `RebuildWorld` recrée la couche à la bascule. Il est corrigé
  dans le banc en reposant les carpophores, sans toucher au rendu.
