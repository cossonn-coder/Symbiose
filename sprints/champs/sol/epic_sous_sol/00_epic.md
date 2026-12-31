# EPIC Sous-sol — état
**Étape** : 3. Dérouler (1 Cadrer · 2 Concevoir · 3 Dérouler · 4 Recette)
**Accords de Nico** : cadre le 2026-12-23 (« ok la terre au centre ») ; conception le 2026-12-23 (« 1.a 2.oui », à « d'accord pour tout figer ? ») ; recette : en attente.
**Page** : slug `c0b439c5-bc24-4748-bd20-ae4f95c10f51`, https://claude.ai/artifact/QoAT318oqEfXparRSWNTR2 (privée)
**Départ** : `23e635f8` (le jeu d'avant l'epic)

## Matière déjà là : elle entre dans l'epic, elle ne se refait pas
- **Racines et champignons (D195)** : `sprints/champs/sol/sprint_racines_sous_terre/00_etat.md` (14 décisions de Nico, prototypes mesurés),
  étude `docs/champs/sol/etude_sous_sol_racines_mycelium.md` (sources, profondeur des racines par espèce).
- **Eau du sol (D187, 1er volet)** : `docs/champs/eau/conception_eau_du_sol.md`, `sprints/champs/eau/sprint_eau_du_sol/`. Suspendu, à rouvrir pour trois profondeurs.
- **Relève des vivaces (D187, 2e volet)** : `sprints/vegetal/sante/sprint_jardin_perenne/00_etat.md` (diagnostic, deux prototypes au critère NON tenu),
  scripts dans son dossier `prototype/`.
- **Réseau fongique qui ne reçoit pas les sucres payés par la plante** : D142 (a).

## Dettes liées
Tableau fait après coup, le 2026-12-24 (règle de Nico : un epic commence par lire les dettes du sujet). Au cadrage, huit étaient citées ; D44, D102, D107, D108, D115, D138, D148, D158, D159 et D194 avaient été manquées. Rien n'est ajouté aux sprints figés.
Nico, 2026-12-24 : « on amendera l'epic si besoin ». Une de ces dettes peut donc y entrer, avec son accord, entre deux sprints.

| Dette | Dans l'epic ? | Pourquoi |
|---|---|---|
| D195 racines au-delà de la tuile ; D187 eau du sol et relève ; D142 (a) sucres du réseau | dans | le but même de l'epic |
| D108, D138 (f), D44 : la terre mouillée, claire, craquelée se voit | en partie | trois profondeurs 06 fait ces trois états ; litière, neige et banc aride restent en dette |
| D115 prairie qui remplace les pionnières | en partie | son banc est à rejouer à la clôture, puis à fermer s'il tient |
| D102 acidité et structure qui bougent à peine | dehors | relue le 2026-12-25 : peut se remesurer, `sprint_reseaux_fongiques` a fini de changer le phosphore |
| D107 canicule sans effet | dehors | relue le 2026-12-25 : elle vide de nouveau la terre, mais ne se voit presque pas ; elle peut se concevoir |
| D94 haies qui coupent le vent | dehors | l'abri garde de nouveau l'eau, mais ne se voit pas l'été : noté là |
| D30 tassement de la terre | dehors | cahier des charges ; rejoint D202, l'argile tassée qui se ferme |
| D41 mort par carence, D143 plante repiquée qui meurt, D132 relève du verger, D137 récolte | dehors | cahier des charges |
| D194 (a) eau du toit comptée deux fois, D148 (3) arroser un pot mouille la terre dessous | dehors | défauts d'avant, sans exigence ici |
| D158 relief et érosion, D159 crue de la rivière | dehors | autre système |
| D197, D198, D200, D201, D202, D205, D206, D207, D209 | dehors | nées pendant l'epic |
| D204 vent, chaleur et ciel qui ne sèchent plus la terre | dans, faite | amendement de Nico, 2026-12-24 (DEC-39) : `sprint_air_qui_seche`, close côté code le 2026-12-25 |

## Sprints, dans l'ordre
Ordre jugé par le scrummaster (mission 2, 2026-12-23) : « à reprendre », `sprint_trois_profondeurs` trop gros. Coupé en deux, comme `uptake.py` sépare déjà l'eau des minéraux.

| Sprint | Dossier | État | Commit de départ |
|---|---|---|---|
| `sprint_sous_sol_commun` | `sprints/champs/sol/sprint_sous_sol_commun/` | conforme | `8a7f46a3` |
| `sprint_trois_profondeurs` | `sprints/champs/sol/sprint_trois_profondeurs/` | conforme | `04696ce2` |
| `sprint_air_qui_seche` | `sprints/champs/sol/sprint_air_qui_seche/` | conforme | `e615d0e2` |
| `sprint_nourriture_racines` | `sprints/champs/sol/sprint_nourriture_racines/` | conforme | `70a42251` |
| `sprint_reseaux_fongiques` | `sprints/champs/sol/sprint_reseaux_fongiques/` | conforme | `a1e2f422` |
| `sprint_releve_vivaces` | `sprints/vegetal/sante/sprint_releve_vivaces/` | conforme | `c5e1e4da` |
| `sprint_lire_sous_terre` | `sprints/champs/sol/sprint_lire_sous_terre/` | conforme | `ce1a2d11` |

Ce que porte chacun :
1. **commun** : cellules du monde (tuiles, allées, ceinture), partage entre racines, levée sur le tapis bas.
2. **trois_profondeurs, l'eau** : profils par graine de monde (DEC-5, DEC-6), eau sur trois étages, drainage par le fond, arrosoir 40 mm, soif lue sur l'eau reçue, couleur de la terre, rives,
   réglages de la sphaigne ET du rossolis (`temp_min_growth` 0 °C, `photo_max` 2,5 : EX-17 en dépend). DEC-9 y est à l'essai.
2 bis. **air_qui_seche** (DEC-39, ajouté le 2026-12-24) : chaleur, ciel et vent sur la terre et les plantes, l'air des racines sur l'argile, drainer et dériver qui disent vrai.
3. **nourriture_racines** : minéraux sur trois étages, lessivage vers le milieu, retour des minéraux ralenti, froid et phosphore, feuilles pourpres, racines vivantes (DEC-17, budget à mesurer ici), gène de profondeur (DEC-24).
4. **reseaux_fongiques** : quatre réseaux, paie, moutarde, sorties décalées (DEC-19 à 23, DEC-30). EX-20 (pourpre) y est rejouée, le phosphore reçu change.
5. **releve_vivaces** : graines, touffes, gel, menu des ravageurs, pieds, rosettes filles du rossolis ; EX-32 (parasite à dix ans) ; accélère la faune en dernier (DEC-3).
6. **lire_sous_terre** : carnet, encyclopédie, trou creusé.

## Découvertes triées
| Découverte | Où va-t-elle |
|---|---|
| commun 05 : au pied de l'arbre les plantains vivent MIEUX, 100 % contre 63, 34 et 67 % [graines 42, 7, 2026, 1 partie chacune]. Cause corrigée au tri : l'eau, pas la grêle (sans grêle, 100 % contre 65, 42 et 67 % [mêmes graines]). Un arbre prend aussi peu d'azote | dans l'epic, EX-8 : `sprint_nourriture_racines` 04, relevé dès `sprint_trois_profondeurs` 03. Aucune décision contredite : l'essai à trois profondeurs va dans le bon sens |
| commun 03 : lire le jardin peut créer une cellule hors tuile, sans effet aujourd'hui | dans l'epic, EX-1 : `sprint_trois_profondeurs` 02 |
| commun 04 : `test_place_en_surface` et `test_parasite` passent de peu | dans l'epic, EX-7 : `sprint_trois_profondeurs` 02 |
| commun 03 : la terre se lasse un peu plus, +3 à +18 % [huit graines, 1 partie chacune] | dans l'epic, EX-33 : `sprint_releve_vivaces` 01 |
| commun 04 : le trèfle recule, la menthe s'éteint à une graine | dans l'epic, EX-33 et EX-35 : `sprint_releve_vivaces` 02 |
| commun 05 : une nuit à −17 °C tue net la consoude adulte [banc `allee`, graines 1 et 5] | dans l'epic, EX-38 (DEC-31) : `sprint_releve_vivaces` 03 |
| commun 05 : la même nuit tue net le figuier adulte | `DETTE.md`, D131 (existait) |
| commun 01 : `chrono_tick.py` et `releve_vraie_vitesse.py` ne suivent plus le tick coupé en deux | dans l'epic, EX-2 : `sprint_releve_vivaces` 04 |
| Dix suites de tests rouges avant le sprint ; golden et population sur des tuiles presque nues ; merle qui dépend de l'ordre des tuiles ; `/curator` qui ne voit plus les phases | `DETTE.md`, D199 (neuve) |
| commun 04 : rien ne freine une herbe au milieu de plantes hautes, sinon l'ombre | `DETTE.md`, D200 (neuve) |
| Quatre docs qui ne disent plus vrai ; la vie du sol baisse un peu | `DETTE.md`, D201 (neuve) |
| commun 06 : `épandre` vide tout le bac sur une parcelle | `DETTE.md`, D198 (existait) |
| `qi_local` et la chlorose lisaient zéro hors de la tuile | réparé au 03 ; `DETTE.md`, D195 mise à jour |
| `population_hash.txt` périmé ; `autotoxicite.emetteur_du_plot` appelée par personne | réglé au 03 : empreinte re-figée, fonction gardée exprès pour mémoire |
| profondeurs 03 : le tick monte de +14, +29 et +28 % sur cinq ans [graines 42, 7, 2026, lancés ensemble], par les plantes plus nombreuses | dans l'epic, EX-2 : `sprint_releve_vivaces` 04 (l'alerte n'y était pas) |
| profondeurs 03 : le bambou envahit, 97, 118 et 101 pieds à cinq ans, et a soif [graines 42, 7, 2026, 1 partie chacune] ; plus de soif à la mi-juillet que dans l'essai | dans l'epic, EX-35 : `sprint_releve_vivaces` 02 |
| profondeurs 03 : le haut se vide au pied d'un arbre adulte ; la survie y est maintenant plus basse qu'en terre libre | dans l'epic, EX-8 : `sprint_nourriture_racines` 04, consigne remise à jour |
| profondeurs 05 : le sable ne gagne au printemps que si l'azote du banc part au plafond | dans l'epic, EX-18 : `sprint_nourriture_racines` 04 ; déjà à la recette (UC-9) |
| correction 1 : en graine 5, la consoude flétrit avant les arbres [1 partie, hors exigence]. Cause probable, non mesurée : sa tuile est sur roche dès 20 cm | dans l'epic, EX-10 : `sprint_nourriture_racines` 04 ; rien à régler, c'est DEC-5 |
| verdict 2 : au banc `deux_terres`, trois graines valent une seule mesure | dans l'epic, bancs neufs : EX-19, EX-20 et EX-22 (`sprint_nourriture_racines` 04), EX-24, EX-28 à EX-30 et EX-45 (`sprint_reseaux_fongiques` 04) |
| profondeurs 02 : une argile pleine compte déjà en « excès d'eau » | dans l'epic, EX-33 : `sprint_releve_vivaces` 04, à relever sur dix ans |
| profondeurs 05 : le gel imposé ne gèle que la nuit, sur terre nue, en début d'année | dans l'epic, EX-38 et EX-39 : `sprint_releve_vivaces` 05 |
| profondeurs 03 : les racines suivent le profil de la cellule, pas celui de la tuile du pied | dans l'epic, EX-22 : `sprint_nourriture_racines` 03 |
| correction 1 : le port flétri lit l'eau qui arrive aux feuilles ; la première soif du carnet doit lire le même signe | dans l'epic, EX-41 : `sprint_lire_sous_terre` 01 |
| Fichiers au ras des 400 lignes de code : fiches de plantes, `serialize.py` | dans l'epic, EX-40 : `sprint_releve_vivaces` 01 ; EX-21 et EX-22 : `sprint_nourriture_racines` 04 |
| profondeurs 02 et 03 : vent, chaleur et ciel ne dessèchent plus la terre ni les plantes | `DETTE.md`, D204 (neuve) ; canicule : D107 (existait) |
| profondeurs 03 et correction 1 : la voix d'une plante dit « soif » en retard ; en pot, une trace d'embolie fait flétrir ; un pot percé verse hors des mm | `DETTE.md`, D201 (existait, élargie à tout l'epic) |
| profondeurs 03 et 04 : la cuvette creusée se vide l'été, la berge s'essuie, des plantes poussent au fond de la mare | `DETTE.md`, D202 (existait) |
| profondeurs 04 : l'automate arrose tard, et croit noyées les plantes de la mare | `DETTE.md`, D170 (existait) |
| profondeurs 02, 05 et 06 : `sans_herbivorie` ne protège plus, bancs `secheresse_sable` et `pluie_continue`, `capture_vm.sh` sans `dotnet` ; suites rouges, de dix à neuf | `DETTE.md`, D199 (existait) |
| profondeurs 06 : la terre mouillée, claire et craquelée se voit | `DETTE.md`, D44, D108 et D138 mises à jour, F5 à la recette |
| Marais d'argile, scène `HYDRAULIQUE`, plantes flétries tout l'hiver, rives, sable à égalité, arroser un pot | réglés au 03, à la correction 1 et par DEC-37 et DEC-38 ; arroser un pot : D148 (3), existait |
| EX-3 cite `om_active` pour l'humus, qui vaut 0 partout à l'ouverture (`om_stable` suit la graine) | rien à faire : son seuil ne lit que le relief et les profils |
| **air 02 : ce que le joueur voit moins.** Hors de la mare, plus une plante ne montre qu'elle étouffe dans une partie ordinaire ; trop arroser ne le montre guère non plus | à la recette, UC-4 (existait, complétée) ; dans l'epic, EX-33 : `sprint_releve_vivaces` 04, le signe au-delà de trois ans |
| **air 04 : ce que le joueur voit mal.** Une canicule du jeu ressemble à un beau temps | `DETTE.md`, D107 (existait, relue) ; à la recette, UC-3 |
| **air 04 : ce que le joueur voit mal.** L'été, un coin abrité ne se distingue pas | `DETTE.md`, D94 (existait) ; à la recette, UC-3 |
| air 03 et 04 : drainer ne change pas le sol à l'écran, ne dure pas l'hiver, et ne se mesure guère sur une parcelle à peine gorgée | à la recette, UC-4 (existait) ; EX-50 passe, rien à régler |
| air 04 : `drainer` parle d'un marais là où il n'y en a pas | `DETTE.md`, D201 (e) ; phrase d'avant l'epic |
| air 01 : le jardin est plus sec, 4 à 12 % de plantes en moins à deux ans [graines 42, 7, 2026, une partie chacune] | dans l'epic, EX-33 et EX-35 : `sprint_releve_vivaces` 02 et 04 ; à la recette, UC-3 |
| air 02 : une argile pleine ne compte plus en excès d'eau, la consigne de la relève est périmée | dans l'epic, EX-33 : `sprint_releve_vivaces` 04 |
| air 01 et 03 : le banc `deux_terres` tient sa nourriture chaque semaine, dans le haut seulement ; une longue pluie lave plus l'azote | dans l'epic, EX-18 : `sprint_nourriture_racines` 01 et 04 |
| verdict : EX-10 sans marge en graine 42 | dans l'epic, EX-10 : `sprint_nourriture_racines` 04 |
| air 02 : le chiffre « deux à trois fois moins d'air tous les dix degrés » n'a pas de source lue | `DETTE.md`, D201 (a) (existait) |
| air 04 : cartes F6 dans un seul sens, info-bulle technique sans fond ; mots sans accent | `DETTE.md`, D45 et D191 (existaient) |
| air 01 à 03 : `bancs.test_nucleation` passe, huit suites rouges au lieu de neuf | `DETTE.md`, D199 (existait) |
| D204 : vent, chaleur et ciel sèchent de nouveau terre et plantes, relu au code | close côté code ; restes en D107, D94, D201 (d) et D202 |
| Test rouge de `deux_terres`, banc `gestes_lisibles`, textes de `drainer`, `deriver` et `asphyxie`, vérification du vent | réglés au 01, au 03 et au 04 |
| Audit, jaunes : la soif commence au quart de la réserve, la conception accordée disait la moitié | phrase corrigée au 01 ; à la recette, UC-3 : Nico ne le savait pas |
| Audit, jaunes : allée pauvre et forêt riche qui ne se sentent pas ; acidité du banc | dans l'epic, EX-5 et EX-18 : `sprint_nourriture_racines` 01 et 04 |
| Audit, jaunes : relire les tests réécrits, recette trop longue ; verdict : exigences jugées sur un temps imposé, ou sur 3 plantes | `DETTE.md`, D203 (k) (existait) |
| Audit, les autres jaunes (drainer, dériver, plantes économes, commentaires faux, craquelé, bambou) | réglés au 01, au 03 et au 04, ou déjà à la recette |
| **nourriture 05 : ce que le joueur voit moins.** Au printemps, le pourpre cache le voile cireux de l'endurcissement, signe voulu par le sprint plasticité (D43, close), sur 33 à 54 % des plantes l'an 2, 82 à 85 % l'an 3 [graines 42, 7, 2026, une partie chacune] | à la recette, UC-6 (existait, complétée) ; dans l'epic, EX-20 : `sprint_reseaux_fongiques` (existait), puis `sprint_releve_vivaces` 04 |
| nourriture 02 et 05 : l'été, la moitié des plantes sont pourpres et l'écran ne le montre presque jamais | DEC-45, à confirmer ; à la recette, UC-6 (existait) ; dans l'epic, EX-20 : mêmes sprints |
| nourriture 05 : la première année, le pont porte un pourpre que l'écran ne montre presque pas ; le carnet noterait une couleur invisible | dans l'epic, EX-41 : `sprint_lire_sous_terre` 01 |
| nourriture 04 : en terre pauvre, le plantain reste pourpre quoi qu'il arrive ; le banc de la moutarde n'y verrait aucun écart | dans l'epic, EX-29 : `sprint_reseaux_fongiques` 04 |
| nourriture 04 : un creux se fait laver davantage, une seule plantation peut tromper, `serialize.py` à 385 lignes de code | dans l'epic, EX-28 à EX-30 : `sprint_reseaux_fongiques` 04 |
| nourriture 01 et 03 : le pommier du bord passe sous 0,6 de nourriture, sur les trois graines à la fin du sprint | DEC-44, à confirmer ; à la recette, UC-1 (existait) ; dans l'epic, EX-5 : `sprint_reseaux_fongiques` (existait, chiffres mis à jour) |
| nourriture 04 : sur un fond d'argile, un gros arrosage rare fait remonter les racines | DEC-47, à confirmer ; à la recette, UC-3 (existait) ; dans l'epic, EX-42 : `sprint_lire_sous_terre` 02 (existait) |
| nourriture 03 et 04 : la lignée courte gagne presque partout par temps ordinaire, et le sable ne fait pas descendre ses plantes en cinq ans | DEC-46, à confirmer ; à la recette, UC-9 (existait) ; dans l'epic, EX-19 : `sprint_releve_vivaces` 04 ; étés secs : `DETTE.md`, D107 (existait) |
| nourriture 03 : les racines d'une plante bougent, celles de son espèce non | dans l'epic, EX-42 : `sprint_lire_sous_terre` 02 |
| nourriture 04 : au jardin, vivre au pied du pommier ne coûte rien en graine 2026, 95 % de survie contre 94 % au large [une partie] | rien à régler, EX-8 passe au banc ; rejouée au `sprint_reseaux_fongiques` 04 (existait) ; à dire à Nico |
| nourriture 04 : avec la nourriture du jardin, le sable rattrape l'argile au printemps | DEC-40, à confirmer ; à la recette, UC-9 (existait, chiffres mis à jour) |
| nourriture 02 et 03 : plus de plantes, 630, 481 et 528 à cinq ans [graines 42, 7, 2026, une partie chacune], surtout du trèfle ; temps mesuré sur 36 semaines seulement | dans l'epic, EX-35 et EX-2 : `sprint_releve_vivaces` 02 et 04 |
| nourriture 01 : 30, 27 et 29 vivaces sur 36 à cinq ans [graines 42, 7, 2026, une partie chacune] ; l'azote s'amasse dessous, le phosphore du milieu baisse | dans l'epic, EX-33 : `sprint_releve_vivaces` 04 |
| nourriture 01 : une feuille ou un fruit mangé rend moins | à la recette (existait) ; aucune exigence : `sprint_releve_vivaces` la remesure (existait) |
| nourriture 02 : la terre froide ne ralentit presque pas la pousse | à la recette, UC-6 (existait) ; doc à compléter : `DETTE.md`, D201 (a) |
| nourriture 01 : corriger l'acidité aide moins un arbre, comme voulu | DEC-43, à confirmer ; à la recette (existait) ; `DETTE.md`, D102 (existait, peut se remesurer) |
| nourriture 01 et 03 : `bancs/test_edaphique` verdit, `bancs/test_nucleation` rougit ; capture sans F2 ; un test au fond d'un creux | `DETTE.md`, D199 (existait) |
| nourriture 02 : une plante en pot ne rougit jamais ; valeurs sans source | `DETTE.md`, D201 (d) et (a) (existaient) |
| nourriture 05 : carte F6 du phosphore du milieu presque unie ; violet du froid qui sort gris-vert | `DETTE.md`, D45 et D118 (existaient) |
| Verdict : le testeur a vu des sorties d'autres tâches ; un banc sans arbres trompait | `DETTE.md`, D203 (l) (existait) |
| **réseaux, correction 1 : ce que le joueur voit de plus.** Le phosphore que le réseau ne gaspille plus va au bambou et au trèfle. Au troisième été, 130, 220 et 195 bambous, 282, 232 et 108 trèfles, déjà plus que les 100 pieds d'EX-35 [sans jardiner, graines 42, 7, 2026, une partie chacune] | DEC-53, à confirmer ; à la recette, UC-7 (existait) ; dans l'epic, EX-35 : `sprint_releve_vivaces` 02, où « le frein est peut-être déjà fait » ne vaut plus |
| réseaux, correction 1 : plus de plantain au troisième été dans 2 parties sur 6, plus d'achillée dans une [une partie par graine] | dans l'epic, EX-33 : `sprint_releve_vivaces` 04 |
| réseaux 02 et correction 1 : le phosphore du haut baisse encore chaque année, moins vite ; pourpre, pommiers et temps par semaine ont changé ; rien n'est remesuré à cinq ans | dans l'epic, EX-33, EX-20 et EX-2 : `sprint_releve_vivaces` 04, chiffres mis à jour |
| réseaux 01 à 04 : sans forêt, le parasite ne s'éteint plus ; une souche n'est bien protégée que prise à fond | DEC-51, à confirmer ; dans l'epic, EX-32 : `sprint_releve_vivaces` 04, à relever sur dix ans |
| réseaux, correction 1 : la date de chaque coup de bêche est maintenant gardée par parcelle (`eco.coupes`) | dans l'epic, EX-36 : `sprint_releve_vivaces` 02 |
| verdict 2, marges minces : EX-31 pile au seuil [graine 2026], EX-49 à 15 % pour 10 [graine 42, 6 plantes sur 41] ; EX-29 | dans l'epic : `sprint_releve_vivaces` 05, à rejouer après lui ; EX-14 et EX-22, minces aussi, le sont d'office par la vérification |
| réseaux, correction 1 : le premier automne rougit deux à trois semaines plus tard | dans l'epic, EX-41 : `sprint_lire_sous_terre` 01. Rejoué au tri : l'écran montre un pourpre 6 semaines sur les 40, sur 1 à 3 plantes à la fois [graine 42, une partie]. EX-41 tient, de peu |
| réseaux 03 : `creuser` ne coupe aucun réseau | dans l'epic, EX-43 : `sprint_lire_sous_terre` 03. À garder : coupés, les fils n'auraient plus rien à montrer dans le trou |
| réseaux 03 : les cordons du parasite sont noirs, pas blancs | dans l'epic, EX-43 : `sprint_lire_sous_terre` 04 |
| réseaux 03 et correction 1 : sans forêt, aucun armillaire en deux ans [graine 42, une partie], donc jamais de fiche du parasite ; ce que le réseau donne, ce que coûte la bêche ; trois textes du jeu ne connaissent qu'un seul réseau | dans l'epic, EX-42 : `sprint_lire_sous_terre` 02 |
| réseaux 04 et correction 1 : pourquoi le plantain peine après la moutarde | DEC-50, à confirmer ; dans l'epic, EX-42 (existait) |
| **réseaux, correction 1 : ce que le joueur perd.** UC-5 dit que les champignons « reviennent peu à peu depuis le bord » : ils reviennent la troisième année, et personne n'a regardé si c'est depuis le bord. Le réseau, lui, le fait (EX-25), mais ne se lit qu'avec F6 | DEC-52, à confirmer ; à la recette, UC-5 (existait, complétée) |
| réseaux 05 : « le jardinier automatique bêche sans fils blancs » | **faux, relu au code** : il n'a pas ce geste, seulement la grelinette, qui ne coupe rien. Question retirée de la recette |
| réseaux 05 : amanites en rang, champignons cachés sous les feuilles, deux secondes de fils, jardin sans champignon à l'ouverture | à la recette, UC-5 et hors use case (existaient) |
| réseaux 02 et 03 : trois côtés, cèpes et amanites, bois mort et BRF qui n'aident plus les racines | DEC-48, DEC-49 et DEC-19 ; à la recette (existaient) |
| réseaux 02 : le pommier du bord va mieux, 0,82 à 0,87 de sa vitesse contre 0,70 à 0,72 [graines 42, 7, 2026, an 5, avant DEC-53] | DEC-44, à confirmer ; à la recette, UC-1 (existait, chiffres mis à jour) |
| réseaux, correction 1 : en graine 314, aucun champignon de l'humus de tout le deuxième automne, même sans bêcher [une partie] | `DETTE.md`, D201 (f) ; EX-23 passe sur ses trois graines |
| réseaux 02 et correction 1 : un bac dont les racines sont descendues reçoit toute l'aide du réseau, faim ou pas | `DETTE.md`, D201 (d) (existait) |
| réseaux, correction 1 : la mesure de la semaine, à sauver avec la plante | `DETTE.md`, D201 (g) ; aucune sauvegarde au code |
| réseaux 05 : deux cartes F6 pour un même réseau, trois cartes presque unies la première année | `DETTE.md`, D45 (existait) |
| réseaux : deux docs qui ne disent plus vrai ; vie du sol remesurée | `DETTE.md`, D201 (a) et (b) (existaient) |
| réseaux : sept suites rouges au lieu de huit ; faune qui dépend de l'ordre des tuiles | `DETTE.md`, D199 (existait) |
| Verdict 2 : `verdict.py --sprint` rejoue les sprints suivants ; le testeur voit les titres des commits ; des réglages tenus par chance sur trois graines | `DETTE.md`, D203 (h), (l) et (n) (existait) |
| D195 et D142 (a), relues au code : les racines passent partout la tuile, le réseau reçoit les sucres | closes côté code ; D197 (a) peut se concevoir |
| EX-23, EX-29, retour du réseau sur la tuile S, allée, jauge du parasite, test du trèfle (DEC-54) | réglés au 02, au 03, au 05 et à la correction 1 |
| **30/12, la relève s'arrête après dix ans.** Vivaces et arbres posés encore là, sur 36 : 35, 34, 35 l'an 10, puis 26, 29, 27 l'an 25 [sans automate, graines 42, 7, 2026, une partie chacune] ; même pente avec l'automate, 36 puis 27 l'an 30 [une partie]. Achillée, armoise, lavande, thym et trèfle s'éteignent dans les trois parties, dernier pied mort de vieillesse 15 fois sur 15, plus aucune naissance avant la fin | **arrêt, question à Nico.** EX-33 à EX-35 et UC-7 disent dix ans, et le relevé du 04 les tient ; mais DEC-34 dit « aucune espèce n'envahit, même quelques années », et la cause est la relève elle-même. Aucune exigence ajoutée |
| **30/12, une seule espèce prend la place après dix ans** : 100 pieds dépassés l'an 16, 22 et 14, ortie, violette ou bambou ; le tiers des plantes l'an 23, graine 42 seule [sans automate, une partie par graine] | même question : ce sont les deux seuils de DEC-34, passé la durée d'EX-35. Ne pas régler l'ortie seule |
| 30/12, les arbres ne se remplacent pas : ni frêne ni figuier ne lèvent en 162 ans, dix espèces sur treize perdues [une partie, version d'avant la relève] ; pommier et frêne perdus avant l'an 25 dans deux parties sur trois [version à jour, sans automate] | `DETTE.md`, D132 (existait, élargie à tous les arbres) ; le cahier la met dehors |
| 30/12, l'automate fait 44 % des morts, dont 38 arbres de moins d'un an [31 ans, une partie]. Relu au code : pour lui, tout ce qui n'a pas été planté est une mauvaise herbe, les enfants des vivaces posées compris | `DETTE.md`, D170 (existait, complétée). La relève ne se juge que sans automate |
| 30/12, l'azote s'amasse au fond, 222 à 372 % d'une terre du haut l'an 25 [graines 42, 7, 2026, une partie chacune], 418 % l'an 31 [une partie, automate]. Il n'en sort que si l'eau déborde du fond, et sur la plupart des tuiles elle n'en déborde presque jamais | `DETTE.md`, D201 (h). Aucune exigence ne lit l'azote du fond ; le point 2 de la conception (« du fond, ils sortent ») n'est vrai que sur les fonds mouillés |
| 30/12, vitesse du moteur : semaine médiane 1484 ms l'an 10, 1692 l'an 30 [PC, une partie], stable ensuite, 1637 puis 1612 ms des ans 102 à 161 [PC, une partie, ancienne version] | dans l'epic, EX-2 : `sprint_releve_vivaces` 07, complété ; le seuil reste celui de la dixième année |
| 30/12, l'écran : pages de dessin remplies de 2 à 10 % au zoom ×1, à-coups de 0,2 à 1,3 s au changement de zoom, 19 images par seconde au zoom ×1 [PC, trois parties] | `DETTE.md`, D205 (neuve) ; `sprint_releve_vivaces` 06 prévenu |
| 30/12, la mémoire du moteur monte de 5,5 à 7 Mo par an, sans fin [PC, trois parties] ; pic faux sous Linux ; `user://parties` jamais vidé | `DETTE.md`, D206 (neuve) |
| **30/12, violet du phosphore (Nico)** : il l'attend au bout des tiges, il voit toute la plante violette. Mesuré : l'an 10, 37 à 57 % des plantes en feuilles ont l'hiver le signe au-dessus de 90 % [graines 42, 7, 2026, une partie chacune], donc presque toutes leurs feuilles rougissent | DEC-45, à confirmer ; à la recette, UC-6 (ligne neuve, deux dessins au choix). EX-20 lit le signe, pas le dessin |
| **30/12, outils de départ (Nico) : rangés dans l'abri**, tranché | hors exigences : `DETTE.md`, D149, avec la marche à suivre. À faire entre `sprint_releve_vivaces` conforme et `sprint_lire_sous_terre`, commit à part, avant la recette |
| 30/12, le parasite prend 9 à 45 % des parcelles l'an 25 [graines 42, 7, 2026, une partie chacune] | rien à régler : déjà 325 parcelles sur 1188 à dix ans, graine 7, relevé au 04 ; à la recette, UC-6 (existait) |
| 30/12, la bêche (UC-5) ne se mesure dans aucune partie, l'automate ne bêche pas | rien à faire : elle se juge aux bancs, EX-23 à EX-27, et EX-36 au `sprint_releve_vivaces` 05 (existait) |
| 30/12, avec l'automate le jardin a moins soif ; le rapport C ne disait pas quelle version tourne | rien à faire ; réglé par `sprint_rapports_courts` |
| **relève, tri du 31/12 : le premier pourpre ne tient plus qu'à un fil.** Compte refait : en 40 semaines, l'écran ne montre un pourpre qu'une fois, une phacélie, semaine 33, contre 13 plantes-semaines le 25/12 [graine 42, une partie, règle de la vue rejouée en Python] | dans l'epic, EX-41 : `sprint_lire_sous_terre` 01, consigne mise à jour. S'il tombe à zéro, arrêt : le dire à `/epic` |
| relève, DEC-58 : thym, menthe et violette ont souvent soif après les arbres, ou jamais ; des vivaces courent sans être « clonales » | dans l'epic, EX-42 : `sprint_lire_sous_terre` 02 |
| relève, correction 1 : sans chenille, l'écart après la moutarde ne bouge plus ; le retard du plantain commence en semaine 10, pas au départ | dans l'epic, EX-42 : `sprint_lire_sous_terre` 02 ; le titre d'EX-29 (« démarre moins bien ») est à dire à Nico, le seuil ne change pas |
| relève 06 : l'ombre du moteur est celle d'une adulte pour une jeune vivace ; relève 01 : un fruitier ne donne plus la preuve « reproduction » de sa maîtrise (d'avant ce sprint) ; correction 1 : blé et seigle absents du menu de la limace | `DETTE.md`, D209 (neuve) |
| relève 01 : bambou et lierre ne naissent plus d'une graine avant 40 et 10 ans, leur maîtrise attend d'autant | `DETTE.md`, D209 (neuve) ; à dire à Nico |
| relève 06 : tuile sud presque toute pourpre à dix ans [graine 42, une capture]. Cause cherchée au tri : la terre pauvre, pas le froid ; 61 plantes sur 79 y portent le signe l'été de l'an 11, contre 0 à 20 sur les autres tuiles [graine 42, semaine 530, une partie] | à la recette, UC-6 (existait). EX-20 passe au banc |
| Verdicts, marges minces : EX-2 (1,21 puis 1,14 la dixième année, pour 1,20), EX-14, EX-23, EX-31, EX-49, EX-50 | EX-2 : DEC-59, à confirmer, à la recette (existait) ; les autres passent, rejouées d'office à la vérification de `sprint_lire_sous_terre` |
| Verdict : EX-48 juge la tuile NO sur 6 à 14 plantes, contre 119 à 171 le 25/12 [graines 42, 7, 2026, ans 2 et 3] ; EX-32 suppose le parasite compté sous « maladie » ; le testeur sème dix-huit plantains, le banc neuf | `DETTE.md`, D203 (k) et (n) (existait, complétée) |
| relève 03 et 08 : `tests.diag_morts_field` ne démarre pas ; six suites rouges, toutes connues | `DETTE.md`, D199 (existait, complétée) |
| relève 04, 05, 07 et 08 : vieux jardin qui devient un bois, forêt au sud, parasite, pommiers, feuille cueillie, EX-10, dixième année | déjà placés : D207, DEC-57 à DEC-59, et la recette (UC-3, UC-6, UC-7) |
| relève 02, 03, 01 et 06 : trèfle éteint par l'âge ou le gel, places à l'ombre, vieux jardin qui ne s'ouvrait pas, tomate rasée | réglés dans le sprint |
| **lire, tri du 31/12 : la fiche (niveau 2) et le carnet du cèpe disent que son réseau porte de l'eau à l'arbre** (`sim/champignon_encyclo.py`, lignes 220 et 227). Relu au code : à un arbre aux racines saines il ne donne que du phosphore ; l'eau n'est aidée que si un campagnol a rongé les racines (`_racines_restantes`, `sim/engine/boire.py`). La fiche neuve « réseau des racines » ne parle que de phosphore | dans l'epic, EX-42 : **à réparer avant la recette**, deux phrases où retirer l'eau ; aucun kickoff ne reste pour la porter |
| lire 01 : après `debug reset`, le pourpre ne se regagne que par `palier3` | `DETTE.md`, D201 (i) (existait, complétée) ; outil de debug seulement |
| lire 02 : la sphaigne n'a pas de racines dans sa fiche, mais le moteur l'associe au réseau | `DETTE.md`, D201 (j) (existait, complétée) |
| lire 04 : là où la terre est haute, le clic tombe sur la parcelle de derrière ; seul le survol du trou est corrigé | `DETTE.md`, D201 (k) (existait, complétée) |
| lire 01 et 02 : phosphore, réseaux et profondeurs se comprennent maintenant en jouant | `DETTE.md`, D95 (existait, complétée) : une voie à reprendre pour les autres sujets |
| lire : `test_infobulle_vivant`, `test_peripherie`, `bancs/test_verger_mur` rouges, connues. Relancées au tri [1 fois] : la légende de la première a une clé de plus, `voix_pourpre`, venue de l'epic (nourriture 04) | `DETTE.md`, D199 (existait, complétée) |
| lire 04 : trou caché par un tronc, racines illisibles à ×1 et ×2, à-coup possible à ×16 (29 à 102 ms par dessin [VM, rendu logiciel, deux captures en parallèle pour le haut]) | à la recette, deux lignes « lire 04 » (existaient) |
| lire : DEC-61 et DEC-62, prises sans Nico | à la recette, UC-6 (existaient), à confirmer |
| Verdict : EX-2 échoue, 1,24 la dixième année pour 1,20 [n=3 graines ; 1,14 à 1,24 selon la passe] | DEC-59, à confirmer, à la recette (existait) ; remesurer après D207 |
| Verdict, marges minces : EX-14, EX-23, EX-29, EX-31, EX-49, EX-50 | elles passent ; D203 (n) (existait) dit déjà le risque des réglages tenus de peu |

## Rapports C, Maj+C et Z de Nico, lus le 2026-12-30 : TRIÉ le 2026-12-30
Texte entier : `mesures/resultats/rapport_nico_162ans.txt`. Monde `full`, graine 42, automate BRANCHÉ, turbo, PC de Nico, 161 bilans [une partie]. Pont 0.6.56, version d'AVANT DEC-53 et d'avant toute la relève : partie lancée vers 13:40 le 25/12 [déduit des heures du rapport, le commit n'y figure pas].
| Constat | Proposition de tri |
|---|---|
| **L'ancien jardin se vide pour de bon** : 39 espèces l'an 1, 27 l'an 10, 20 l'an 50, 14 l'an 100, 11 l'an 161. Bambou : 54 % des pieds en moyenne depuis l'an 54, 70 % de toutes les levées. Trèfle éteint l'an 74 | c'est ce que la relève corrige, mais elle n'est mesurée que sur DIX ans : rejouer le jeu d'aujourd'hui sur 100 ans ou plus avant la recette, UC-7 |
| **Les arbres ne se remplacent pas** : sur 13 espèces, il reste noyer 11, saule 5, hêtre 4. Dix sont mortes, la plupart de vieillesse. Levées : frêne 0, figuier 0, chêne 1, pommier 2, sapin 2, bouleau 3 ; noyer 433 [148 bilans imprimés sur 161] | hors des exigences de l'epic : D132 (existe), à élargir à tous les arbres |
| **L'automate arrache sans doute les jeunes arbres** : morts entre deux semaines, donc par un geste, 72 pour 117 levées hors noyer, dont bouleau 3 sur 3, sapin 2 sur 2, aulne 4 sur 5, saule 46 sur 58 [148 bilans ; âge des morts non vérifié]. Règle `concurrence_ferale` → `deraciner`, `tools/jardinier_auto/regles.py:47`. Il éteint aussi la fétuque 26 fois sur 50 | D170 (automate) ; à vérifier au code, puis épargner les ligneux. Sans cela, une partie longue avec automate ne dit rien de la relève des arbres |
| **La mémoire du moteur monte sans fin** : +5,5 Mo par an, 969 → 1299 Mo de l'an 102 à l'an 161, à nombre de plantes égal [pic de mémoire, une partie]. Une part vient du journal de l'automate, jamais vidé (`trace.consigner`), environ 4650 entrées par an : 82 → 93 Mo avec automate, 79 → 85 sans, de l'an 1 à l'an 3 [VM, une partie chacune, `mesures/memoire_automate.py`]. `player_seed_bank` grossit aussi, 0,06 → 0,34 Mo, avec ou sans | dette neuve, ou `07_vitesse` 01 s'il touche au journal ; le reste de la hausse n'est pas expliqué |
| **Le moteur ne ralentit pas** : médiane 1637 ms ans 102-111, 1612 ms ans 152-161 [PC, turbo] | rien à faire ; référence PC pour EX-2 |
| **L'écran coûte autant que le moteur** : vue 1186 ms sur 2621 ms par semaine [une semaine, à une près]. Au zoom ×1, 19 images par seconde, p95 219 ms ; pire seconde : dessin des plantes 166 ms et ramasse-miettes 60 ms par image | `07_vitesse` ne regarde que le moteur et le pont : à signaler ; dette de vitesse de la vue |
| **Pages de dessin presque vides** : 34 pages, 544 Mo pour 13 Mo utiles (2 %), zoom ×1. Cause probable, lue au code, non mesurée : une page creuse attend que ses plantes soient recuites (`AtlasPages.Liberer`), or `BakeQueue` ne recuit pas une plante hors écran ; une seule retient 16 Mo | dette neuve, vue C# ; petit correctif probable |
| **À-coups de zoom** : ×4→×8 485 ms, ×1→×2 217, ×0,5→×1 211, ×8→×4 197 [un changement chacun, hors les 5 faits fenêtre inactive]. La pire image crée une page neuve dans quatre cas sur huit | même dette que les pages |
| Le rapport C ne dit pas quel commit tourne : le pont est resté à 0.6.56 pendant toute la relève | outillage : l'écrire dans l'en-tête du rapport |

### Deuxième partie, version À JOUR, reçue le 30/12 à 10:42 : TRIÉ le 2026-12-30
Texte entier : `mesures/resultats/rapport_nico_22ans_1bdc3c23.txt`. Commit `1bdc3c23` (donné par Nico), donc relève 01 à 04 comprise. Monde `full`, graine 42, automate allumé (« c'est lui qui joue »), turbo, 22 bilans [une partie]. Comparée à la partie de 162 ans sur ses 22 premières années [une partie, 20 bilans imprimés sur 22].
| Constat | Proposition de tri |
|---|---|
| **La relève tient dix ans, puis les vivaces s'en vont.** 39 espèces l'an 1, 36 l'an 10, 33 l'an 15, 29 l'an 22 [une partie] ; avant la relève, 27 l'an 10 et 23 l'an 22 [une partie]. Dernier pied perdu : thym an 12, lavande an 14, jasmin an 15, armoise et achillée an 18, trèfle an 20, consoude an 21 ; cinq de vieillesse, le thym de froid, la lavande par un geste | c'est mieux qu'avant, mais la mesure du tronçon 04 s'arrêtait à dix ans, juste avant la chute. UC-7 : juger sur 25 ans au moins, avant le tronçon 05 ou dedans |
| **L'ortie prend la place du trèfle** : 2 pieds l'an 1, 46 l'an 10, 87 l'an 15, 187 l'an 22, soit 47 % des pieds [une partie]. Le bambou, lui, est tenu : 30 pieds contre 96 avant [même année, une partie chacune] | à rapprocher du premier constat : la place prise par une seule espèce, quelle qu'elle soit |
| **Les gestes tuent presque une plante sur deux** : 1647 morts `hors_tick` sur 3645, 45 % [une partie, automate et joueur mêlés], contre 18 % avant la relève [une partie, 20 bilans]. Ortie 357 | D170 ; le sprint rapports courts séparera l'automate du joueur et donnera l'âge |
| **Les arbres** : 15 pieds l'an 1, 32 l'an 22, les 13 espèces encore là [une partie]. 64 levées, 19 morts `hors_tick`, dont saule 7 sur 9, bouleau 1 sur 1, sapin 1 sur 1, aulne 1 sur 1. Aucune levée de charme, figuier, frêne | même tri que la première partie (D132, D170) |
| **Mémoire** : 127 → 221 Mo de l'an 6 à l'an 19 à nombre de plantes égal, +7,2 Mo par an [pic de mémoire, une partie] | confirme la première partie |
| **Vitesse** : tick médian 954 ms l'an 1, 1624 l'an 10, 1996 l'an 22 [PC, une partie] ; les trois pires ticks (9,2 s, 5,4 s, 4,4 s) viennent d'autres programmes du PC | tronçon 07 : regarder aussi l'an 22, pas seulement l'an 10 |
| **À-coups de zoom** : ×8→×16, pire image 1284 ms de médiane [n=4] ; ×4→×8 471 ms [n=5]. Pages de dessin remplies à 10 % au zoom ×1 [un relevé] | même dette que les pages |
| **Violet du phosphore** (Nico) : bien visible au froid, mais sur toute la plante, il l'attend « au bout des tiges ». Lu au code : `PlantRenderer.Pourpre.cs` teint les vieilles feuilles d'abord, du bas vers le haut, et le signe règle le NOMBRE de feuilles ; toute la plante violette = signe proche du maximum [non mesuré]. En vrai, le manque de phosphore part des vieilles feuilles du bas, pas des pousses | mesurer d'abord l'intensité du signe au froid (sature-t-il ?) ; puis choisir avec Nico : moins de feuilles, ou bout et bord de chaque feuille |
| **Outils qui traînent au départ** (Nico) : gênants pour tester, il veut un départ rangé. Lu au code : arrosoir, sécateur et bêche posés dehors par `init_outils_depart` (`sim/outils_objets.py:61`), décision D5 | **TRANCHÉ par Nico le 30/12 (« dans l'abri ») : rangés dans l'abri de jardin au départ, dans tous les mondes** [lecture de sa réponse, redite à Nico]. Remplace D5 : le joueur ne les trouve plus dehors. À coder, rien n'est fait ; `sim.outils_usure.lieu_abri` donne déjà le lieu (l'appentis s'il n'y a pas d'abri). Golden et tests des outils à vérifier |

### Première mesure de la page « sous-sol », 25 ans SANS automate, 30/12 : TRIÉ le 2026-12-30
Graines 42, 7 et 2026, `full`, une partie chacune : `mesures/resultats/partie_25ans_<graine>.json` et `sous_sol_25ans_<graine>.txt`. Les fourchettes vont de la plus petite à la plus grande des trois [n=3]. Comparer après une retouche : `python3 -m tools.comparer_parties --avant A.json B.json --apres C.json`, depuis `data/code/`.
| Constat | Proposition de tri |
|---|---|
| **La relève faiblit après dix ans, même sans automate** : 34 à 35 espèces durables sur 36 à dix ans, 26 à 29 à vingt-cinq [n=3]. Achillée, armoise, lavande, thym et trèfle éteints dans les trois parties | confirme la partie de 22 ans de Nico : l'automate n'en est pas la seule cause. UC-7, à trancher avant ou dans le tronçon 05 |
| **Une espèce prend la place** : la plus nombreuse fait 17 à 18 % des plantes l'an 10, 31 à 49 % l'an 25 [n=3] ; ortie, violette ou bambou selon la graine | même sujet : ne pas régler l'ortie seule |
| **Le pourpre est presque au maximum l'hiver** : l'an 10, 69 à 81 % des plantes en feuilles sont pourpres, 37 à 57 % ont le signe au-dessus de 90 % ; l'été, encore 31 à 44 % de pourpres [n=3] | répond au « mesurer d'abord » du violet : oui, le signe sature souvent. Reste à choisir le dessin avec Nico |
| **L'azote s'amasse au fond** : 25 à 26 % d'une terre du haut au repos l'an 1, 145 à 174 % l'an 10, 222 à 372 % l'an 25 [n=3] | défaut probable, cause non cherchée : à regarder au code |
| **Le parasite s'étend** : 3 à 5 % des parcelles l'an 1, 9 à 45 % l'an 25 [n=3] | à surveiller, EX-32 et EX-45 |
| **La bêche (UC-5) n'est pas mesurée** : aucune parcelle bêchée sans joueur ni automate | faire une partie avec automate ou un banc |
| **Pic de mémoire faux sous Linux** : `smoke`, 402 Mo de pic pour 34 du moment [n=1]. Hypothèse non vérifiée : le moteur hérite du pic de Godot | dette d'outillage ; lire la mémoire du moment en attendant |
| **`user://parties` n'est jamais vidé** : ~3 Mo pour 160 ans, par appui sur Maj+C [extrapolé de 25 ans] | à dire à Nico (fait) ; dette seulement si cela gêne |

### Troisième partie de Nico, 31 ans AVEC automate, reçue le 30/12 à 14:45 : TRIÉ le 2026-12-30
Texte : `mesures/resultats/rapport_nico_31ans_6e7ef052.txt` (C et Z abrégés). Commit `6e7ef052`, `full`, graine 42, 1547 semaines sur 1574 avec automate [une partie]. En face, la partie SANS automate de même graine, 25 ans, sur la VM [une partie].
| Constat | Proposition de tri |
|---|---|
| **Même chute après dix ans** : espèces durables 36, 28, 27 sur 36 aux ans 10, 20, 30 ; sans automate 35, 27, 26 aux ans 10, 20, 25 [une partie chacune]. Éteintes de l'an 14 à l'an 27 : thym, jasmin, myrtille, lavande, armoise, rossolis, trèfle, achillée, violette ; l'automate n'a tué le dernier pied que de l'armoise et du rossolis | l'automate n'est pas la cause principale : c'est la relève elle-même. UC-7, à trancher avant le tronçon 05 |
| **La place prise par une seule espèce monte moins** : 25 à 26 % des plantes aux ans 30 et 31 (ortie, puis bambou), contre 49 % l'an 25 sans automate [une partie chacune] | même sujet ; ne pas régler sur la partie avec automate |
| **L'automate fait 44 % des morts**, 2197 sur 5045, dont 1976 plantes de moins d'un an [une partie] | D170 |
| **Il arrache bien les jeunes arbres** : 43 des 83 arbres morts, dont 38 de moins d'un an ; saule 15 sur 17 levées, noisetier 12 sur 22, hêtre 5 sur 9 [une partie]. Confirme le soupçon | D170 : épargner les ligneux ; D132 pour la relève des arbres |
| **Avec lui, le jardin a moins soif** : 14 % des plantes l'an 20, contre 41 % sans [une partie chacune] | rien à faire, noté pour lire les parties avec automate |
| **L'azote du fond s'amasse aussi** : 418 % d'une terre du haut au repos l'an 31 ; phosphore du haut 256 % [une partie] | même défaut probable, à chercher au code |
| **La bêche n'est toujours pas mesurée** : l'automate ne bêche jamais, 1188 parcelles « jamais bêchées » en 31 ans [une partie] | un banc, pas une partie : l'orchestrateur s'était trompé en l'attendant de l'automate |
| **Mémoire** : 91 → 269 Mo de l'an 1 à l'an 30, environ 6 Mo par an ; journal de l'automate 138217 entrées, banque de graines 14337 [une partie] | confirme les deux premières parties |
| **Vitesse** : semaine médiane 1484 ms l'an 10, 1692 l'an 30 [PC, une partie] ; `vie_macro` et `prelevement` en tête des pires semaines | tronçon 07 |
| **Zoom** : ×8→×16 1277 ms, ×4→×8 502 ms [un changement chacun] ; pages de dessin remplies à 4 % au zoom ×1 [un relevé] | même dette que les pages |

## À regarder à la recette
| Use case | À regarder | Vient de |
|---|---|---|
| hors use case | Une pomme cueillie sur un pommier de bord de tuile rend plus de Vigueur qu'avant : est-ce trop ? (Qi du pommier environ ×3 [semaine 52, 4 graines, 1 pied]) | commun 03 |
| hors use case | Une terre nue verdit plus lentement : 12 herbes sauvages contre 30 au bout d'un an, 42 contre 54 au bout de trois, sur 36 m² [n=3 graines]. Est-ce trop vide au début ? | commun 04 |
| UC-1 | Banc `[sous_sol] allee`, F6 puis trois fois Maj+F6, souris au pied du pommier du bord : ses parcelles passent sous l'allée et reprennent en face, rien sous la maison. | commun 06 |
| UC-1 | `épandre` vide tout le bac sur UNE parcelle : l'arbre n'y gagne que +4,3 à +4,5 % d'azote [graines 42, 7, 2026, moyenne de 30 semaines], et ce gain ne se lit pas à l'écran. Étaler le geste est en dette (D198) ; faut-il aussi montrer la nourriture au dossier F2 ? | commun 05, 06 |
| UC-2 | Banc `[sous_sol] pied_arbre`, laisser passer le printemps : ça lève autour du pommier presque comme en terre libre. | commun 05, 06 |
| UC-9 | Ouvrir deux jardins avec deux graines de monde : le relief et les flaques ne sont plus aux mêmes endroits. | profondeurs 01 |
| UC-4 | L'argile se gorge l'hiver et des flaques y apparaissent, même loin de la mare : est-ce lisible, est-ce trop ? | profondeurs 02 |
| UC-3 | L'été, l'herbe se fane avant les arbres et se redresse après la pluie. Trop de plantes fanées ? 1 à 29 % à la mi-juillet selon l'année [cinq ans, n=3 graines], surtout bambou et trèfle, que `sprint_releve_vivaces` doit freiner. Depuis que l'air sèche selon le temps, 3 points de soif de plus le deuxième été, et 4 à 12 % de plantes en moins à deux ans [graines 42, 7, 2026, une partie chacune]. À savoir aussi : une plante a soif quand il reste le quart de l'eau que la terre peut garder, pas la moitié comme l'écrivait la conception accordée. Est-ce trop tard ? | profondeurs 03, air 01, audit |
| hors use case | La mare baisse l'été et se remplit l'hiver, sans jamais sécher [cinq ans, graines 42, 7, 2026]. Les aulnes sont passés au nord de la mare, la sphaigne et le rossolis au sud, au soleil (DEC-11). La mare garde-t-elle bien l'air vrai l'été ? | profondeurs 04 |
| hors use case | L'arrosoir verse ses 10 litres : le haut se remplit d'un coup, le reste descend. L'automate arrose-t-il assez (seuil 0,4 de la réserve, 0,5 essayé) ? | profondeurs 04 |
| UC-9 | Banc `deux_terres`, ou un jardin avec sable et argile : sous une longue pluie, le sable garde de l'air mais perd son azote. À nourriture égale il gagne, 1,5 à 1,8 fois l'argile [banc, graines 42, 7, 2026] ; avec la nourriture du jardin il perdait, la moitié de l'argile ; depuis le sprint de la nourriture il la rattrape, 1,03, 1,11 et 0,97 fois au printemps, 1,15, 1,24 et 1,08 avec aussi l'acidité et la vie du sol ; l'été, l'argile gagne nettement, 2,6 à 5,4 fois [banc, graines 42, 7, 2026, une partie chacune]. Est-ce l'histoire que tu veux voir ? (DEC-40, à confirmer) | profondeurs 05, audit |
| UC-7 | Le bambou prend toute la tuile NO : 84 à 146 pieds à six ans, 1 ou 2 autres plantes [graines 42, 7, 2026]. Le freiner est l'affaire de `sprint_releve_vivaces` : à regarder après lui. | audit |
| UC-3 | La terre craquelle l'été sur 46 à 82 % des parcelles la première année, 60 à 91 % la deuxième, alors que 2 à 22 % des plantes seulement manquent d'eau [graines 42, 7, 2026] : elles boivent dessous. Le signe crie-t-il trop ? | audit |
| UC-3 | La terre dit quand arroser : sombre quand elle est mouillée, claire quand elle sèche, craquelée quand elle a perdu plus de la moitié de son eau. Le premier été, 48 à 81 % des parcelles craquellent [graines 42, 7, 2026] : est-ce trop ? | profondeurs 06 |
| UC-4 | Le jardin est sombre tout l'hiver, 97 à 99 % des parcelles mouillées [deux ans, graines 42, 7, 2026] : trop triste ? La terre sombre se lit-elle encore sous la pluie ? | profondeurs 06 |
| UC-3 | Moins de plantes fanées qu'avant la correction : la moitié de celles qu'on voyait fanées buvaient à leur faim [deux ans, graines 42, 7, 2026]. Une plante qui a perdu plus de quatre vaisseaux sur dix reste fanée après la pluie. La soif se voit-elle encore assez ? | profondeurs, correction 1 |
| UC-3 | Survoler une plante qui a soif, une fois ce signe appris : l'info-bulle dit si la terre est sèche jusqu'au fond (vu sur le basilic de la tuile O, semaine 21 [graine 42]). | profondeurs 06 |
| hors use case | Le trèfle recule, 193 → 117 pieds en l'an 5 [n=6 graines, 1 partie chacune] : en reste-t-il assez à l'œil ? | commun 04 |
| UC-3 | **Une semaine de canicule.** Monde complet, graine 2, sans jardiner, tuile sud, devant la porte de la maison. Été de l'an 1 : la terre est sombre à la semaine 10, claire et plus craquelée à la semaine 11. Mais un simple beau temps aurait fait presque pareil : 45 % de la tuile craquelle au lieu de 51 % [graine 2, une partie]. La canicule doit-elle frapper plus fort ? | air 04 |
| UC-3 | **Un coin abrité.** Monde complet, graine 42, sans jardiner, tuile sud, automne de l'an 1, semaine 13. F6 montre le vent ; quatre fois Maj+F6 montre l'eau du haut. Devant la maison : pas de vent, terre bleue, mouillée. Vers les deux bords : du vent, terre brune, sèche. L'été, on ne voit pas de différence : la terre nue est déjà sèche partout. Est-ce assez ? | air 04 |
| UC-1 | **Le pommier du bord, tuile sud.** Il a un quart de ses racines sous l'allée, qui est pauvre : il manque un peu de phosphore et pousse moins vite, aux trois quarts de sa vitesse au lieu des neuf dixièmes [graines 42, 7, 2026, cinquième année, avant le sprint des champignons] ; avec eux il remonte à 0,82, 0,84 et 0,87 de sa vitesse [mêmes graines, avant DEC-53]. Est-ce qu'il a l'air affamé ? (DEC-44, à confirmer) | nourriture 01 |
| UC-3 | **Arroser peu souvent mais beaucoup.** Les racines descendent, sauf sur un fond d'argile, la moitié des tuiles, où elles remontent un peu faute d'air [graines 42, 7, 2026]. Est-ce une surprise agréable ou un piège ? (DEC-47, à confirmer) | nourriture 04 |
| UC-9 | **Lignées à racines courtes ou profondes.** Par temps ordinaire, la courte pousse mieux presque partout ; la profonde gagne sur le sable au pied des arbres, et partout sur le sable un été sans pluie [`full` et banc, graines 42, 7, 2026]. À voir : banc `lignees_racines`, F2 sur une plante de chaque lignée, ligne « racines ». Est-ce assez pour donner envie de garder ses graines ? (DEC-46, à confirmer) | nourriture 03 |
| UC-6 | **Les feuilles pourpres.** Au printemps froid, elles rougissent puis reverdissent. Au deuxième été, la moitié des plantes restent pourpres, surtout le trèfle, qui a vidé la terre de son phosphore [graines 42, 7, 2026, avant les champignons et la relève]. À l'écran : début de printemps très rouge, un tiers à la moitié des plantes la deuxième année, plus de 80 % la troisième ; l'été, on voit la morsure et la soif à la place du pourpre [mêmes graines]. Ce que tu perds : au printemps, le voile cireux des plantes endurcies par le froid, presque toujours caché dessous. À voir : banc `phosphore`, semaines 2, 3 et 20, puis le jardin, semaine 5 de l'an 2. Trop de rouge au printemps ? Le pourpre d'été doit-il se montrer ? (DEC-45, à confirmer) À savoir : la pousse de printemps devait ralentir au froid (DEC-28), elle ne ralentit qu'à peine, un semis perd moins de 1 mm sur 10 cm en onze semaines [mêmes graines]. | nourriture 02 |
| UC-5 | **Moins de trèfle et de bambou.** Depuis que les plantes échangent avec les champignons, 192, 128 et 222 pieds des deux à cinq ans contre 412, 267 et 439 ; les autres espèces gagnent un peu, 221, 205 et 159 contre 182, 188 et 139 [graines 42, 7, 2026, une partie chacune]. Le jardin te paraît-il plus varié, ou trop vide ? | réseaux 02 |
| UC-5 | **Une bêche en mars, et le réseau revient.** Bêchée en mars : 47 essais sur 48, en 12 à 36 semaines. Bêchée fin mai : 37 sur 48, jamais en 40 semaines sur la tuile S [graines 42, 7, 2026, deux moitiés par tuile]. | réseaux 02, 03 |
| UC-5 | **Les champignons sortent par côté du jardin.** Un côté par semaine après la pluie, 3 ou 4 tuiles au plus à la fois [deux ans, graines 42, 7, 2026]. Est-ce que ça paraît naturel, ou voit-on le tour de rôle ? (DEC-48, à confirmer) | réseaux 03 |
| UC-5 | **Dix fois plus de cèpes et d'amanites, moins d'armillaires.** 900 champignons des arbres contre 85, dont 273 amanites mortelles contre 26 ; armillaires 140 contre 262 [champignons × semaines, neuf graines ensemble, deux ans]. Trop ? (DEC-49, à confirmer) | réseaux 03 |
| UC-5 | **Un jardin tout juste ouvert n'a aucun champignon** avant sa première semaine jouée. | réseaux 03 |
| UC-6 | **Moutarde ou blé, puis plantain.** Banc `moutarde_ble` : 52 semaines, planter neuf plantains de chaque côté, puis regarder de la mi-mai à la mi-juin (semaines 59 à 64 depuis l'ouverture) : pourpres après la moutarde, verts après le blé. Plus de pourpre à partir de juillet (semaine 68 ou 69) [graines 42, 7, 2026, une partie chacune]. La terre du banc a changé depuis les captures du tronçon 05 : le rouge y est un peu plus pâle, à refaire voir. La leçon te paraît-elle claire ? (DEC-50, à confirmer) | réseaux 04 |
| UC-5 | **Une souche déjà prise par les champignons du bois** résiste au parasite, mais au jardin la protection n'est que partielle la première année (DEC-51, à confirmer). Banc `souches`, à lire avec F6. | réseaux 04 |
| UC-5 | **Les fils blancs dans la motte (EX-26).** Monde `full`, graine 42 : prendre la bêche posée au jardin, « ameublir », palier ×8, cliquer une parcelle nue, regarder deux secondes ; recliquer la même : aucun fil. En automne au pied des arbres : bien plus de fils. Deux secondes suffisent-elles ? | réseaux 05 |
| UC-5 | **De quoi vit chaque champignon.** Même jardin, touche P, palier ×4, souris sur un champignon : l'info-bulle dit ce qui nourrit son réseau. Les quatre cartes : F6 puis Maj+F6 jusqu'à `reseau_racines`. | réseaux 05 |
| UC-6 | **La moutarde pèse moins qu'annoncé sur la culture d'après** : 11, 15 et 15 % de sucres en moins à pieds espacés [graines 42, 7, 2026, une partie chacune], plus rien de sûr en semis serré. La couleur, elle, tient partout. La leçon reste-t-elle claire ? (DEC-55, à confirmer) | relève 03 |
| UC-7 | **Après un gel de printemps**, des vivaces restent nues et noires plusieurs semaines, puis repartent ; un pied paillé garde ses feuilles. Quatre fois moins de chenilles le premier automne : chacune a ses plantes, et l'ortie est rare à l'ouverture. Trop peu de papillons ? | relève 03 |
| UC-7 | **Un jardin moins envahi, mais moins rempli.** Avec le frein seul, deux à quatre fois moins de plantes à la fin de l'an 1, près de moitié moins à la fin de l'an 5 : 237, 231 et 168 contre 447, 383 et 420 [sans jardiner, graines 42, 7, 2026, une partie chacune, avant les vraies graines]. Les tapis de trèfle ont disparu. Trop vide, ou juste bien ? À regarder à la fin du sprint. | relève 02 |
| UC-7 | **Le jardin de départ a changé.** Trois pieds de thym, lavande, armoise, menthe, consoude, violette et fraisier (DEC-32), et des places au soleil : menthe et consoude au bord ouest, thym et lavande au sud, framboisier à l'ouest. T'y retrouves-tu ? | relève 01 |
| UC-7 | **Un jardin bordé d'une forêt au sud devient un jardin d'ombre** : clairsemé à cinq ans, 149 et 196 plantes [graines 3 et 123, une partie chacune], puis 418 à dix ans [graine 3], dont 101 orties et 99 bambous ; six vivaces de soleil perdues, 30 sur 36 gardées. Naturel, ou trop dur ? Sinon : y poser des plantes d'ombre au départ, ou ne jamais tirer la forêt au sud | relève 01 et 04 |
| UC-7 | **Dix ans sans jardiner** : 35, 34 et 35 vivaces sur 36 encore là, contre 21, 18 et 18 avant l'epic ; 34 à 37 espèces contre 19 à 22. Mais thym, armoise et trèfle reculent après l'an 5, quand le jardin se referme (thym 11, 6, 10 pieds → 1, 2, 3), et le bambou monte toujours, 56 à 58 pieds, 100 vers l'an 14 [prolongé à la règle, graines 42, 7, 2026]. Jardin éternel, ou bambou à freiner encore ? | relève 04 |
| hors use case | **Une feuille cueillie nourrit mieux** : 1,3 fois plus de Vigueur le premier été, 1,7 à 2,5 fois le troisième [par espèce, trois graines], parce que la terre est plus riche ; un fruit, à terre égale, 10 à 12 % de moins. Personne ne l'a demandé, rien n'a été recalé. Trop facile ? Un réglage suffit pour le premier été | relève 04 |
| UC-6 | **Le parasite des racines s'étend sans jardiner** : 325 et 132 parcelles touchées à dix ans [graines 7 et 2026, une partie chacune], sans tuer un arbre. Les champignons du bois ne protègent pas les souches tout seuls : c'est au joueur de les aider. Est-ce qu'on le comprend en jouant ? | relève 04 |
| UC-3 | **Qui a soif en premier ?** Au sec, achillée, fraisier et pissenlit flétrissent avant les arbres ; thym presque jamais, menthe et violette à l'ombre tard ou jamais. C'est ce que tu veux ? | DEC-58, à confirmer |
| UC-7 | **Le trèfle des ans 3 à 7** : plus présent qu'avant, jusqu'à 75 pieds [graine 7, an 5, une partie]. Trop, ou juste ? Et après vingt-cinq ans sans jardiner, ton jardin est un bois : les plantes de soleil s'y raréfient | relève 08, DEC-57 |
| UC-6 | **Où se met le violet ?** Tu l'attends au bout des tiges ; aujourd'hui les vieilles feuilles du bas rougissent d'abord, et l'hiver presque toutes. Au choix : (a) moins de feuilles violettes, toujours les vieilles d'abord, comme dehors ; (b) le bout et le bord de chaque feuille. Ne change que le dessin (`visuals/PlantRenderer.Pourpre.cs`) | rapport de Nico, 30/12 |
| UC-7 | **La terre fatiguée.** Aujourd'hui, thym, lavande, menthe et armoise souffrent de rester des années à la même place. Avec la relève, une plante installée depuis un an n'en souffre plus ; seules ses graines y lèvent mal. Écrit dans la conception du 23/12 (point 8), dit à Nico le 25/12 sans réponse. On garde ? (DEC-56, à confirmer) | relève 01 |
| UC-7 | **Le réseau ne donne que le phosphore qui manque (DEC-53, à confirmer).** La terre s'épuise moins et rougit moins l'été ; en échange le bambou gagne : 130, 220 et 195 pieds contre 93, 138 et 130 au troisième été [sans jardiner, graines 42, 7, 2026, une partie chacune, avant le sprint de la relève], et rien pour les autres plantes. À regarder après lui. | réseaux, correction 1 |
| UC-5 | **Une parcelle bêchée reste sans champignons près de deux ans** (90 semaines pour l'humus, 104 pour les cèpes et les amanites). Ils reviennent donc la troisième année, et pas forcément depuis le bord, alors que le cahier disait « peu à peu depuis le bord » ; ce retour-là, c'est le réseau qui le fait, visible avec F6. Trop long ? (DEC-52, à confirmer) | réseaux, correction 1 |
| hors use case | **Les amanites sortent parfois en rang**, douze en ligne au bord d'une tuile [graine 7, automne de l'an 1, semaine 9]. Joli ou trop aligné ? L'armillaire et les champignons du bois, eux, se cachent sous les feuilles mortes, comme avant. | réseaux 05 |
| hors use case | **Bois mort, BRF, compost.** Ils n'aident plus les racines à trouver leur phosphore par les champignons : le champignon du bois n'est plus celui des racines (conséquence de DEC-19). Ils nourrissent toujours la terre. Est-ce que ça te manque ? | réseaux 02 |
| hors use case | **Manger une feuille ou un fruit** rend moins de Vigueur, environ 16 % de moins le premier été [estimé, graines 42, 7, 2026] : ce que la plante vaut suit la terre que ses racines trouvent, et le dessous est plus pauvre que le dessus. Effet de bord, pas demandé. À remesurer à la fin de l'epic. | nourriture 01 |
| hors use case | **Corriger l'acidité.** Au sprint de la nourriture, chaulage et autres corrections de la terre du dessus n'aideront plus que les racines du haut ; un arbre aux racines profondes n'en profitera presque pas. D'accord ? (DEC-43, à confirmer) | audit |
| UC-4 | **Drainer une argile gorgée.** Monde complet, graine 42, hiver de l'an 1, semaine 12, bêche en main (elle attend sur la tuile ouest). Ouvrir l'eau du haut (F6, puis quatre fois Maj+F6) et drainer une parcelle de la tuile sud-est : elle passe du bleu au gris, et une phrase dit que l'air revient. Sans F6, la terre reste aussi sombre qu'avant, et la première pluie la regorge. Faut-il que le geste se voie au sol ? (Là où un peu d'eau traîne, la phrase parle d'un marais qui n'existe pas : c'est noté, D201.) | air 04 |
| UC-4 | **Dériver une rivière déjà basse.** Monde complet, graine 7, bêche en main (elle attend sur la tuile sud). Creuser une parcelle, ce qui ouvre le geste, puis dériver en cliquant la rivière au sud : un petit canal bordé de branches tressées apparaît, et une phrase dit que les premiers rangs ne sècheront pas davantage. Comprend-on que le geste n'a presque rien changé pour la terre ? (DEC-41, à confirmer) | air 04 |
| UC-4 | **Une plante qui étouffe.** Monde complet, graine 42, printemps de l'an 2, semaine 9, au bord de la mare : Maj+F3, puis survoler un rossolis. La ligne « asphyxie » porte un petit carré du même bleu que la carte de l'eau du haut. Dans une partie ordinaire, ce signe ne se montre plus qu'à la mare [trois ans, graines 42, 7, 2026] : est-ce trop rare pour apprendre que trop d'eau étouffe ? Trop arroser ne le montre guère non plus : 0 ou 1 plante d'argile après un été à un arrosoir par parcelle et par semaine [semaine 26, mêmes graines]. (DEC-42, à confirmer) | air 02, 04 |
| hors use case | **DEC-59, prise sans toi : on garde la limite de 20 % et on remesure après D207.** La dixième année coûte 24 % de plus qu'avant l'epic [moyenne de trois graines, une partie chacune]. Un vieux jardin te paraît-il lent ? | relève 07 |
| UC-6 | **DEC-60, prise sans toi : la limace ne mange presque plus le plantain.** Une ligne au menu des ravageurs, golden re-figé. À dix ans, un peu plus de plantain, et moins de trèfle dans une partie sur trois [graines 42, 7, 2026, une partie chacune]. D'accord ? | relève, correction 1 |
| UC-6 | **DEC-61, prise sans toi : EX-41 regarde 52 semaines au lieu de 40.** Le premier pourpre bien visible vient au printemps, semaine 43 [graine 42, une partie]. Le carnet peut noter un pourpre très pâle avant qu'on le remarque : gênant ? | lire, avant le 01 |
| UC-6 | **DEC-62, prise sans toi : comprendre le pourpre en le reconnaissant.** Six espèces différentes vues pourpres suffisent, et le carnet en dit alors la cause. Trop facile, trop long ? | lire 01 |
| UC-5 | **L'encyclopédie parle de la terre.** Bêcher sous une plante, puis ouvrir « le réseau des racines ». Quatre réseaux, les profondeurs de la terre, et une phrase sur les racines de chaque plante. Le pissenlit y a des racines surtout hautes : la réalité connaît aussi des pivots bien plus longs. Des textes justes, trop longs ? | lire 02 |
| UC-5 | **Le trou creusé montre la terre.** Monde complet, graine 42, bêche prise à l'abri, `creuser` (touche 0), palier ×8 puis ×16. Printemps de l'an 1, semaine 13, tuile E, ligne 4, colonne 9 : racines d'arbre. Été, semaine 10, tuile NE : sable sur roche. Il se rouvre quand la bêche le survole. Comprend-on les trois étages d'un coup ? À ×16, un à-coup à l'ouverture ? | lire 04 |
| hors use case | **Un trou derrière un tronc est caché**, et aux paliers ×1 et ×2 ses racines ne se lisent pas. Gênant ? | lire 04 |
| hors use case | **Les trois outils du départ sont dans l'abri** (ton choix du 30/12). Jardin neuf, cliquer la cabane à porte verte contre la maison, tourner la vue si elle est cachée : sécateur au crochet, bêche au râtelier, arrosoir au sol. En prendre un arme son geste. Le puits change de place dans environ 1,6 % des jardins [estimé sur 2000 graines, sans arbres ni mares], aucun sur 20 graines jouées. **Ailleurs dans cette liste, « bêche en main, elle attend sur la tuile… » : elle attend maintenant à l'abri.** | D149 |
| UC-7 | **La touffe passe l'allée.** Banc `touffes_allee`, graine 42, 156 semaines, palier ×4 : deux orties ressorties en face [une partie]. La bêche, dans la même partie, les arrête-t-elle ? | relève 06 |
| UC-7 | **Une jeune vivace est plus petite qu'une vieille** : moitié à la naissance, pleine taille à deux ans [choix]. Le jardin de départ s'ouvre donc avec des vivaces à 80 % de leur taille d'avant [âge moyen, un choix de vue]. Trop petites ? | relève 06 |
| UC-7 | **Après un gel**, la touffe est basse et noircie, puis reverdit en repoussant ; le noir ne reste plus des semaines sur les feuilles neuves, arbres compris. Un gel léger marque donc moins qu'avant. Vu en capture sur les fraisiers, monde complet, graine 42, printemps de l'an 2, semaines 1 et 9, gel imposé. | relève 06 |
| UC-6 | **À dix ans, la tuile sud est presque toute pourpre au printemps**, thyms et lavandes en grosses boules violettes [graine 42, semaine 10 de l'an 11, une capture]. Trop violet ? À voir avec « Où se met le violet ? ». | relève 06 |

## Quota mesuré
| Tronçon | 5 h avant | 5 h après | 7 j avant | 7 j après |
|---|---|---|---|---|
| commun 01 | 12 % | 16 % | 16 % | 17 % |
| commun 02 | 16 % | 27 % | 17 % | 18 % |
| commun 03, reprise après coupure | 42 % | 49 % | 20 % | 21 % |
| commun 04, coupé à 23:18 | 49 % | remise | 21 % | 22 % |
| commun 04, reprise, coupée à 00:15 (session passée en arrière-plan) | 0 % | 5 % | 22 % | 22 % |
| commun 04, seconde reprise | 5 % | 17 % | 22 % | 24 % |
| commun 05 | 17 % | 26 % | 24 % | 25 % |
| commun 06 | 27 % | 31 % | 25 % | 26 % |
| profondeurs 01 | 19 % | 23 % | 29 % | 29 % |
| profondeurs 02 | 24 % | 38 % | 30 % | 31 % |
| profondeurs 03 | 38 % | 53 % | 31 % | 33 % |
| profondeurs 04 (avec les échanges de Nico au milieu) | 53 % | 64 % | 33 % | 35 % |
| profondeurs 05 (avec les échanges de Nico au milieu) | 65 % | 80 % | 35 % | 37 % |
| profondeurs 06 | 1 % | 10 % | 37 % | 39 % |
| profondeurs, correction 1 | 16 % | 25 % | 39 % | 40 % |
| air 01 | 57 % | remise | 49 % | 50 % |
| air 02 | 2 % | 10 % | 50 % | 51 % |
| air 03, codeur figé | 10 % | 15 % | 51 % | 52 % |
| air 03, reprise | 15 % | 23 % | 52 % | 53 % |
| air 04 | 23 % | 32 % | 53 % | 54 % |
| nourriture 01 | 49 % | 59 % | 56 % | 57 % |
| nourriture 02 | 59 % | 69 % | 57 % | 59 % |
| nourriture 03 | 69 % | 82 % | 59 % | 61 % |
| nourriture 04 | remise | 12 % | 61 % | 62 % |
| nourriture 05 | 12 % | 27 % | 62 % | 64 % |
| réseaux 01 (deux codeurs) | 44 % | 60 % | 66 % | 69 % |
| réseaux 02 | 60 % | 76 % | 69 % | 71 % |
| réseaux 03 | remise | 19 % | 71 % | 73 % |
| réseaux 04 | 21 % | 35 % | 74 % | 75 % |
| réseaux 05 | 35 % | 44 % | 75 % | 77 % |
| réseaux, correction 1 | 50 % | 63 % | 77 % | 79 % |
| réseaux, correction 1, seconde moitié | 68 % | remise | 80 % | 82 % |
| relève 02 | 31 % | 46 % | 84 % | 86 % |
| relève 03 | 47 % | 61 % | 87 % | 88 % |
| relève 01 | 62 % | remise | 89 % | 91 % |
| relève 04 | 2 % | 28 % | 91 % | 94 % |
| relève 08 | 5 % | 18 % | 6 % | 8 % |
| relève 05 (avec Maj+H et les échanges de Nico) | 18 % | 29 % | 8 % | 10 % |
| relève 07 | 30 % | remise | 10 % | 14 % |
| relève 06 | 9 % | 27 % | 14 % | 17 % |
| relève, correction 1 | 34 % | remise | 18 % | 18 % |
| lire 01 | 16 % | 25 % | 20 % | 21 % |
| lire 02 | 28 % | 36 % | 22 % | 23 % |
| lire 03 | 36 % | 40 % | 23 % | 23 % |
| lire 04 | 40 % | 49 % | 23 % | 24 % |

## Arrêts de l'epic
Demandé par Nico le 2026-12-24 : noter chaque arrêt et sa raison, pour la session qui rendra l'epic entièrement automatique (D203). Compté depuis son accord pour dérouler (2026-12-23, 17:31). Un arrêt = plus aucun agent au travail. **Une ligne à chaque arrêt, même bref, et l'heure de reprise dès qu'elle est connue.**

| N° | Arrêt | Reprise | Durée | Où | Raison | Reparti grâce à |
|---|---|---|---|---|---|---|
| 1 | 23/12 18:31 | 18:35 | 4 min | ligne de base | trois questions à Nico, dont DEC-34 et DEC-35 : des seuils d'exigences mal posés, vus seulement en les jouant sur le jeu | réponse de Nico |
| 2 | 23/12 18:38 | 18:42 | 4 min | ligne de base | quota de 5 h épuisé | réveil automatique |
| 3 | 23/12 20:53 | 22:20 | 1 h 27 | commun 03 | téléphone en veille, SSH coupé, Claude et son codeur tués | Nico retape `/epic` |
| 4 | 23/12 23:18 | 24/12 00:05 | 47 min | commun 04 | même cause | Nico : « vas y » |
| 5 | 24/12 00:15 | 00:16 | 1 min | commun 04 | session changée pour passer dans `tmux`, codeur perdu | Nico retape `/epic` |
| 6 | 24/12 02:11 | 08:02 | 5 h 51 | verdict du sprint commun | question DEC-36 : EX-5 ne disait pas où poser le compost ; Nico dormait | réponse de Nico |
| 7 | 24/12 10:56 | 11:01 | 5 min | profondeurs, entre 04 et 05 | alerte « contexte bas » : la règle demande de s'arrêter et d'attendre `/compact` | Nico : `/compact` puis `/epic` |
| 8 | 24/12 11:36 | 13:02 | 1 h 26 | profondeurs, entre 05 et 06 | quota de 5 h à 80 %, trop peu pour lancer le codeur du 06 | réveil automatique, sans Nico |
| 9 | 24/12 13:58 | 16:50 | 2 h 52 | verdict du sprint profondeurs | questions DEC-37 et DEC-38 : deux exigences qui mesurent au mauvais endroit, vues seulement une fois le jeu codé | réponse de Nico |
| 10 | 24/12 18:58 | 22:17 | 3 h 19 | audit d'étape | l'orchestrateur attendait l'auditeur « jeu », figé de 18:32 à 21:44 : deux commandes simples rendues trois heures plus tard, cause inconnue. Rien ne prévient quand un agent se fige, et la conception du sprint suivant pouvait avancer pendant ce temps | message de Nico |
| 11 | 24/12 23:52 | 25/12 00:15 | 23 min | air 03 | codeur figé : sa dernière commande n'a jamais démarré, cause inconnue, comme au n° 10. La surveillance neuve (`guette.sh`, un agent muet depuis 20 minutes) a réveillé l'orchestrateur ; codeur arrêté, code intact, un codeur neuf reprend | surveillance, sans Nico |
| 12 | 25/12 03:57 | 04:02 | 5 min | nourriture, entre 03 et 04 | quota de 5 h à 82 %, trop peu pour lancer le codeur du 04 | réveil automatique, sans Nico |
| 13 | 25/12 06:39 | 06:58 | 19 min | réseaux fongiques, tronçon 01 | codeur figé : une de ses commandes, la dernière de trois lancées dans le même message, n'a jamais démarré ; code intact, un codeur neuf reprend | surveillance, sans Nico |
| 14 | 25/12 08:20 | 09:02 | 42 min | réseaux fongiques, entre 02 et 03 | quota de 5 h à 76 %, trop peu pour lancer le codeur du 03 | réveil automatique, sans Nico |
| 15 | 25/12 13:29 | 13:59 | 31 min | réseaux fongiques, correction 1 | question DEC-53 : la seule correction qui tienne change le moteur, se voit au jardin et re-fige le golden sans avoir été annoncée | règle des 30 minutes, sans Nico |
| 16 | 25/12 17:41 | 18:13 | 35 min | relève des vivaces, tronçon 03 | question DEC-55 : le menu des ravageurs révèle que l'effet de la moutarde venait en partie des chenilles ; cinq contrôles internes à changer, ou le jeu | règle des 30 minutes, sans Nico |
| 17 | 25/12 20:28 | 30/12 13:16 | 4 j 17 h | relève des vivaces, avant le tronçon 05 | quota de la semaine, 95 % utilisés | réveil programmé, ou `/epic sous-sol` si la session est fermée ; entre 11:02 et 13:16, le sprint d’outillage tenait l’arbre |
| 18 | 30/12 13:18 | 14:45 | 1 h 27 | relève des vivaces, avant le tri du 30/12 | quota de 5 h à 52 %, sous la marge demandée (52 %) | résultat du rapport attendu par Nico, réveil de 14:32 annulé à sa demande ; reparti à la réception |
| 19 | 30/12 14:51 | 15:00 | 9 min | relève des vivaces, avant le tronçon 05 | question DEC-57 : la relève s'arrête après dix ans, ce que la mesure de l'epic, bornée à dix ans, ne pouvait pas voir | réponse de Nico |
| 20 | 30/12 20:35 | 22:35 | 2 h | relève des vivaces, après le tronçon 07 | fenêtre `/clear` demandée par Nico (2 heures), et question DEC-59 : la dixième année à +24 % pour 20 % | délai écoulé, sans Nico : conseil A suivi |
| 21 | 31/12 04:10 | 05:42 | 1 h 32 | lire sous terre, avant la vérification | quota de 5 h à 49 %, juste sous la marge demandée (52 %) | réveil automatique, sans Nico |

Total des sept premiers : 8 h 19 d'arrêt en 17 h 30 [heures relevées dans l'historique des sessions, à la minute] : questions 5 h 55, SSH coupé 2 h 14, le reste 10 min. Six arrêts sur sept ont demandé Nico.
Deux compactages automatiques, en plein travail (23/12 17:36 et 18:31), n'ont rien arrêté : reprise en 7 secondes chacun. L'arrêt n° 7 vient donc de notre règle, pas d'une limite de l'outil. **Règle changée le 2026-12-24 avec l'accord de Nico** (« oui fait le compact auto et relance l'epic auto ») : contexte bas = écrire l'état et continuer.
Confirmé le 2026-12-24 : compactage automatique à 12:31, pendant la pause n° 8 ; le réveil de 13:02 a marché quand même et l'epic est reparti seul. Au réveil, `quota.sh` a répondu deux fois « on ne sait pas » (aucun relevé depuis la remise à zéro), puis « continuer » une minute plus tard.

## Budget de calcul : mesures du 2026-12-23
`mesures/chrono_tick.py` et `lire_chrono.py`, détail dans `mesures/resultats/resume.txt`. Monde `full`, automate éteint, VM, 4 ans, 3 graines (42, 7, 2026).
- Une semaine : 843 ms en an 4 [VM, n=3 graines], contre 616 ms en an 1 [VM, n=3 graines].
- Parts en an 4 [VM, n=3 graines] : faune 22 % ; lumière et ombre 10 % ; racines qui puisent 9 % ; décomposition 5 % ; eau 1 % ; réseau fongique 1 %.
- Une plante de plus va avec environ 1,6 ms de plus [corrélation 0,77, 12 années-graines, âge du jardin mêlé].
- Estimations par volet, PAS mesurées sauf la première : sous-sol commun −3 à +6 % [prototype, an 5, n=3 graines] ; trois profondeurs +5 à +18 % [estimé] ; quatre réseaux
  +3 à +6 % [estimé] ; relève : dépend du nombre de plantes, +13 % [prototype bridé avec eau, 1 graine, 10 ans] à +42 % [prototype non bridé, 1 graine, 10 ans].

**Alerte du 2026-12-24 (trois profondeurs ③)** : tick entier +14 / +29 / +28 % sur cinq ans contre la fin du sprint 1 [graines 42, 7, 2026, lancés ensemble], pour 8 % visés par la consigne. Boire coûte 4 % [semaine 60, 1 graine] ; le reste vient de
plantes plus nombreuses (326 contre 192, 244 contre 140), bambou en tête (97 / 118 / 101 pieds). À tenir au sprint de la relève, qui freine le bambou et accélère la faune (EX-2, DEC-3).

Plusieurs cœurs (idée de Nico, 2026-12-23) : `mesures/coeurs.py`, `resultats/coeurs_*.txt`, résumé dans `dossiers/01_calcul.md`.

## Notes pour la suite (constats à reprendre dans les dossiers)
- PC de jeu de Nico : i5-4200H, 2 cœurs, confirmé le 2026-12-23. Chantier « plusieurs cœurs » : à écrire en dette à la clôture de l'epic (DEC-4).
- `docs/champs/eau/conception_eau_du_sol.md` §3 donne à l'argile (2,2) plus de réserve qu'à la terre (1,9), avec un flétrissement unique : l'eau UTILE y est donc
  à l'envers de la source (limon 1,40, argile 1,24, sable 0,88 mm par cm). À corriger au dossier eau.
- Réserve utile par étage, 0-20 / 20-60 / 60-200 cm : terre 31 / 56 / 196 mm, argile 28 / 50 / 174, sable 20 / 35 / 123 [calculé depuis la table de l'AFES, sans cailloux].
- Terrain identique d'une graine à l'autre : `init_eco` (`fields/ecofields/container.py`) ne sème que sur `tile_id`. Mesure : `mesures/resultats/sols_par_tuile.txt`.
- La recharge rapide des minéraux (`RECHARGE_DEMI_VIE_ANS`) compense l'absence de fond : à revoir quand les racines puiseront plus bas.
- Eau : `mesures/colonne_eau.py` (essai hors moteur) et `resultats/colonne_eau.txt`. Avant de figer, à mesurer DANS le moteur : mort de soif des vivaces au rythme choisi, coût
  du prélèvement sur trois étages. Terre nue : l'essai laisse l'air vider 20 cm, la source dit 10 à 15 ; ne pas citer ses lignes « nu ».
- **Prototype racines à ne pas reprendre tel quel** : `place_en_surface.diff` lit `foliar_plots` (toute la couronne), donc refuse une graine sous un arbre, contre UC-2.
  Lire `couverture_sol` (tapis bas seul). Ses mesures (plantes, tick +6 / -3 / +3 % [an 5, n=3 graines]) valent pour l'ancienne lecture seulement.
- **Essai DANS le moteur à faire avant de figer** (copie hors dépôt, 10 ans, 3 graines, en parallèle) : trois étages, eau au rythme moitié, partage, levée sur `couverture_sol` ;
  mesurer morts de soif, vivaces restantes, coût du tick.
- À écrire en dette à la clôture : plusieurs cœurs (DEC-4), eau remontée la nuit par les arbres (DEC-18).
- UC-6 vérifié hors moteur : `mesures/uc6_moutarde.py` et `resultats/uc6_moutarde.txt`. L'écart se lit dans le bilan du plantain, peu dans sa taille : prévoir un signe (dossier « ce qu'on voit »).
- Avantage de la moutarde (reprendre l'azote qui descend) : attendu, pas mesuré ; à lire dans l'essai DANS le moteur.
- **Génétique** (Nico, 2026-12-23) : tout ce que l'epic change doit se lire dans l'hérédité. Chaque dossier dit quels gènes il touche ; à reprendre dans la relève et les exigences. Lus au
  code : `tolerance_secheresse`, `tolerance_asphyxie`, `mycorhization`. Aucun gène de profondeur de racines (à créer, DEC-24, avec un coût en sucres) ni d'acidité ; un gène neuf s'ajoute en queue du registre (`plants/caracteres.py`).
- Préférence de Nico, 2026-12-23 : parler simple. Dire la règle et son effet en jeu, pas le nom d'un prototype ni d'une variable.

## Relève : mesures du 2026-12-23 (matière de `06_releve.md`)
Base : moteur `7a3bf107` + `sprint_eau_du_sol/mesures/prototype.diff`, monde `full`, automate éteint, serveur chargé. Scripts : `mesures/releve_vraie_vitesse.py`, brouillons
`mesures/releve/`. Sorties : `mesures/resultats/releve_*.txt`.
- **Dix ans, touffes à vraie vitesse (une pousse par an, au printemps) + vraies graines + levée sur la couverture au sol** contre référence :
  bambou 5 / 4 / 3 contre 89 / 71 / 75 ; achillée 344 / 507 / 353 contre 0 ; ortie 319 / 284 / 255 contre 31 / 26 / 28 [graines 42 / 7 / 2026].
  Naissances d'achillée venues des touffes : 102 à 150 sur 1 373 à 2 649, donc ce sont les GRAINES qui envahissent [n=3 graines].
  Vivaces posées encore là, sur 36 : 31 / 23 / 25 contre 25 / 22 / 24 [graines 42 / 7 / 2026]. Calcul : +25 à +29 % [CPU, n=3 graines], au-dessus de DEC-3 : il faut un frein.
  Dans le jeu une touffe est adulte en 2 à 3 semaines et peut aussitôt en faire une autre : c'est ce qui faisait exploser le bambou.
- **Rossolis** : avec `temp_min_growth` 0 °C, morts entre 166 et 320 semaines ; avec en plus `photo_max` 2,5, les 6 pieds tiennent 315 à 359 semaines [n=3 graines], puis la vieillesse
  (déclin réglé pour 8 ans). Il lui faut donc ce réglage ET une relève (rosettes filles, graines).
- **Thym, menthe, fraisier, violette** : morts 18 à 62 semaines après l'ouverture [n=3 graines]. Perdent 1,2 à 2,6 fois leur feuillage au premier printemps et au premier été [n=3 graines] (`apply_mutations`, ravageurs et
  grêle PAS séparés). `appetence_feuille` sert à la fois au goût du joueur et à l'attrait des ravageurs (thym +0,3, menthe +0,4).
  **Essai goût −0,5 pour thym, lavande, menthe : ne suffit PAS.** Semaine de mort (l'ouverture est en semaine 10) : thym 139 / 72 / 107 contre 72 / 70 / 30, menthe 72 / 69 / 64 contre 58 / 33 / 56 [graines 42 / 7 / 2026].
  Autre cause vue, pas isolée : la terre se lasse déjà de ces trois plantes (`autotox`), leur production tombe à 0,72 en un an ; ombre pour menthe et violette (graine 2026).
- Sources lues par extraits : achillée 7 à 20 cm par an (gardenorganic.org.uk/weeds/yarrow) ; ortie jusqu'à 0,5 m (icl-growingsolutions.com) ; bambou plus de 1 m (RHS, bamboo-control), pousses
  au printemps (link.springer.com/article/10.1186/s40529-016-0126-x) ; terre qui se lasse, plus forte pour les espèces abondantes (Maron 2016, vtechworks.lib.vt.edu/items/740777c3-a9df-4f7d-87cf-1e6e4648347e),
  avis contraire (Müller, Constance) ; renouvellement surtout par bourgeons (PMC6612937) ; rosettes filles du rossolis (fermanagh.bsbi.org/drosera-rotundifolia-l) ; violette, fleurs fermées (awkwardbotany.com).

## Essai dans le moteur : ce qu'on sait le 2026-12-23
Code `mesures/proto_sol.py`, mode d'emploi et écarts au plan en tête de `mesures/essai_moteur.md`. Deux ans, trois graines : `mesures/resultats/essai_deux_ans.txt`.
- Vivaces posées encore là, sur 36 : 34 / 35 / 35 avec tout, contre 29 / 33 / 32 en référence [deux ans, graines 2026 / 42 / 7].
- Vivaces mortes au sec : surtout des trèfles en graine 42 ; ailleurs 5 à 10 morts en deux ans [deux ans, n=3 graines, automate éteint].
- Haut gorgé, en semaines par an : terre sur roche 20 à 26, argile 7 à 17, sable et terre profonds 0 [deux ans, n=3 graines, hors tuile de la mare] : au-dessus de l'essai en colonne pour l'argile (6 à 9).
- Un tiers des plantes manque de phosphore en juillet : ce sont les trèfles, 200 à 251 pieds en l'an 2 [semaine 60, graines 42 et 2026], qui vident la tuile sud. Le besoin de lumière ne les freine pas là.
- Réseau des racines : 0,5 à 0,7 en moyenne ; après une bêche de mars, première parcelle à 0,23-0,40 en 18 semaines, 0,35-0,62 en 27 [`BORD` 0,15, graines 42 et 2026] : vitesse voulue par DEC-23.
- Le parasite s'éteint (0,000) : aucun arbre affaibli pour le nourrir en deux ans. À revoir sur dix ans ; sinon le garder dans les souches.
- Temps, essais en parallèle : prélèvement 82 à 86 ms par semaine, réseaux compris (17), eau 10 ms [78 semaines, 6 essais ensemble]. Total contre référence : à lire sur les dix ans.

## Use cases joués dans la copie du moteur (2026-12-23)
Scripts `mesures/uc_dans_moteur.py` (UC-3, UC-6, UC-9, couvert de moutarde) et `uc_dans_moteur_2.py` (UC-1, UC-2, DEC-24) ; sorties `resultats/uc_dans_moteur*.txt` ; chiffres dans les dossiers 03, 04, 05.
Tous vont dans le sens voulu. Choix technique pris : le flétrissement lira l'eau reçue dans la semaine (`drought_memory` arrive 4 à 7 semaines trop tard [n=3 graines]).

## Dix ans, tout ensemble dans la copie du moteur (2026-12-23)
Sorties `mesures/resultats/essai_dix_{tout,ref}_{42,7,2026}.txt`. Ordre des chiffres : graines 42 / 7 / 2026.
- **Calcul : +4 / +5 / +3 %** contre le jeu actuel [CPU total, six essais ensemble, n=3 graines] : DEC-3 tenue, réseaux et trois étages compris.
- **Vivaces posées encore là, sur 36 : 30 / 29 / 30** contre 25 / 22 / 24 [dix ans, n=3 graines]. Critère (au moins 30) manqué de peu en graine 7.
- **Arbres** : tous encore là, frêne compris (il mourait dans la référence en graine 7).
- **Trèfle, trop : 238 / 124 / 182** contre 86 / 42 / 65 [dix ans, n=3 graines]. La moitié des plantes manque de phosphore en juillet, surtout lui [n=3 graines].
- **Ortie 38 / 58 / 54, bambou 49 / 7 / 0, lierre 42 / 1 / 23** : ils montent encore à dix ans, à surveiller [n=3 graines]. Sous l'allée : bambou 17 / 7 / 0, ortie 10 / 12 / 12 passages.
- **Disparues** : fraisier et thym partout ; achillée, lavande, menthe, violette, armoise dans une ou deux graines sur trois ; consoude 42, bambou et fétuque 2026.
- **Pourquoi, d'après `suivi_vivaces.txt` [deux ans, n=3 graines]** : elles sont posées UNE seule fois (achillée : cinq) et ne font presque aucun jeune (achillée, thym, lavande, armoise : 0 à 5 naissances en dix ans). La mère
  se porte bien, puis meurt de vieillesse. Suspect, PAS vérifié : le tapis de trèfle prend la place où leurs graines lèveraient (`couverture_sol`) ; sinon les filtres `SOLEIL` et `AGE`.
  Violette (6,1) tuile N : noyée au printemps en graine 7 (profil terre sur roche), affamée d'ombre en 2026. Fraisier : passe à l'ombre dès l'an 2 (lumière 0,2 à 0,3) en graines 42 et 7.
- **Terre sur roche** : haut gorgé 20 à 35 semaines par an [dix ans, n=3 graines] ; trop pour une tuile où vivent violette et consoude. Le tirage du profil peut éviter la roche sous la tuile N.
- **Parasite : 0,000 à dix ans** [n=3 graines]. À corriger : la souche d'un arbre mort doit le nourrir des années.

## Relève réglée dans la copie du moteur (2026-12-23, seconde session)
Sorties : `mesures/resultats/reglage_releve.txt`. Les trois suspects notés plus haut (phosphore du trèfle, tapis, filtres) sont tranchés :
- **Trèfle** : ce n'était PAS le phosphore mais ses stolons, restés à la vitesse du moteur (484 à 738 pousses contre 5 à 10 graines levées [150 semaines, n=3 graines]). Options `trefle` (30 cm par an)
  et `brins` (trois stolons par pied et par an, fraisier aussi).
- **Ombre du tapis comptée deux fois** (chute puis levée) : à GARDER, sinon l'achillée envahit, 63 à 113 pieds [cinq ans, n=3 graines] contre 16 à 50 (option `unefois`, écartée).
- **Roche** : erreur du brouillon, elle ne laissait RIEN sortir. Fendue (moitié de l'excès par semaine [supposé]) : 14 semaines gorgées au pire [cinq ans, n=3 graines] contre 35. Le tirage du profil n'a plus à éviter la tuile N.
- **Gel** : `_marge_bourgeons` (`sim/engine/reponse_thermique.py`) tue toute herbacée 4 °C sous sa limite ; un gel efface fraisiers, menthes et bambous [graine 2026]. Option `souche` (marge 12 °C pour les vivaces basses) → DEC-31.
- **Limaces et chenilles** vidaient trèfle et violette : option `menu2`.
- **Pieds** : option `pieds`, 14 plantes de plus à l'ouverture, places dans le script → DEC-32.
- **Parasite** : mange aussi du bois mort (`SOUCHE` 0,4) ; encore 0,000 à 0,001 à cinq ans [n=3 graines], donc PAS réglé.
- **À cinq ans** : vivaces 36 / 35 / 35 sur 36 avec trois pieds (essai E), 36 / 35 / 36 avec un seul (essai F) ; trèfle 13 à 25 pieds, achillée 9 à 51 [graines 42 / 7 / 2026].
  Manquent : framboisier (graine 7), myrtille (graine 2026, trois pieds). 
- **À dix ans** (`releve_dix_{E,F}_*.txt`) : vivaces 36 / 34 / 33 sur 36 avec trois pieds (E), 35 / 32 / 34 avec un seul (F), contre 25 / 22 / 24 aujourd'hui [graines 42 / 7 / 2026].
  Trop de violettes, 135 / 140 / 64, et de menthes, 38 / 174 / 89 [essai E, mêmes graines] : des graines dès la première année (`AGE` 20 semaines, contraire à DEC-25). Bambou 38 / 41 / 71, il monte encore.
  Trèfle 4 / 1 / 2 : il s'efface, proche de la disparition. Fétuque, framboisier, myrtille et armoise manquent dans une ou deux graines.

## Critique des conceptions (2026-12-23, vérifiée au code) : à reprendre dans les kickoffs
- **Ordre du tick** : `sim/engine/boucle.py` fait tout pour une tuile puis passe à la suivante. Les tuiles ne se lisent pas entre elles pendant la boucle (merle, caches, mulot viennent après) : la couper en
  deux autour de l'étape 8 (`_apply_uptake`) ne change donc pas l'état. Mais le golden hache aussi le JOURNAL ligne à ligne (`tests/test_golden.py`) : un tampon de journal par tuile, recollé à la fin, et le
  golden doit rester INCHANGÉ. C'est le premier tronçon de `sprint_sous_sol_commun`, sa preuve est là.
- **Hors tuile, tout suit les mêmes racines** : prélèvement, exsudats, allélopathie, terre lassée, campagnol, structure par les pivots, parasite. Lecteurs de `root_plots` à passer sur les cellules du monde :
  `sim/engine/croissance.py` (252, 310, 510), `racines.py` 99, `effects/resolution.py` 97, `nutrition_plante.py` 59, `voix_etres.py` 54 et 64, `semiologie.py` 99, `vigueur_plante.py` 73, `champignon_role.py` 36 et 53,
  `fields/population/resources.py` 364, `ecofields/structure.py` 49, `autotoxicite.py` 57 et 73, `sol.py` 190. Sous l'allée et la ceinture : eau, N, P, K, puis réseaux ; le reste de ce qu'une racine y dépose est perdu.
- **Refus « une racine est là »** à lever : `mortalite.py` 256, 334, 384 ; `succession.py` 494, 534 ; `seedbank.niche_index`. Pots inchangés (`world/container.py` 296).
- **Taille** : `boucle.py` 337, `succession.py` 306, `container.py` 320 lignes de code. Le sous-sol va dans un paquet neuf `fields/sous_sol/` (cellules, profils, eau, minéraux, réseaux : un fichier chacun).
- **Couches** : `fields/sous_sol/` ne lit jamais `sim`. La demande des plantes se calcule dans `sim/engine/`, le service au prorata dans `fields/`.
- **Sauvegarde** : aucune au code, rien à migrer ; l'état neuf tient en listes simples, prêtes pour le JSON.
- **Automate** : `tools/jardinier_auto/diagnostic.py` arrose sous `HUMIDITE_BASSE` ; l'échelle du haut ne change pas, à relire au sprint de l'eau avec la dose de 40 mm.
- **Philosophie** : aucun bonus direct, aucun tirage au hasard, chiffres dans le pont seulement (l'écran montre couleur, port, pourpre, fils blancs). Règle 7 renforcée : terrain propre à chaque graine.
- **EX-8** (au pied de l'arbre) passe dans `sprint_nourriture_racines` : elle dépend de l'eau ET de la nourriture.
- **Faune** : `tick_populations` prend 22 % du tick [VM, an 4, n=3 graines] ; mesuré avec `mesures/part_faune.py` : 200 ms sur 852 en an 4, dont 27 % pour des guildes
  endormies (lumière du jour sous leur seuil, donc cible nulle) et 43 % dans la lecture des ressources et de l'habitat [VM, graine 42, an 4]. Sauter les endormies (la population ne fait que décroître) rend jusqu'à 54 ms
  [même mesure, borne haute], soit 6 % du tick, plus que les 4 points qui manquent à EX-2. `activite` et `faim` (affichage seul) sont à garder justes. Golden inchangé sur ce tronçon.

## §REPRISE
**Nico, le 30/12 à 23:14 : « tu peux enchaîner sans attendre une demi-heure jusqu'à 9 h du matin ».** Jusqu'au 31/12 à 9:00 : pas de fenêtre `/clear` ni d'attente de 30 minutes ; une question suit le conseil tout de suite, écrite en `DEC-n` « à confirmer à la recette », et tout lui est dit au réveil. Ne change pas : un seul codeur à la fois, rien d'irréversible, quota respecté, la recette reste à lui. Après 9:00, règles habituelles.
**Fenêtre du 30/12 à 20:35 refermée** : Nico a relancé `/epic` à 20:45 dans une session neuve.
**DEC-59 = A, prise par défaut le 30/12 à 22:35** (sans réponse de Nico au bout des deux heures, à confirmer à la recette) : EX-2 tient sur dix ans (1,08), pas sur la dixième année (1,24 pour 1,20) [une partie par graine] ; on continue, le seuil reste, remesure après D207. Aucune question n'attend.
**Tronçon 06 fait, relu et commité le 30/12** (vue ; golden et pont inchangés). Sprint clos côté code, journal 267 écrit. **Vérifié le 31/12** (`verif/verdicts_2026-12-31_sprint_releve_vivaces.md`) : 43 exigences sur 46 tenues, EX-26 attend Nico, EX-2 au bord (1,21 pour 1,20, DEC-59), **EX-29 échoue** (9,15 % pour 10, graine 42). **Correction 1 faite, relue et commitée le 31/12** (DEC-60, golden `3dd4c060…`, population et vigueur inchangées). **Deuxième passe conforme le 31/12**, 45 exigences sur 46, EX-26 attend Nico (`verif/verdicts_2026-12-31_sprint_releve_vivaces_2.md`) ; EX-2 à 1,14 cette fois, au bord. §3 g fait : rien de perdu en silence. Trié, sprint `conforme`. D149 fait, relu et commité le 31/12 (pont 0.6.61, golden inchangé). `sprint_lire_sous_terre`, sans fenêtre (nuit d’autonomie) : consignes relues le 31/12 (mission 3), DEC-61 prise. Tronçon 01 fait, relu et commité (golden inchangé, pont 0.6.62). **PROCHAIN GESTE** : complément DEC-62 fait et commité (compris à la 43e semaine jouée [graines 42, 7, 2026, une partie chacune]) ; tronçon 02 fait, relu et commité (golden inchangé, pont 0.6.63) ; tronçon 03 fait, relu et commité (golden inchangé, pont 0.6.64) ; tronçon 04 fait, relu et commité (vue seule) ; journal 268 écrit. **ARRÊT QUOTA le 31/12 à 4:10** (5 h à 49 %, marge 52 %), **reprise à 5:42** par un réveil lancé dans la session ; session fermée, Nico tape `/epic sous-sol`. Aucun agent en route, arbre propre, aucune question. Reparti à 5:42. **Vérifié le 31/12** (`verif/verdicts_2026-12-31_sprint_lire_sous_terre.md`) : 46 exigences sur 50 tenues, trois attendent Nico, **EX-2 non tenue** (1,24 pour 1,20, DEC-59). §3 g fait, rien de débranché. Trié, sprint `conforme`. Texte du cèpe corrigé. **Audit fait le 31/12** (`audit/audit_2026-12-31.md`), rouges contre-vérifiés ; DEC-63 et DEC-64 prises par défaut, D210 neuve. **PROCHAIN GESTE** : commentaire faux de `fiches_reseaux.py` et import inutile (codeur), puis EX-29 reprise (testeur, départ : ce commit), puis un auditeur « travail » neuf sur EX-29 seul, puis liste de recette en dix points, puis la donner à Nico.
- **Règle neuve de Nico, 30/12** : avant CHAQUE nouveau sprint, le prévenir qu'il a une fenêtre pour `/clear` et `/epic sous-sol` (skill `/epic` §3 h). Prochaine : avant `sprint_lire_sous_terre`.
- **Surveiller un codeur** : une commande en arrière-plan qui regarde chaque minute l'âge de son fichier de sortie, réveil après 45 minutes de silence.
- **Après le 06** : `/verifier` (tests à reprendre : EX-10 et gel, voir plus bas), tri, puis outils de départ dans l'abri (D149), puis `sprint_lire_sous_terre`.
- **Déjà dit à Nico** : DEC-57, DEC-58, Maj+H, trop d'arbres au départ (D207, après la vérification de l'epic).
**DEC-57 tranchée par Nico le 30/12 : A, corriger maintenant ; une espèce peut envahir si c'est émergent** (DEC-34 assouplie : si EX-35 échoue au verdict et que le milieu l'explique, ce n'est pas une correction, c'est à dire à Nico). Aucune question n'attend. Tri du 30/12 fait.
**Tronçon 08 fait et commité le 30/12** (golden `04c5c9cd…`, population inchangée) : 29 vivaces sur 36 l'an 25 sur chaque graine, pour 30 visées ; il manque des clairières, D207 neuve, à concevoir avec Nico après l'epic.
**PROCHAIN GESTE** : `sprint_releve_vivaces`, 05 fait et commité le 30/12 (golden inchangé, pont 0.6.60) ; EX-10 précisée (DEC-58, à confirmer à la recette) ; 07 fait et commité le 30/12 (golden inchangé) ; puis **06**. Pour `/verifier` : tests à reprendre, EX-10 (groupe des courtes : achillée, fraisier, pissenlit) et gel : `ex_gel.py` doit imposer la semaine affichée 2, pas la 3. Maj+H (arbres pâlis, D208) fait et commité le 30/12, hors epic, à dire à Nico pour la recette. Entre ce sprint conforme et `sprint_lire_sous_terre` : outils de départ dans l'abri (D149), commit à part ; dire à Nico que le puits peut changer de place dans certains jardins.
Étape 3. Les six sprints sont figés (32 tronçons). Ligne de base faite le 2026-12-23 : `verif/verdicts_2026-12-23_base.md`. Réponse de Nico le 2026-12-23 : « 1.b 2.b, mais ça dépend du nombre de vivaces au départ, 3.oui » :
DEC-34 et DEC-35 prises, exigences corrigées (seuils en part des vivaces posées).
Ligne de base conforme à la deuxième passe : `verif/verdicts_2026-12-23_base_2.md`. Une alerte connue, EX-6, à juger au premier sprint.
`sprint_sous_sol_commun` : six tronçons codés le 2026-12-24, golden `5f4df380…`.
DEC-36 prise par Nico le 2026-12-24 (« a ») : EX-5 juge les racines, un bac partagé entre les parcelles d'en face où l'arbre puise, seuil 5 % ; le geste qui étale est en dette (D198). Vérifié de nouveau le 2026-12-24 : les cinq exigences tenues, conforme (`verif/verdicts_2026-12-24_sprint_sous_sol_commun_2.md`). Découvertes triées le 2026-12-24.
`sprint_trois_profondeurs` : consignes relues le 2026-12-24, ouvert. **Les six tronçons sont faits, vérifiés, commités et poussés le 2026-12-24** (golden `5dabf913…`, population `28f6db08…`, pont 0.6.52). Aucun agent en route.
**Réponse de Nico le 2026-12-24 : « si je n'ai pas répondu en 30 minutes, suis tes propres recommandations. ici. 1.a 2.a 3.oui ».** Aucune question n'attend.
DEC-37 = A et DEC-38 = A, EX-16 et EX-14 précisées. Deux règles neuves, écrites au skill `/epic` §3 : une mesure mal posée ne s'arrête plus (conseil pris, « à confirmer à la recette ») ; toute autre question attend 30 minutes, puis le conseil est suivi.
Correction 1 faite et relue le 2026-12-24 : golden `5dabf913…`, population `28f6db08…` et vigueur inchangés, pont 0.6.53 (option `sans_riviere`).
Deuxième passe conforme le 2026-12-24, seize exigences sur seize : `verif/verdicts_2026-12-24_sprint_trois_profondeurs_2.md`.
Découvertes triées, sprint `conforme`.
**L'epic est amendé, 2026-12-24, sur la réponse de Nico (DEC-39)** : la terre doit sécher selon la chaleur, le ciel et le vent. Un petit sprint neuf, `sprint_air_qui_seche`, passe AVANT `sprint_nourriture_racines`. Il ferme D204 et rouvre la voie à D107.
**Demande de Nico, 2026-12-24** : « il faut un skill qui audite le travail de l'epic, sa propreté, son efficacité, sa pertinence… ce skill se lancera à la fin de l'epic ». Fait : `/audit-epic`, branché au §4 de `/epic`, avant la recette. Essai en cours sur les deux sprints finis (deux agents, missions « jeu » et « travail », rapports dans `audit/`) : lire ses rouges AVANT de coder la suite.
**Nico, 2026-12-24 vers 22:15 : « je ne fais plus rien jusqu'à demain matin, dans 10 h au moins. Sois autonome d'ici là. »** Jusque vers 8:15 le 25/12, aucune question n'attend : le conseil est suivi tout de suite, écrit en `DEC-n` « suivie sans Nico,
à confirmer à la recette », et tout lui est dit au réveil. Ne change pas : aucun appel DeepSeek, un seul codeur à la fois, rien d'irréversible, la recette reste à lui.
**Audit « travail » : rouges dits à Nico le 2026-12-24** (« dériver », EX-18, vent) ; il n'a pas répondu dessus.
**Audit d'étape fini** : `audit/audit_2026-12-24.md`, quatre rouges confirmés. À DIRE à Nico au réveil : le rouge neuf (les plantes étouffent sur l'argile), les quatre décisions prises sans lui (DEC-40 à 43), et que la mémoire du sol n'était PAS une perte cachée (modèle qu'il a validé le 2026-12-22 ; je lui avais dit le contraire).
**PROCHAIN GESTE**, dans l'ordre :
1. FAIT : `sprint_air_qui_seche` figé (quatre tronçons, EX-46 à EX-50, doc `docs/champs/sol/conception_air_qui_seche.md`).
2. FAIT : tests d'EX-46 à EX-50 écrits avant le code (`verif/verdicts_2026-12-24_base_air_qui_seche.md`), consignes relues. 01 fait (golden `f82ef1b9…`, population `db6b2784…`). 02 fait (golden `2ec91ffb…`, population inchangée). 03 fait (pont 0.6.54, golden inchangé). 04 fait. Vérifié : 21 exigences sur 21 (`verif/verdicts_2026-12-25_sprint_air_qui_seche.md`) ; §3 g fait, rien de perdu en silence. Trié, sprint `conforme`.
   À DIRE à Nico aussi : les plantes de plus de 80 cm demandent 13 à 14 % d'eau de plus sur l'année, elles sont en plein vent [calcul hors jeu, 3 graines] ; au froid, une argile gorgée abîme bien moins les racines (DEC-42) ; le jardin est un peu plus sec, 4 à 12 % de plantes en moins au bout de deux ans, soif du deuxième été +3 points [graines 42, 7, 2026, une partie chacune]. Hors de la mare, le signe « étouffe » ne se montre plus dans une partie ordinaire, seulement après une très longue pluie [trois ans, mêmes graines] ; avant l'epic il touchait 0 à 1 % des herbes d'argile. Dit à Nico le 2026-12-24. Une canicule du jeu ne se distingue presque pas d'un beau temps à l'œil (51 % de terre craquelée contre 45 %) [graine 2, une partie], et l'abri ne se voit pas l'été.
3. `sprint_nourriture_racines` : consignes relues (mission 3). 01 fait (golden `cc4d916c…`, population `385eacbd…`). 02 fait (golden `b154a118…`, population `69769b6d…`). 03 fait (golden `895fbf92…`, population `143a9e17…`). 04 fait (golden inchangé, pont `0.6.55`). 05 fait (vue ; golden et pont inchangés). Vérifié le 2026-12-25 : conforme, 26 exigences sur 26. Trié, conforme.
**DEC-55 tranchée sans Nico le 25/12 à 18:13 : A** (les cinq contrôles internes disent les sucres sans les juger, EX-29 ne bouge pas). Aucune question n'attend. **Tronçon 03 fait et commité** (golden `de264f49…`, population `f2bbf3db…`). **Tronçon 01 fait et commité** (golden `cb09c404…`, population `9d1f5b81…`). **Tronçon 04 fait et commité** (rien ne change au jeu, golden inchangé) : à dix ans EX-20 et EX-32 à EX-35 tiennent, EX-2 dépasse la dixième année (1,29 pour 1,20). Choix technique pris sans question, dans DEC-3 : accélérer encore, tronçon neuf `07_vitesse.md`. **ARRÊT QUOTA le 25/12 à 20:28** (95 % de la semaine) : **reprise le 30/12 à 11:02**, par un réveil lancé dans la session ; session fermée, Nico tape `/epic sous-sol`. Arbre propre, aucun agent en route, aucune question en attente. À la reprise : relire le quota, puis **tronçon 05, codeur neuf**, puis 07, puis 06. **Rapports C, Maj+C et Z de Nico : reçus et lus le 30/12**, section « Rapports C, Maj+C et Z » plus haut ; il reste à les trier (scrummaster). **Le sprint d'outillage `sprint_rapports_courts` (accord de Nico, hors epic) est CLOS le 30/12** : golden inchangé, pont 0.6.59, l'arbre est libre. **PROCHAIN GESTE** : scrummaster, trier les trois tableaux du 30/12 (section « Rapports C, Maj+C et Z »), puis tronçon 05, 07, 06.
**`sprint_reseaux_fongiques` conforme et trié le 25/12** (DEC-48 à DEC-54 à confirmer à la recette). Aucune question n'attend. **En cours : `sprint_releve_vivaces`** (départ `420390a3`), kickoffs relus ; ordre des tronçons : 02, 03, 01, 04, 05, 06. Tronçon 02 fait et commité (golden `1d723f99…`, population inchangée). Ordre changé : **03 se joue avant 01**, le gel tuait net trèfle et bambou de la graine 2026. **Pour sa vérification** : le gel de `verif/ex_gel.py` (EX-38, EX-39) tombe en semaine 3, trop doux même doublé ; au testeur de choisir la semaine, avec un jardin témoin sans gel.
**Nico, 2026-12-25 vers 14:05** : il fait tourner le jeu pendant des heures aujourd'hui et enverra les rapports C (vitesse), Maj+C (chronique des espèces) et Z (à-coups de zoom). Version poussée à cette heure : `f1a3a061`, pont 0.6.56, SANS DEC-53. Les lire contre les mesures de l'epic à la même version, et demander graine et automate s'ils manquent. Il n'a pas répondu à DEC-53.
4. `sprint_reseaux_fongiques` : consignes relues (mission 3), DEC-44 et DEC-45 au tronçon 02, seul re-figeage. 01 fait (golden inchangé). 02 fait (golden `4babb180…`, population `3540e405…`, seul re-figeage du sprint). 03 fait (golden inchangé ; DEC-48 et DEC-49 à confirmer). 04 fait (golden inchangé, pont `0.6.56` ; DEC-50 et DEC-51 à confirmer). 05 fait (vue ; golden inchangé). Journal 265 écrit. Vérifié le 25/12 : 32 passent, **EX-23 et EX-29 échouent** (`verif/verdicts_2026-12-25_sprint_reseaux_fongiques.md`), deux vrais défauts, exigences et seuils laissés tels quels. **`correction 1`, première moitié commitée** : EX-23 réglée (DEC-52), banc de la moutarde repris, golden inchangé. Seconde moitié à trancher : le réseau ne livrerait que le phosphore qui manque (DEC-53, re-fige golden et population ; patch `/tmp/claude-1000/s/101894282272/scratchpad/r_c1/piste_moteur.patch`, recopié dans `00_etat.md` du sprint ; effet au jardin en cours de mesure, `scratchpad/jardin/`). **En cours : `correction 1`** (codeur neuf lancé vers 12:10, départ `a1e2f422`), puis `/verifier` de nouveau, tri, §3 g (`--depuis 1a486f10`). DEC-50 à compléter après la correction. À surveiller : EX-23 et EX-24 (les souches se colonisent seules), annoncées tendues par la relecture.
   À DIRE à Nico : DEC-44 (pommier du bord) ; une feuille ou un fruit mangé rend environ 16 % de moins le premier été [estimé, mêmes graines] ; 9 % de rejets en moins en graine 7, 2 % sur les trois. DEC-45 (pourpre d'été, surtout le trèfle) ; la terre froide ralentit à peine la pousse, contrairement à DEC-28. DEC-46 (la lignée courte gagne presque partout par temps ordinaire, sauf au pied des arbres sur sable). DEC-47 (sur l'argile, un gros arrosage rare fait remonter les racines). En graine 2026, vivre au pied du pommier ne coûte rien au plantain : 95 % de survie contre 94 % au large [une partie].
   À DIRE à Nico : la soif commence au quart de la réserve, la conception accordée disait la moitié (phrase corrigée, calcul inchangé).
**Essai dans la copie du moteur, 2026-12-24** (`/tmp/claude-1000/s/101894282272/scratchpad/proto_air/`, copie `v2` = la plus récente, réglages `sim/soif_air.py` et `fields/sous_sol/eau.py`) :
- soif de la semaine = saison × tirage(T, nuages) / normale ; tirage = (T + 17,8) × (1 − 0,55 × nuages) (Hargreaves) ; normale = moyenne de trente ans de la même graine, lissée sur 5 semaines, 0,14 s une fois par partie ;
  puis × (1 + 0,8 × vent local) sur chaque parcelle et chaque plante basse, vent plein pour une plante de plus de 80 cm. Le jardin ne reçoit que 24 à 43 % du vent [dix semaines, graines 42, 7, 2026] : normale calculée avec 0,3.
- canicule imposée après la pluie : le haut perd en deux semaines 1,19 et 1,18 fois ce qu'il perd par beau temps [graines 42 et 7, une partie chacune].
- air des racines : 2,0 = gros trous vides, 3,0 = pleins, pour chaque terre ; besoin d'air × 2,5^((T−18)/10), plafonné à 1. Résultat : 0 % de plantes d'argile qui étouffent sur trois ans [graine 2026]. Peut-être trop doux : l'argile doit encore punir une longue pluie (rejouer EX-18).
- à finir : `runs/abri_*` (avec et sans abri, un an), `runs/noye_*` (trois ans), puis les tests `verif/` contre `v2` avant de figer.
La formule d'avant existe encore, `demande_climatique` (`sim/engine/transpiration.py`) ; calcul des effets : `/tmp/claude-1000/s/101894282272/scratchpad/air.py`. La moyenne de l'année ne doit pas bouger, pour ne pas défaire EX-9 à EX-18.
Outils de l'orchestrateur pour ces mesures, hors dépôt : `/tmp/claude-1000/s/101894282272/scratchpad/ex16/` (`rive.py`, `sable.py`).
**Contexte bas : on ne s'arrête plus** (Nico, 2026-12-24). Mettre ce fichier à jour, commiter, continuer ; après le compactage automatique, repartir du §0 de `/epic` sans attendre.
**À chaque arrêt, quel qu'il soit** : une ligne dans « Arrêts de l'epic » (demande de Nico, 2026-12-24), avant de rendre la main.
Pour relire vite un tronçon : rejouer en parallèle (`xargs -P 6`) golden, population, vigueur et les suites nommées dans le carnet. `test_automate_determinisme` dépasse deux minutes : lancer ses sept fonctions séparément. Consigne des codeurs : celle de `/sprint-auto` §2a et §1bis, plus « tu es seul à coder,
pas de sous-agent, suites en parallèle, aucun script de `verif/`, aucun seuil déplacé ».
Marges minces à surveiller au verdict : EX-10 en graine 42 (2 semaines pour 2 exigées), EX-11 en graine 42 (82 % pour 80) et en graine 7 (81 %) ; EX-16 manquée selon le codeur sur deux tuiles de la graine 7 (80 et 84 % pour 90) : si le testeur le confirme, `correction 1`. Pour le testeur, si EX-14 sort « non observable » : relire l'exigence, son test veut un haut à 1 sur sable juste après la pluie. Commit de départ passé de `360c2448` (vrai début du sprint) à `8a7f46a3` (les verdicts) : le testeur y a repris son test, aucun codeur n'a tourné depuis.
Choix technique pris à la relecture : `plants[].nourriture` dit la part RESSENTIE par la plante, pas « servi / demandé », qui vaut 1,000 même sur une terre vidée [30 semaines, n=3 graines].
Jeu de départ pour EX-2 : copie de `data/code` au commit `23e635f8`, à donner par `SYMBIOSE_MOTEUR_DEPART`.
Historique de la conception :
1. FAIT : essai G lu (`mesures/resultats/releve_dix_G_*.txt`, référence `releve_dix_ref_avec_G_*.txt`), c'est l'essai RETENU, options `trefle pieds brins souche menu2 age2`.
   Vivaces 36 / 33 / 33 sur 36 contre 25 / 22 / 24 ; plus nombreuse : violette 68, fraisier 82, bambou 75 ; calcul total −5 / +5 / −8 % [dix ans, graines 42 / 7 / 2026, lancés ensemble].
   **À DIRE à Nico** : la dernière année seule, la semaine médiane coûte +41 / +27 / +5 % [mêmes essais], donc au-dessus de DEC-3 en fin de partie ; la faune, première dépense, est à accélérer (DEC-3 le prévoit).
3. FAIT : parasite, voir l'essai I au point 5.
4. FAIT : `dossiers/06_releve.md` et `05_champignons.md` portent ces chiffres.
5. FAIT : `02_exigences.md` écrit (40, contrôle conforme) par `mesures/brouillon_exigences.py`, à relancer depuis le dossier de l'epic si on y touche. EX du budget : +20 % sur dix ans ET sur la dixième année
   seule ; l'essai G ne tient pas encore la seconde (+24 % en moyenne [médianes de la dernière année, n=3 graines]) : `sprint_releve_vivaces` finit par accélérer la faune.
   Mission 1 du scrummaster FAITE le 2026-12-23, « à reprendre », neuf points, tous corrigés dans les dossiers et les exigences (44, conforme). Choix techniques pris : réseau des racines dans l'étage du haut seul ;
   rosé des prés et clitocybe (`fields/fongique.py`) passent au réseau de l'humus ; l'écran de la soif (`sim/semiologie.py`, signe `secheresse`) lira l'eau reçue ; froid et phosphore dans l'étage du haut seul ;
   DEC-17 et le ralentissement de `RECHARGE_DEMI_VIE_ANS` vont dans `sprint_nourriture_racines`.
   FAIT : essai H (G + `recharge` : retour des minéraux deux fois plus lent), `resultats/releve_cinq_H_*.txt`. À cinq ans : vivaces 36 / 35 / 34 sur 36, contre 36 / 35 / 35 sans ; plantes qui manquent
   d'azote en juillet 38 / 50 / 33 % contre 14 / 23 / 12 % ; de phosphore 14 / 12 / 11 % contre 26 / 25 / 15 % [cinq ans, graines 42 / 7 / 2026].
   FAIT : essai I, le même sur dix ans, `resultats/releve_dix_I_*.txt` : c'est l'essai RETENU (DEC-33 = A). Vivaces 36 / 35 / 32 sur 36 ; plantes 379 / 436 / 301 ; azote manquant en juillet
   36 / 48 / 34 % ; trèfle 31 / 34 / 15 ; plus nombreuse : bambou 69 ; semaine médiane de la dernière année 1116 / 1146 / 847 ms contre 880 / 997 / 1060 en référence, soit +27 / +15 / −20 %
   [dix ans, graines 42 / 7 / 2026, PAS lancés avec la référence].
   Parasite : dans l'essai I il tient en graines 7 et 2026 (jusqu'à 0,57 et 0,63 sur 17 et 9 parcelles à dix ans) et s'éteint en graine 42 avant cinq ans, un jardin SANS forêt (prairie et friche). Choix technique
   pris : la forêt de la ceinture le garde toujours. EX-32 réécrite en ce sens.
   Essai J (I + `foret`, cinq ans, `resultats/releve_cinq_J_*.txt`) : confirmé, 98 et 50 parcelles occupées à cinq ans en graines 7 et 2026, rien en graine 42. Plantes strictement identiques à l'essai I : aucun arbre n'a
   faibli, donc le parasite n'a rien fait. Il mord bien un arbre affaibli (`parasite_morsure.txt` : réserves 0,292 contre 0,331 [26 semaines, 5 arbres, graine 42]) et jamais un sain : EX-45 ajoutée.
6. FAIT : mission 2 (ordre), six sprints, tableau ci-dessus. La vue Godot est le dernier tronçon de CHAQUE sprint. Golden re-figé dans les cinq premiers, à annoncer.
   Les carnets `sprint_eau_du_sol`, `sprint_racines_sous_terre`, `sprint_jardin_perenne` sont remplacés.
7. FAIT : critique (méthode `/conception` §2), section « Critique » ci-dessus ; aucun drapeau rouge, une question visible en jeu : DEC-33.
8. FAIT : récit d'une année, accord donné.
Page : Nico la lit sur son PC (dit le 2026-12-23), au format écran large ; pas depuis son téléphone. La mettre à jour aux moments prévus par `/epic`, donner le lien, et dire l'essentiel dans le message.
À reprendre dans les exigences : feuilles pourpres à deux causes (DEC-28), sortie des champignons décalée (DEC-30). Au code : `fields/ecofields/uptake.py` ne lit aucune température ; `fields/population/perception.py`
(`sample_carpophores`) sort tout la semaine qui suit une pluie.
