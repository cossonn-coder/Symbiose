# Backlog — SYMBIOSE

> **Index de pointeurs.** Depuis le tronçon ③ du sprint de rangement
> documentaire (2026-07-22), le backlog est **éclaté par thème** sous
> `docs/<type>/<theme>/backlog_<theme>.md` — même convention que
> [`journal.md`](journal.md). Ce fichier ne contient plus d'entrée de sprint :
> il dit où elles vivent. Pour ajouter un sprint au backlog, écrire sa ligne
> dans le fragment de son thème (et créer le fragment si le thème n'en a pas).
>
> Chaque sprint à venir possède un **kickoff autosuffisant** sous
> `sprints/<type>/<theme>/` — les sprints actifs suivent la **même taxonomie**
> que `docs/` depuis le tronçon ⑤ (cf. `docs/ARBORESCENCE.md` §7). À l'ouverture
> d'une nouvelle session, donner à Claude l'instruction « lis
> `sprints/<type>/<theme>/sprint_X/00_etat.md` » suffit à reprendre sans le
> contexte de la session précédente.
>
> Dette technique → [`DETTE.md`](DETTE.md) · Journal → [`journal.md`](journal.md)
> · Carte de la documentation → [`docs/ARBORESCENCE.md`](docs/ARBORESCENCE.md)

## Sprint en cours

**File au 2026-12-03 (Nico)** : `sprint_icones_splats` (**non retenu**, grilles faites main rétablies) → ~~**[D147](DETTE.md) outillage du rapport perf**~~ **CLOS côté code le 2026-12-03** (`sprint_rapport_perf` ①②③, golden intact ; F5 C / Maj+C au retour du PC ; planche ancien ↔ splats : `sprints/meta/outillage/sprint_rapport_perf/planche/README.md`) → `/conception` [D145](DETTE.md) **FIGÉE le 2026-12-03** (absorbe [D146](DETTE.md) + [D144](DETTE.md)) → `sprint_passe_pixelart` **CLOS à ③ le 2026-12-04** (stylisation à reconcevoir) → `/conception` **STYLISATION « style tomate » FIGÉE le 2026-12-04** → `sprint_stylisation_pixelart` **CLOS côté code le 2026-12-09** (①→⑥, golden `bce813af…` intact ; planche jeu vs maquette `sprints/_clos/sprint_stylisation_pixelart/planche/06_jeu_vs_maquette_x*.png` ; F5 complet attendu au nouveau PC, liste au §F5 de son `00_etat.md`) → **PROCHAIN** : `/conception` [D146](DETTE.md) **au nouveau style** (porte, fenêtres, sol nu/paillé, allées, pollen + reliquats de la stylisation : arêtes de la maison au pixel interne, butineurs taille nature, portraits au soleil sud ; stash « pixelart④ partiel » à relire). → `/conception` D146 **FIGÉE le 2026-12-09** (absorbe [D148](DETTE.md)) → `/sprint-auto sprint_retours_f5_splats` (7 tronçons, golden intact). → `sprint_retours_f5_splats` **CLOS côté code le 2026-12-09** (①→⑦, golden `bce813af…` intact ; densité 8 basculée à ×16/×32, ×2 en densité 2, ×0,5 en aplats, sol nu sombre + allées, ombres 0,45, liseré du vivant, onglet Semis intérieur ; planche `sprints/rendu/splatting/sprint_retours_f5_splats/planche/07_jeu_vs_maquette_x*.png`) → **PROCHAIN** : **F5 complet de Nico** (liste exhaustive au §F5 de `sprints/rendu/splatting/sprint_retours_f5_splats/00_etat.md`) ; reliquats en [D146](DETTE.md) (r)(t)(u)(v)(w), [D148](DETTE.md), [D143](DETTE.md) (`serrage`). → `/conception` D146 (t) **FIGÉE le 2026-12-09** (critère fluidité ×16/×32) → `sprint_cuisson_cadree` **CLOS côté code le 2026-12-10** (① outillage, ② poses atteignables : réservés vides 72-75 % → 0 % [VM, n=1], ③ sauté (porte fermée [VM] : à-coups de pan = pinceau CPU, versé en [D146](DETTE.md) (t)), golden `bce813af…` intact) → **F5 VALIDÉ le 2026-12-10** (pan fluide, porte ③ reste fermée ; sprint archivé sous `sprints/_clos/sprint_cuisson_cadree/` ; retours → [D146](DETTE.md) (q)(t)(x), [D148](DETTE.md) bug semis) → **PROCHAIN** : F5 des blocs A-D de `sprint_retours_f5_splats` toujours attendu. → `/conception` D146 (q)(x) + D54 (a) **FIGÉE le 2026-12-10** (`docs/joueur/interface/conception_fenetre_meteo_rose.md`) : fenêtre météo en splats réductible, débloquée par une lettre du vieux Gaston au palier 1 `météo` ; girouette coq sur la cheminée (Atelier) ; anémomètre devant la porte (palier 2, 2ᵉ lettre) ; banc du vent qui forcit/faiblit → `sprint_fenetre_meteo_rose` **CLOS côté code le 2026-12-10** (①→⑥, golden `bce813af…` intact, pont 0.6.28 ; planche `sprints/joueur/interface/sprint_fenetre_meteo_rose/planche/instruments.png`) → **PROCHAIN** : F5 du sprint au nouveau PC (checklist §F5 de son `00_etat.md`) ; décision ouverte : palier 1 `météo` automatique à la 1ʳᵉ stagnation froid. Outils incarnés + usure → [D149](DETTE.md). → F5 partiel du 2026-12-10 → [D150](DETTE.md) (b)(c) **conçus** → `sprint_beau_temps_toit` **CLOS côté code le 2026-12-10** (① soleil plein + ciel nu par beau temps, ② anémomètre sur le faîtage ; golden `bce813af…` intact ; planche `sprints/_clos/sprint_beau_temps_toit/planche/instruments_x1.png`) → **F5 VALIDÉ le 2026-12-11, sprint archivé (`sprints/_clos/`), D150 fermée** → retours en **D151** (deux noms pour « ciel dégagé », pas de texte sous l'encart météo — à concevoir avec D54 (a)). → `/conception` D151 **FIGÉE le 2026-12-11** (`docs/joueur/interface/conception_encart_muet.md`) : encart muet aux paliers 1-2, lecture au palier 3 alignée sur le dessin → `/sprint-auto sprint_encart_muet` (2 tronçons, golden intact, pont 0.6.29) → `sprint_encart_muet` **CLOS côté code le 2026-12-11** (① gate moteur `ciel.lisible`, ② encart muet + lecture tirée de l'image peinte ; golden `bce813af…` intact ; planche `sprints/joueur/interface/sprint_encart_muet/planche/encart_muet.png`) → **PROCHAIN** : F5 de Nico (checklist §F5 de son `00_etat.md`). → `/conception` [D149](DETTE.md) **FIGÉE le 2026-12-11** (`docs/joueur/outils/conception_outils_incarnes.md`) : outils incarnés (trouvés / commandés / construits), usure par pièce, appentis à bois tracé, Atelier qui construit, boîte aux lettres en lisière, frêne → `sprint_outils_incarnes` **CLOS côté code le 2026-12-11** (①→⑦, golden `bce813af…` intact, pont 0.6.33 ; vue : outils au jardin en pièces cuites, saisie/repos à la palette, onglets Atelier-construire / Appentis / catalogue d'objets au Magazine, boîte aux lettres + chemin de terre dans la lisière, réglage « garder le bois », banc `tools/capture_vm.sh -b full -X`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/joueur/outils/sprint_outils_incarnes/00_etat.md`) ; ouvertes [D152](DETTE.md) (fenêtre de plantation) et [D153](DETTE.md) (Atelier bâtiment). → `/conception` [D155](DETTE.md) **FIGÉE le 2026-12-15** → `sprint_riviere_chemin_splats` **CLOS côté code le 2026-12-16** (①→⑥, golden `bce813af…` intact, pont 0.6.35 ; rivière en splats avec courant/glace/pluie, ouvrages visibles, chemin en terre battue + passerelle/marches, plus de vert uni au bord du jardin ; bancs F5 `chemin_riviere`, `chemin_falaise`, `ouvrages_lisiere`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/rendu/splatting/sprint_riviere_chemin_splats/00_etat.md`). → **F5 JOUÉ le 2026-12-16** (retours → [D157](DETTE.md)-[D161](DETTE.md)) → `/conception` D157 **FIGÉE le 2026-12-16** (`docs/rendu/splatting/conception_retouches_riviere_chemin.md`) → `sprint_retouches_riviere_chemin` **CLOS côté code le 2026-12-16** (①→⑤, golden `bce813af…` intact ; chemin jamais côté falaise, passerelle à 2 garde-corps + lampions, piste effacée, rivière bord à bord + confluence ; bancs F5 `chemin_riviere`, `chemin_falaise`, `rivieres_confluence`) → → **F5 VALIDÉ le 2026-12-16, sprint archivé, D157 fermée** (coins vert uni rattachés à [D158](DETTE.md) ; graine réglable dans Paramètres du launcher) → **PROCHAIN** : `/conception` [D158](DETTE.md) (topologie : géologie + érosion), puis D159/D160. → D158 **en pause** ; `/conception` [D156](DETTE.md) **FIGÉE le 2026-12-16** → `sprint_ombres_murs` **CLOS côté code le 2026-12-16** (①→③, golden `bce813af…` intact ; ombres des plantes sur la façade sud, le pan sud du toit, le compost/la ruche, les pots/bacs et la boîte aux lettres ; banc `ombre_mur`, planche `sprints/_clos/sprint_ombres_murs/planche/`) → **F5 VALIDÉ le 2026-12-16** (« c’est très bien »), sprint archivé (`sprints/_clos/`), D156 fermée → **PROCHAIN** : reprise de `/conception` [D158](DETTE.md) (en pause), puis D159/D160. → D158 **reste en pause** (Nico, 2026-12-16) ; `/conception` [D153](DETTE.md) **FIGÉE le 2026-12-16** (`docs/joueur/outils/conception_atelier_eau.md`) → **série ATELIER & EAU, 9 petits sprints en séquence** sous `sprints/joueur/outils/` (golden intact partout) : `sprint_inventaire_outils` → `sprint_appentis_visible` → `sprint_atelier_batiment` → `sprint_brouette` → `sprint_eau_arrosoir` → `sprint_tonne_eau` → `sprint_pergola_construite` → `sprint_vannerie` → `sprint_reliquats_frene` → **PROCHAIN** : `/sprint-auto sprint_inventaire_outils`. → `sprint_inventaire_outils` **CLOS côté code le 2026-12-16** (①②, golden `bce813af…` intact, pont 0.6.36 ; outils portés gardés dans 2 cases sous la palette (+1 panier), poser au sol / ranger depuis la case, plus de reposé au changement de geste ; banc `tools/capture_vm.sh -b full -X`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/joueur/outils/sprint_inventaire_outils/00_etat.md`), puis `/sprint-auto sprint_appentis_visible`. → `sprint_appentis_visible` **CLOS côté code le 2026-12-17** (①②, golden `bce813af…` intact, pont 0.6.37 ; appentis au pignon en splats, tas de bois qui grandit, outils rangés pendus, clic → onglet Appentis ; corps de la maison raccourci côté appentis ; banc `tools/capture_vm.sh -b full -X`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/_clos/sprint_appentis_visible/00_etat.md`), puis `/conception` [D163](DETTE.md) (finitions de l'inventaire, retour F5 du 2026-12-17, sprint correctif inséré avant l'Atelier bâti), puis `/sprint-auto sprint_atelier_batiment`. → `/conception` D163 + [D167](DETTE.md) **FIGÉE le 2026-12-17** (`docs/joueur/outils/conception_finitions_inventaire.md`) → `sprint_finitions_inventaire` **CLOS côté code le 2026-12-17** (①②, golden `bce813af…` intact, pont 0.6.38 ; curseur = outil armé, ramassage corrigé, clic droit désarme, « Prendre », panier offert ; vrais outils couchés sous l'abri, pignon rétabli, gestes de l'automate ×2) → **F5 PARTIEL le 2026-12-17** : sprint archivé (`sprints/_clos/`, avec `sprint_appentis_visible`), D163 + D167 fermées ; reliquats → [D172](DETTE.md) (curseur ≠ outil, outil posé encore ramassé, hache qui abat toute la forêt, broyeur dans le panier en osier) et [D166](DETTE.md) enrichie (onglets plein écran montrant la pièce) → `/conception` [D172](DETTE.md) **FIGÉE le 2026-12-18** (`docs/joueur/outils/conception_reliquats_inventaire.md` ; hache laissée telle quelle → [D173](DETTE.md) lisière en individus ; panier → [D164](DETTE.md) contenants ↔ contenus) → `sprint_reliquats_inventaire` **CLOS côté code le 2026-12-18** (①②, golden `bce813af…` intact, pont 0.6.38 inchangé ; ramasser = armer, outil en main = jamais de ramassage, objet surligné au survol mains libres, l'objet refusé retombe ; banc `tools/capture_vm.sh -b full -X`, images `reliquats_*.png`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/joueur/outils/sprint_reliquats_inventaire/00_etat.md`), puis `/sprint-auto sprint_atelier_batiment`. Ouvertes à part : [D168](DETTE.md) inventaire = palette, [D169](DETTE.md) icônes dans les onglets, [D170](DETTE.md) automate complet, [D171](DETTE.md) graines au magazine. Ouvertes à part : [D164](DETTE.md) encombrement par volume, [D166](DETTE.md) intérieurs en splats. → `/conception` [D165](DETTE.md) **FIGÉE le 2026-12-18** (`docs/joueur/outils/conception_bornes_outils.md`) → `/sprint-auto sprint_lames_bornees` (3 tronçons) puis `/sprint-auto sprint_gestes_de_main` (4 tronçons), golden intact ; ouvertes [D174](DETTE.md) bornes des autres outils, [D175](DETTE.md) recherche au catalogue. → `sprint_lames_bornees` **CLOS côté code le 2026-12-18** (①②③, golden `bce813af…` intact, pont 0.6.39 ; un seul geste `couper`, la lame tenue borne et nomme taillé/coupé, scie + coupe-branches au catalogue en splats, refus de borne = curseur, case et branche en rouge ; banc `tools/capture_vm.sh -b full -X`, images `lames_*.png`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/joueur/outils/sprint_lames_bornees/00_etat.md`), puis `/sprint-auto sprint_gestes_de_main`. → `sprint_gestes_de_main` **CLOS côté code le 2026-12-18** (①→④, golden `bce813af…` intact, pont 0.6.40 ; clic bref = pincer aimanté, maintenu + glissé = tirer avec force ∝ durée, main 5 états, plante qui se tend ; banc `tools/capture_vm.sh -b full -X`) → D165 close côté code, reliquats [D176](DETTE.md) → **PROCHAIN** : F5 de Nico des deux sprints D165 (checklists §F5 de `sprints/joueur/outils/sprint_lames_bornees/00_etat.md` et `sprints/joueur/gestes/sprint_gestes_de_main/00_etat.md`), puis `/sprint-auto sprint_atelier_batiment`. → `sprint_atelier_batiment` **CLOS côté code le 2026-12-18** (①②③, golden `bce813af…` intact, pont 0.6.42 ; lettre de Gaston, Atelier posé sur 6×4 plots avec chantier de 3 semaines, effets de milieu, vue en splats + pose fantôme jugée par le moteur, debug Maj+F10 ; banc `tools/capture_vm.sh -b full --atelier`) → **PROCHAIN** : F5 de Nico (checklist §F5 de `sprints/joueur/outils/sprint_atelier_batiment/00_etat.md`), puis `/sprint-auto sprint_brouette`. Ouvertes : [D177](DETTE.md) nichoirs écrêtés (à trancher), [D178](DETTE.md) reliquats de vue. → `/conception` [D166](DETTE.md) **FIGÉE le 2026-12-20** (`docs/rendu/splatting/conception_interieurs_splats.md`) : intérieurs en splats, pièce de face plein écran → `/sprint-auto sprint_interieur_appentis` (4 tronçons) puis `/sprint-auto sprint_interieur_atelier` (2), golden intact ; ouverte [D179](DETTE.md) (dehors). → `/conception` [D177](DETTE.md) **FIGÉE le 2026-12-20** (`docs/faune/pollinisation/conception_nids_pollinisateurs.md`) : terme NID qui limite osmie + bourdon, hampes sèches debout, couvain d'hiver, nichoir en cannes de bambou → `/sprint-auto sprint_nids_pollinisateurs` (6 tronçons, golden re-figé annoncé au ① et au ②), à lancer après les sprints d'intérieurs ; ouvertes [D180](DETTE.md)-[D184](DETTE.md). → `sprint_interieur_appentis` **CLOS côté code le 2026-12-20** (①→④, golden `bce813af…` intact, pont 0.6.43 ; `ranger(lieu)`, décor/outils/stock cuits au palier 2,66, pièce de face plein écran ; banc `tools/capture_vm.sh -b full --interieur appentis`) → **PROCHAIN** : `/sprint-auto sprint_interieur_atelier`, puis `/sprint-auto sprint_nids_pollinisateurs` ; F5 de Nico (checklist §F5 de `sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md`). → **retour Nico sur la planche (2026-12-20)** : pièce plate (orthographique), il manque la perspective et l'établi de jardin → [D185](DETTE.md) ouverte, `sprint_interieur_atelier` **EN ATTENTE** → **PROCHAIN** : `/conception` [D185](DETTE.md) (révision de D166 I1), ou `/sprint-auto sprint_nids_pollinisateurs` qui n'en dépend pas. → `/conception` D185 **FIGÉE le 2026-12-20** (`docs/joueur/outils/conception_abri_etabli.md`) : pièces en perspective, abri de jardin neuf, établi complet à l'atelier, un mini-jeu par action → **série de 4 sprints, golden intact** : `/sprint-auto sprint_abri_jardin` (2) → `sprint_perspective_interieurs` (4) → `sprint_interieur_atelier` réécrit (4) → `sprint_minijeux_atelier` (5) ; F5 en fin de série. `sprint_nids_pollinisateurs` reste lançable à part.

**Sprint FLUIDITÉ AN 2 (D114 recadrée) CLOS le 2026-10-23** (`/sprint-auto`, ①→⑤, golden `fecccded…` jamais re-figé, pont 0.5.57) : tick an 2 −21,8 % [n=3+3 runs entrelacés, VM], réponse −37 %, cadence banc E 1 s/sem 7,5 → 3,0-3,75 s/sem [n=8 runs, VM] ; cible PC ≤ 1,5 s/sem **non tenue sur VM**, à trancher par **3 rapports PC** (protocole `sprints/perf/fluidite/sprint_fluidite_an2/00_etat.md` §F5) ; D114 close → [D116](DETTE.md) (poste restant). F5 Nico de nouveau possible. **Prochain = 2, sprint B vue (D112) → `/conception`.** **File priorisée validée par Nico le 2026-10-22 (retour F5), à faire DANS L'ORDRE :**

1. ~~**Sprint A « le sol qui respire »**~~ CLOS 2026-10-23 (moteur, [D111](DETTE.md)) → `/conception` : bilan hydrique (le sol
   se dessèche), champignons (bois mort au sol, fructification la semaine après la pluie, ~10 espèces
   comestibles / vénéneuses / psychédéliques avec leurs voix), nectar par espèce. Puis re-mesurer D110 (g).
1bis. ~~**URGENT — perf du tick**~~ CLOS 2026-10-23 (sprint FLUIDITÉ AN 2, D114 close → [D116](DETTE.md) : rapports PC à fournir) ; **rapports PC reçus le 2026-10-26** : 3,33-3,75 s/sem [n=3 runs, PC], cible recadrée à ≤ 2 s/sem → `/conception` D116 + lisière D112 (c)(j). **CONÇU le 2026-10-26** → sprint `sprints/perf/fluidite/sprint_fluidite_pc/` (4 tronçons : banc 3 phases + instruments, bug F10, lisière DA SNES ×2), prêt pour `/sprint-auto sprint_fluidite_pc` ; puis 1 run PC → 2ᵉ `/conception D116` (leviers). **Sprint CLOS le 2026-10-26** (①→④, golden intact `fecccded…`, pont 0.5.58) : banc 3 phases + instruments, bug F10 tracé, lisière DA SNES complète ; **attend le run PC de Nico** (protocole `00_etat.md` §F5) → 2ᵉ `/conception D116`. **Run PC reçu + 2ᵉ `/conception D116` FIGÉE le 2026-10-26** → sprint `sprints/perf/fluidite/sprint_fluidite_pc_leviers/` (5 tronçons, golden intact : outil à-coup de zoom, butineurs/pollen en lot, décor et plantes prêts par palier, pont delta 0.6.0, lisière côté caméra devant + bilan) — **prochain = `/sprint-auto sprint_fluidite_pc_leviers`**, puis 1 run PC → 3ᵉ temps D116 (moteur si 2 s/sem non tenu). Retours visuels hors sprint inscrits en D112 (k)(l)(m). **Sprint LEVIERS CLOS le 2026-10-26** (①→⑤, golden intact `fecccded…`, pont 0.6.0) : outil à-coup de zoom (touche Z), butineurs/pollen en lot, décor/plantes prêts par palier, pont delta, lisière côté caméra devant le jardin ; VM phase A 2,80 → 2,10 s/sem, B 1,67 → 1,32 s/sem [n=1 run chacun, VM] — **attend le run PC de Nico** (protocole `sprints/perf/fluidite/sprint_fluidite_pc_leviers/00_etat.md` §F5) → 3ᵉ temps D116 (moteur si 2 s/sem non tenu), puis D112 vue. **Run PC reçu le 2026-10-29 → D116 CLOSE par Nico** (2,23-2,86 s/sem [n=1 run, PC], jugé suffisant pour tester ; archivée lot I de `DETTE_ARCHIVE.md`). **Prochain = 2, D112 vue → `/conception`.** **Run PC reçu le 2026-10-27** (A 2,78 s/sem [n=1 run, PC], cible non tenue) → **sprint PARTAGE (3ᵉ temps D116) CLOS côté code le 2026-10-28** (①→④, golden intact `fecccded…`, pont 0.6.0) : GC gelé, `_snapshot` par segment, régulateur 15 FPS en retard, banc de partage, instruments GPU au rapport Z ; VM A 2,10 → 2,01 s/sem [n=1 run chacun, VM] — **attend UN run PC** (protocole + règles de lecture `sprints/perf/fluidite/sprint_fluidite_pc_partage/00_etat.md` §4), puis D112 vue.
2. **Sprint B « ce qui est cassé à l'écran »** (vue, [D112](DETTE.md)) : bêtes et carpophores non dessinés,
   maison en verre, périphérie qui exige F10, bugs de la heatmap du vent + vent en tête de F6, jauges Maj+F3,
   F11 « spray ».
   **CONÇU le 2026-10-29** (`/conception D112`, périmètre = tout D112 + brief DA 16 bits de Nico) → sprint
   `sprints/rendu/pixelart/sprint_casse_ecran/` (7 tronçons, golden intact : charte + banc de mesure, défauts,
   palette indexée + éclat côté soleil, paliers hauts dans la même grammaire, faune en icônes, lisière animée,
   bilan) — **prochain = `/sprint-auto sprint_casse_ecran`**. Nuit → [D117](DETTE.md).
   **Sprint CLOS côté code le 2026-10-30** (①→⑦, golden intact `fecccded…`, pont 0.6.1) — **attend le F5 de Nico**
   (protocole `sprints/rendu/pixelart/sprint_casse_ecran/00_etat.md` §F5) ; restes (o)→(s) en [D112](DETTE.md), dont
   à-coups de zoom +20 % [VM] à confirmer au PC.
   **F5 de Nico le 2026-10-30 → D112 FERMÉE** (archive lot J). Retours répartis en 3 dettes ouvertes en échange de
   D112/D99/D110 : [D118](DETTE.md) DA partout + **fiche morphologique par espèce → sprite** + rivière Est animée + perf
   ×32 (7 FPS) et à-coups ; [D119](DETTE.md) faune (densités réelles : le hérisson est un visiteur, ~0,01 individu
   attendu sur 400 m² ; bêtes qui s'activent) ; [D120](DETTE.md) monde `full` (tout a faim, carence K, mare au NE).
   **Prochain = choix de Nico** entre D120 (moteur, rapide), D118 (A) (conception morphologique, gros) et D119.
   **D120 CONÇUE le 2026-10-30** → `sprints/champs/sol/sprint_sol_nourricier/` (5 tronçons) — **code CLOS le 2026-10-30 (golden `4c696821…`), F5 Nico reçu → D120 FERMÉE**, retours mare → **D121** → `sprints/champs/eau/sprint_mare_vivante/` **code CLOS + F5 validé le 2026-10-30 → D121 FERMÉE** ; **D122 calendrier** (deux conventions de saison dans le moteur, ~11 sem. de décalage) **CONÇUE le 2026-10-30** → `sprints/champs/climat/sprint_calendrier_unique/` (4 tronçons : mesure → décalage climat → recalibrage → vue) **code CLOS le 2026-10-30** (golden `bfe6f889…`) **F5 validé le 2026-11-02 → D122 FERMÉE**, retours → **D123** (automne invisible, à concevoir) + **D119 (c)** (butineurs dès l'an 1) ; **D123 CONÇUE le 2026-11-02** → `sprints/rendu/ambiance/sprint_automne_visible/` (6 tronçons, avec les arbres de D118) **code CLOS le 2026-11-02** (golden `ac48b170…`), **F5 validé le 2026-11-02 → D123 FERMÉE**, retour → **D124** (branches des arbres de lisière en hiver, marguerites en quadrillage) **CONÇUE le 2026-11-02** → `sprints/rendu/ambiance/sprint_lisiere_nue/` (3 tronçons) **code CLOS le 2026-11-02** (golden `ac48b170…`, pont 0.6.4), **F5 validé le 2026-11-02 → D124 FERMÉE**, retours → **D125 FERMÉE le 2026-11-02** (brume, zoom, neige) → **D126 trèfle dominant CONÇUE le 2026-11-02** → `sprints/vegetal/catalogue/sprint_trefle_dominant/` (4 tronçons) **code CLOS le 2026-11-04** (golden `a10b7225…`, pont 0.6.5), **F5 validé le 2026-11-04 → D126 FERMÉE**, reste → **D127** (pires ticks au PC, à trancher au prochain rapport C, pont 0.6.6) ; puis le reste de D118 (**formes des plantes CONÇUES le 2026-11-04** → `sprints/rendu/pixelart/sprint_formes_plantes/`, 6 tronçons, golden intact visé, prochain = `/sprint-auto sprint_formes_plantes`), puis D119. **À-coups de tick notés** (pire tick 10,2 s en s67 contre 4,5 s en s72 à plantes égales [n=1 run, PC]) : Nico, « ça gène oui mais pas au point que ça soit injouable », pas de sprint pour l'instant.
   **`sprint_formes_plantes` CLOS côté code le 2026-11-05** (reste de D118 (A), golden `a10b7225…`, pont 0.6.8) : F5 attendu ; D118 réduite. **Prochain = D119 après F5.**
   **`sprint_houppier` CLOS côté code le 2026-11-05** (①→⑤, golden `a10b7225…`) : F5 attendu, §F5 de son `00_etat.md` ; D118 réduite. **Prochain = D119 après F5.**
   **D129 CONÇUE le 2026-11-05** → `sprints/vegetal/croissance/sprint_verger_vivant/` (4 tronçons : bourgeons dormants, floraison réaliste, fruits par cohorte, vue fleurs et fruits ; golden intact attendu). **Code CLOS le 2026-11-06** (①→④, golden `a10b7225…`, pont 0.6.9) : F5 attendu, cf. `00_etat.md` §F5.
   **D127 outillage des runs longs CONÇU le 2026-11-06** → `sprints/perf/run_eternel/sprint_chronique_especes/` (4 tronçons, golden intact : causes de mort lues au carnet, chronique des espèces côté serveur, outil sans écran + run `verger_mur` 200 ans sur la VM, section du rapport C) — **CLOS le 2026-11-06** (①→④, golden `a10b7225…` intact, pont 0.6.10, F5 rapport C attendu) ; reste dans D127 : relève des ligneux morte à l'ombre (à concevoir), pires ticks PC.
   **D130 relève des ligneux CONÇUE le 2026-11-06** → `sprints/vegetal/regeneration/sprint_releve_ligneuse/` (5 tronçons, golden inchangé attendu : banque de semis, pose sous la couronne, figuier réaliste à rejets, mesure 200 ans `verger_mur`, vue). **Suivant : D42 dispersion animale** (merle, geai), décision Nico.
   **Frein des rejets du figuier (reliquat D130) CONÇU le 2026-11-09** → `sprints/vegetal/regeneration/sprint_frein_rejets_figuier/` (5 tronçons, golden inchangé attendu : pas de clonage en hiver, rejets de souche à la mort, puis après une perte de couronne, voix + mesure 200 ans, vue Godot qui absorbe le ⑤ de la relève). **CLOS côté code le 2026-11-09** (①→⑤, golden `a10b7225…` intact, pont inchangé, F5 attendu) ; sprint relève CLOS par absorption ; **F5 validé le 2026-11-09, D130 fermée** (lot Q de `DETTE_ARCHIVE.md` ; extinction du figuier et du pommier vers l'an 175 acceptée, cohérente avec le modèle). Puis D42. D131 (gel des rameaux) ouverte.
   **D42 zoochorie CONÇUE le 2026-11-09** → `sprints/faune/vie_macro/sprint_zoochorie/` (8 tronçons : grain sauvage, chute unifiée + glandée + chêne/hêtre fruitiers, noisetier, merle + perchoir, geai + écureuil + ceinture, mulot (golden re-figé annoncé), voix + mesure 200 ans + banc `nucleation`, vue Godot). Prêt pour `/sprint-auto sprint_zoochorie`. **CLOS côté code le 2026-11-12** (①→⑧, golden `b4a921f8…`) : F5 attendu sur le banc `nucleation` (§REPRISE du `00_etat.md`) ; D132 (relève du verger), D133 (perchoir jamais ouvert en jeu), D134 (reliquats §7) ouvertes.
   **`sprint_houppier` CONÇU le 2026-11-05** → `sprints/rendu/pixelart/sprint_houppier/` (5 tronçons, golden intact attendu) : arbres denses, grimpantes sans fin de pousse, fruits des arbres. Passe avant D119 (décision Nico).
   **REFONTE DE L'ACCÈS AUX GESTES CONÇUE le 2026-11-12** (D133 + D118 (b)-(e)) → `docs/joueur/gestes/conception_refonte_palette.md`, trois sprints sous `sprints/joueur/gestes/` : `sprint_acces_gestes` (4 tronçons, ferme D133) → `sprint_palette_tiroir` (3) → `sprint_icones_curseur` (4) ; golden intact. **`sprint_acces_gestes` CLOS côté code le 2026-11-12** (①→④, golden intact, pont 0.6.12, banc `acces_gestes`, F5 attendu). **`sprint_palette_tiroir` CLOS côté code le 2026-11-13** (①→③, golden intact, pont 0.6.13 : tiroir par familles, réglages cliquables, silhouettes des pressentis, Ctrl+molette, D118 (b)(c) ; recette F5 dans son `00_etat.md`). **`sprint_icones_curseur` CLOS côté code le 2026-11-13** (①→④, golden intact, pure vue : 46 icônes dans la palette maître, curseur à l'icône du geste, animations d'exécution et de refus, D118 (d)(e)). **Refonte close côté code ; prochain = F5 de Nico sur les trois sprints** (recettes dans leurs `00_etat.md`). **F5 reçu le 2026-11-13 → D133 close, retours en D136. GESTES LISIBLES CONÇU le 2026-11-13** (D136 (a)-(f)) → `sprints/joueur/gestes/sprint_gestes_lisibles/` (6 tronçons, golden intact) — **`sprint_gestes_lisibles` CLOS côté code le 2026-11-13** (①→⑥, golden intact, pont 0.6.16, banc `gestes_lisibles` + mode testeur touche B ; F5 attendu, recette dans son `00_etat.md`) — **F5 du banc joué le 2026-11-16 : gestes validés, reliquats en D136 (habitat incompris, tests à la main)** ; **tests à la main faits le 2026-11-16 : D136 (a)-(f) CLOS, reliquats → D136 (i), ouvertes D138 (le temps marque le jardin) et D139 (génétique thermique)** ; **D139 CONÇUE le 2026-11-16** → trois sprints sous `sprints/vegetal/genetique/` à lancer dans l'ordre : `sprint_genetique_infinitesimale` → `sprint_niche_thermique` → `sprint_caracteres_vivants` (cf. `docs/vegetal/genetique/backlog_genetique.md`) — **`sprint_genetique_infinitesimale` CLOS côté code le 2026-11-18** (golden `3927690e…`, pont 0.6.17, F5 attendu), **`sprint_niche_thermique` CLOS côté code le 2026-11-18** (golden `88cca899…`, pont 0.6.19, banc `niche_thermique`, F5 attendu ; reste `sprint_caracteres_vivants`), **`sprint_caracteres_vivants` CLOS côté code le 2026-11-18** (①→⑥, golden `db4d6b75…`, pont 0.6.20, banc `caracteres_vivants`, F5 attendu — D139 close côté code) ; à garder au backlog : **signal honnête de couleur après pollinisation** (la fleur fécondée change de teinte), caractères **`tuberisation` / `epines` / `profondeur_racinaire`** le jour où leur mécanique existe ; puis, dans l'ordre, `/conception` **outils_atelier** (tous les outils à trouver, fabriquer, réparer : mini-jeu visuel ; + la **brouette** (Nico 2026-11-16) : geste unique de DÉPLACEMENT DE MATIÈRE, vide puis remplie de ce qu'on a cliqué — feuilles mortes, compost, terre ; remplace l'icône d'`epandre` ; obtenue au catalogue, réparée à l'atelier ; **gros, à découper**) et `/conception` **automate_intention** (un automate qui joue pour la diversité, la récolte, la luxuriance). Restent : D136 (g) structures en volume, (h) paysage après la rivière, D137 fruits récoltés.
3. **À concevoir ensuite** : rosace des vents (objet à débloquer à l'atelier : direction + force) ;
   refonte esthétique de la périphérie (falaise / rivière / forêt sans continuité) ; zooms forts trop loin
   de la forme réelle des feuilles.

Fait hors sprint le 2026-10-22 : interrupteur **« Vigueur infinie (test) »** dans Paramètres, **ON par
défaut** pendant la phase de test (pont 0.5.49) — ⚠️ le repasser à OFF (`_vigueurInfinie` dans
`world/WorldView.Parametres.cs`) avant toute distribution (tranche 7 packaging).

Dernier sprint clos : **FLUIDITÉ AN 2** (ci-dessus, journal [`158`](journal/158_2026-10-23_sprint-fluidite-an2-CLOS.md)).

Précédent : **INFO-BULLE DU VIVANT** — **CLOS le 2026-10-22** (`/sprint-auto` ①→③, golden intact
`22768f33…`, pont 0.5.48) : bêtes et champignons nommés après observation en 3 saisons, rôle + abondance +
nourriture, seuil de visibilité des symptômes mesuré, voix « plante saine », Maj+F3 technique. **Reste F5 Nico**
(procédure `sprints/narration/semiologie/sprint_infobulle_vivant/00_etat.md` §F5). Journal :
[`154`](journal/154_2026-10-22_sprint-infobulle-vivant-CLOS.md).

Précédent : **PLANTE ASSEMBLÉE** — **CLOS le 2026-10-20** (`/sprint-auto` ①→⑦, golden intact
`22768f33…`, pont 0.5.46) : Decor/couvre-sol/maison en maillage, plantes en pages d'atlas communes (×4 VM
2 013 → 111 draw calls [VM, n=1]), banc accéléré Maj+E, kit d'éléments + plante assemblée à ×0,5/×1/×2,
corpus des signes + info-bulle 2 niveaux + Maj+F3 technique + onglet Signes. **Reste F5 Nico** (procédure PC
E + Maj+E, 3 questions de ressenti) et reliquats D110. Journal : [`153`](journal/153_2026-10-20_sprint-plante-assemblee-CLOS.md).

Précédent : **PERF VUE** — **CLOS le 2026-10-19** (`/sprint-auto` ①→⑤, golden intact `22768f33…`) :
banc E (touche E au F5), vie macro en présence (pont 0.5.45, fuite corrigée), ombres en un
maillage, à-coups GC/cuisson/priorité serveur. **PC de Nico : ×4 = 32,5 FPS** (avant 1-3), 60 FPS raté —
reste le seul rendu CPU (~2 000 draw calls, ~14 µs chacun). Doc : [`conception_perf_vue.md`](docs/perf/lod/conception_perf_vue.md) ;
journal [151](journal/151_2026-10-19_sprint-perf-vue-CLOS.md). **Ensuite : sprint « plante
assemblée »** (kit de sprites d'éléments réutilisables, silhouettes par palier au lieu de blobs,
pixels plus fins ; absorbe D109 d/e/f : draw calls ≲ 1 000 à ×4, chute à 5 FPS en accéléré, légende F1 coupée) + **légende des signes** (carnet = observé, encyclopédie = appris, info-bulle technique au survol plantes et animaux) — conçu (cf. ci-dessus).

Précédent : **RENDU VISIBLE (D106)** — **CLOS le 2026-10-16** (T1→T7, golden intact `22768f33…`) :
sol en un maillage par tuile · survol paresseux · marge + semaine paresseuse hors
champ · paliers ×0,5 → ×32 + tapis par plot · planche des paliers (touche **L**).
Reste **F5 Nico** (critère D1 : 30 FPS ×0,5-×2, 60 FPS ≥ ×4 sur son PC). Bilan :
`sprints/perf/lod/sprint_rendu_visible/00_etat.md`. Reliquats → D109.

Précédent : **JARDIN VIVANT (sprint A rendu)** — CLOS le 2026-10-15 (T0→T5) ; reste
F5 Nico (« le jardin est-il beau et vivant ? »). Doc :
[`conception_jardin_vivant.md`](docs/rendu/pixelart/conception_jardin_vivant.md).
**Prochain : sprint B** (faune D44 + ses paliers de zoom, champignons, fumée de
cheminée, eau) à concevoir (`/conception`) ; D108 états visuels du sol à concevoir.

Dernier sprint clos : **PÉRIPHÉRIE — le jardin n'est pas une île** (D73,
2026-07-26, `/sprint-auto` ①→⑦ + passe `/refactor`) — la périphérie cesse d'être
un décor : **ceinture de 4 secteurs cardinaux en vérité Python**
(`fields/peripherie.py`, **D92 refermée** — 4 côtés identiques 96,0 % → **2,7 %**,
falaise 0 % → **52,0 %** sur 300 000 seeds), **cinq flux entrants** (ombre de
lisière · abri poreux + champ neuf `eco.turbulence` · pluie de graines · nappe de
berge en condition aux limites · corridor `eco.lisiere` + `lisiere_w` par guilde),
**sept gestes** de paysage (`abattre`/`receper`/`eteter` gatés hache/serpe,
`endiguer`/`deriver`/`entailler` + `creuser` étendu au secteur) avec asymétrie de
réversibilité (trogne 5 ans · taillis 10 · canopée 30 · entaille **jamais** ·
ouvrage rompt à 8), bois rendu en **parcelles de litière `bois`** aux plots du
bord, érosion sur `structure_sol`/`om_stable`, **saule** au catalogue avec ses
5 voix, et `DecorLayer` qui **CONSOMME** le snapshot (couture D58·T4 consommée,
clic hors jardin → `cote`, protocole **0.5.41**) ;
`sprints/champs/peripherie/sprint_peripherie/00_etat.md` (golden `57c166d8…`
**INCHANGÉ du premier au dernier tronçon** — ceinture opt-in, aucun re-figeage ;
`dotnet build` vert ; perf dans le bruit ; reste **F5 Nico**, 6+6 points de
calibrage). **D73 CLOSE**, D92 absorbée, D93 périmée, D94 confirmée,
**D95→D99 ouvertes**.

Sprint clos précédent : **système de quêtes** (D79, 2026-07-24, `/sprint-auto`
①→⑤) — module MOTEUR joueur neuf `sim/quetes.py` (opt-in, conditions cumulées par
hook geste + conditions d'état sur snapshot hors tick, déclenchement déterministe
par palier/saison, plafond 6) + corpus de **lettres anonymes** `sim/quetes_corpus.py`
(voix épistolaire, progression diégétique #5) + récompenses (simples + rares :
vivace déjà enracinée par vraie croissance, structure gratuite ; outil différé
→ **D93**) + pont `courrier` + panneau C# `CourrierPanel` au hub + banc F5
`bancs/courrier.py` ; `sprints/joueur/automate/sprint_quetes/00_etat.md`
(golden INTACT `57c166d8…` de bout en bout, `dotnet build` vert, pont 0.5.40,
`test_quetes` 52/52, reste F5 Nico). **D79 CLOSE**.

(Sprints clos plus anciens : voir [`journal.md`](journal.md) — mémoire d'inoculum
du sol D10, migration des arbres D91, lisibilité du décor D83…)

## Backlog par thème

| Thème | Fragment |
|---|---|
| `champs/climat` | [climat](docs/champs/climat/backlog_climat.md) |
| `champs/eau` | [eau](docs/champs/eau/backlog_eau.md) |
| `champs/lumiere` | [lumière](docs/champs/lumiere/backlog_lumiere.md) |
| `champs/peripherie` | [périphérie](docs/champs/peripherie/backlog_peripherie.md) |
| `champs/sol` | [sol](docs/champs/sol/backlog_sol.md) |
| `faune/mycelium` | [mycélium](docs/faune/mycelium/backlog_mycelium.md) |
| `faune/pollinisation` | [pollinisation](docs/faune/pollinisation/backlog_pollinisation.md) |
| `faune/trophique` | [réseau trophique](docs/faune/trophique/backlog_trophique.md) |
| `faune/vie_macro` | [vie macroscopique](docs/faune/vie_macro/backlog_vie_macro.md) |
| `joueur/automate` | [jardinier automate](docs/joueur/automate/backlog_automate.md) |
| `joueur/gestes` | [gestes](docs/joueur/gestes/backlog_gestes.md) |
| `joueur/interface` | [fenêtrage UI](docs/joueur/interface/backlog_interface.md) |
| `joueur/maitrise` | [maîtrise](docs/joueur/maitrise/backlog_maitrise.md) |
| `joueur/outils` | [outils & conteneurs](docs/joueur/outils/backlog_outils.md) |
| `joueur/vigueur` | [Vigueur](docs/joueur/vigueur/backlog_vigueur.md) |
| `meta` | [transverse projet & portage C#](docs/meta/backlog_meta.md) |
| `meta/calibrage` | [calibrage global & bancs d'essai](docs/meta/calibrage/backlog_calibrage.md) |
| `narration/voix` | [voix narratives](docs/narration/voix/backlog_voix.md) |
| `perf/lod` | [LOD](docs/perf/lod/backlog_lod.md) |
| `perf/run_eternel` | [run éternel](docs/perf/run_eternel/backlog_run_eternel.md) |
| `perf/scatter` | [scatter](docs/perf/scatter/backlog_scatter.md) |
| `rendu/ambiance` | [ambiance](docs/rendu/ambiance/backlog_ambiance.md) |
| `rendu/spatial` | [modèle spatial & vue](docs/rendu/spatial/backlog_spatial.md) |
| `rendu/splatting` | [gaussian splats](docs/rendu/splatting/backlog_splatting.md) |
| `vegetal/allelopathie` | [allélopathie](docs/vegetal/allelopathie/backlog_allelopathie.md) |
| `vegetal/catalogue` | [catalogue](docs/vegetal/catalogue/backlog_catalogue.md) |
| `vegetal/croissance` | [croissance](docs/vegetal/croissance/backlog_croissance.md) |
| `vegetal/floraison` | [floraison](docs/vegetal/floraison/backlog_floraison.md) |
| `vegetal/genetique` | [génétique](docs/vegetal/genetique/backlog_genetique.md) |
| `vegetal/grimpantes` | [grimpantes & luxuriance](docs/vegetal/grimpantes/backlog_grimpantes.md) |
| `vegetal/sante` | [santé](docs/vegetal/sante/backlog_sante.md) |
| `champs/sol` | [pistes de génération de terrain](docs/champs/sol/backlog_generation_terrain.md) |
| `rendu/pixelart` | [pistes rendu pixel-art](docs/rendu/pixelart/backlog_pixelart.md) |
| `meta` | [archives + idées longue traîne](docs/meta/backlog_historique.md) |

## Kickoffs de dette dormante — `sprints/dette_kickoffs/`

> Écrits le 2026-06-06 : **un kickoff autosuffisant par dette sans sprint** (les
> dettes C# ont déjà les leurs : sprint_1/2/3/4). Carte + ordre recommandé + choix
> de design à trancher dans **`sprints/dette_kickoffs/00_index.md`**.

| Dette | Kickoff |
|---|---|
| D13 — Magazine de botanique | `sprints/dette_kickoffs/D13_magazine_botanique.md` |
| D14 — Carnet auto | `sprints/dette_kickoffs/D14_carnet_auto.md` |
| D15 — Extension du terrain par maîtrise | `sprints/dette_kickoffs/D15_extension_terrain.md` |
| D12.2 — Table palier→déblocage (après D13/D14/D15) | `sprints/dette_kickoffs/D12_2_table_deblocage.md` |
| D18 — Pages secrètes | `sprints/dette_kickoffs/D18_pages_secretes.md` |
| D19 — Organes comestibles (manger) | `sprints/dette_kickoffs/D19_organes_comestibles.md` |
| D23 — Catalogue d'arbres pérennes étendu | `sprints/dette_kickoffs/D23_catalogue_arbres.md` |
| D26 — Diversification écologique | `sprints/dette_kickoffs/D26_diversification_ecologique.md` |
| D30 — Champ structure/compaction du sol | `sprints/dette_kickoffs/D30_structure_compaction_sol.md` |
| D32 — Optimisation du LightField (perf) | `sprints/dette_kickoffs/D32_optim_lightfield.md` |

- **Climats et lieux au choix** (Nico, 2026-11-16, à concevoir `/conception`) : choisir à l'écran de sélection le climat et le lieu géographique (Normandie, Isère, Provence, Australie…), avec des quêtes propres au lieu. Première retombée : des bancs au climat aride (D138 (f)).
