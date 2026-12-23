# Verdicts, ligne de base, 2026-12-23, deuxième passe
Commit testé : `01847f24` (aucun sprint codé). Mode : ligne de base. Tests repris : EX-16, 17, 27, 33, 34, 35, dont le texte a changé avec l'accord de Nico (DEC-34, DEC-35). Contrôles : exigences et imports conformes.

| Exigence | Genre | Verdict | Mesure | Graines |
|---|---|---|---|---|
| EX-1 — La même graine de monde donne deux fois le même jardin | non-régression | passe | 42 → aucune différence sur 30 semaines ; 7 → aucune différence sur 30 semaines | 42, 7 |
| EX-2 — Une semaine du jeu ne coûte pas plus de 20 % de plus qu'avant l'epic | non-régression | passe | rapport moyen 0.99 sur dix ans, 1.00 sur la dixième année [n=3 graines ; par graine 0.99, 0.99, 0.99] ; 707 s de processeur pour dix ans | 42, 7, 2026 |
| EX-3 — Deux graines de monde donnent deux terrains | nouveauté | échoue | tuiles au relief différent : 42/7 → 0 sur 8, 42/2026 → 0 sur 8, 7/2026 → 0 sur 8 ; `profil` absent du pont | 42, 7, 2026 |
| EX-4 — La nature du dessus de chaque tuile ne change pas | non-régression | passe | les huit tuiles comme au départ | 42, 7, 2026 |
| EX-5 — Le pommier planté au bord profite de la terre soignée de l'autre côté de l'allée | nouveauté | non observable | banc `allee` absent du pont | 42, 7, 2026 |
| EX-6 — Personne ne puise sous la maison, et un pot garde ses racines | non-régression | non observable | banc `allee` absent du pont | 42, 7 |
| EX-7 — Une graine lève au pied d'un arbre | nouveauté | non observable | banc `pied_arbre` absent du pont | 42, 7, 2026 |
| EX-8 — Au pied de l'arbre, la jeune plante vit moins bien qu'en terre libre | nouveauté | non observable | banc `pied_arbre` absent du pont | 42, 7, 2026 |
| EX-9 — Sans pluie, le dessus sèche d'abord, puis le milieu, puis le fond | nouveauté | non observable | champ absent du pont : eau_haut, eau_milieu, eau_fond | 42, 7, 2026 |
| EX-10 — Les plantes à racines courtes flétrissent avant celles qui vont au fond | nouveauté | non observable | champ absent du pont : eau_haut, eau_milieu, eau_fond | 42, 7, 2026 |
| EX-11 — Une plante flétrie se redresse la semaine qui suit une vraie pluie ou un arrosoir | nouveauté | non observable | champ absent du pont : eau_haut, eau_milieu, eau_fond | 42, 7, 2026 |
| EX-12 — Un arrosoir remplit le dessus, et le reste descend | nouveauté | non observable | champ absent du pont : eau_haut, eau_milieu, eau_fond | 42, 7, 2026 |
| EX-13 — Une tuile ordinaire ne reste pas gorgée | nouveauté | non observable | champ absent du pont : eau_haut ; aujourd'hui, sur `humidite` : parcelles gorgées en été, ans 2 et 3 : 42 → 76%, 7 → 44%, 2026 → 61% | 42, 7, 2026 |
| EX-14 — Le sable s'éclaircit d'abord, l'argile en dernier | nouveauté | non observable | banc `deux_terres` absent du pont | 42, 7, 2026 |
| EX-15 — La terre mouillée se voit plus sombre, et s'éclaircit en séchant | nouveauté | à juger sur image |  |  |
| EX-16 — Les rives ne sont plus à sec | nouveauté | non observable | champ absent du pont : eau_haut ; aujourd'hui, sur `humidite` : rive / reste de la tuile : 2026 NE → 1%, 7 SE → 2%, 2026 N → 2%, 2026 NO → 2%, 7 O → 2%, 7 NO → 4%, 7 S → 4%, 7 SO → 5% | 7, 2026 |
| EX-17 — La mare, la sphaigne et le rossolis restent | nouveauté | échoue | 42 → mare de 9 parcelles, Sphaigne 0 (disparue après 7 semaines), Rossolis 0 (disparue après 14 semaines) ; 7 → mare de 7 parcelles, Sphaigne 0 (disparue après 8 semaines), Rossolis 0 (disparue après 20 semaines) ; 2026 → mare de 5 parcelles, Sphaigne 0 (disparue après 8 semaines), Rossolis 0 (disparue après 23 semaines) | 42, 7, 2026 |
| EX-18 — La même plante gagne sur le sable quand il pleut, sur l'argile quand il fait sec | nouveauté | non observable | banc `deux_terres` absent du pont | 42, 7, 2026 |
| EX-19 — Une lignée à racines profondes tient mieux le sable sec, et pousse moins en terre arrosée | nouveauté | non observable | banc `lignees_racines` absent du pont | 42, 7, 2026 |
| EX-20 — Au printemps froid, les feuilles sont pourpres puis reverdissent ; en terre pauvre, elles le restent | nouveauté | non observable | banc `phosphore` absent du pont | 42, 7, 2026 |
| EX-21 — Bêcher ne touche que le dessus | nouveauté | non observable | champ absent du pont : eau_milieu, eau_fond, n_milieu, n_fond | 42, 7 |
| EX-22 — Arrosée peu souvent mais beaucoup, une plante descend ses racines | nouveauté | non observable | banc `arrosages` absent du pont | 42, 7, 2026 |
| EX-23 — Après la bêche, plus de champignons visibles sur la partie bêchée | nouveauté | échoue | champignons-semaines d'automne : 42 N → 4 sur la moitié bêchée (4 sans bêcher), 0 sur l'intacte (0) ; 7 E → 1 sur la moitié bêchée (1 sans bêcher), 0 sur l'intacte (0) ; 2026 O → 5 sur la moitié bêchée (6 sans bêcher), 0 sur l'intacte (0) | 42, 7, 2026 |
| EX-24 — Là où vivent les champignons du bois, le parasite prend moins de place | nouveauté | non observable | banc `souches` absent du pont | 42, 7, 2026 |
| EX-25 — La bêche efface le réseau, qui revient depuis le bord intact | nouveauté | non observable | champ absent du pont : reseau_racines ; aujourd'hui, sur `mycelium` : 42 NE → 0.05 avant, au plus 0.31 juste après, retour à la moitié du côté intact : rang 1 semaine 3, rang 3 semaine 6 ; 7 NE → 0.03 avant, au plus 0.00 juste après, retour à la moitié du côté intact : rang 1 semaine 6, rang 3 semaine 7 ; 2026 NE → 0.03 avant, au plus 0.00 juste après, retour à la moitié du côté intact : rang 1 semaine 8, rang 3 semaine 9 | 42, 7, 2026 |
| EX-26 — Bêcher montre des fils blancs, un instant | nouveauté | à jouer par Nico |  |  |
| EX-27 — La grelinette laisse le réseau en place | non-régression | passe | baisse de `mycelium` : 42 → 0.0% (de 0.22), 7 → 0.0% (de 0.27) | 42, 7 |
| EX-28 — Après un an de moutarde, le réseau est bien plus faible qu'après le blé | nouveauté | non observable | banc `moutarde_ble` absent du pont | 42, 7, 2026 |
| EX-29 — Le plantain démarre moins bien après la moutarde | nouveauté | non observable | banc `moutarde_ble` absent du pont | 42, 7, 2026 |
| EX-30 — La moutarde semée en septembre garde l'azote de l'hiver | nouveauté | non observable | banc `moutarde_ble_couvert` absent du pont | 42, 7, 2026 |
| EX-31 — Les champignons ne sortent pas tous la même semaine | nouveauté | échoue | 42 → 5 semaines de sortie, au plus 6 tuiles sur 8 la même semaine, réseaux vus : b, h, r, 2 calendriers ; 7 → 3 semaines de sortie, au plus 5 tuiles sur 8 la même semaine, réseaux vus : b, h, r, 3 calendriers ; 2026 → 4 semaines de sortie, au plus 6 tuiles sur 8 la même semaine, réseaux vus : b, h, r, 2 calendriers | 42, 7, 2026 |
| EX-32 — Le parasite tient là où la forêt borde le jardin, sans tuer un arbre sain | nouveauté | non observable | champ absent du pont : reseau_parasite | 42, 7, 2026 |
| EX-33 — Les vivaces posées à l'ouverture sont encore là dix ans après, sans jardinier | nouveauté | non observable | clé absente de plants[] : cycle ; aujourd'hui, vivaces d'après l'encyclopédie : 42 → 19 espèces sur 36, 7 → 16 espèces sur 36, 2026 → 17 espèces sur 36 ; disparues partout : Achillée millefeuille, Ail, Armoise, Consoude, Fraisier, Framboisier, Lavande, Lierre, Menthe, Molène, Rossolis, Sphaigne, Thym, Violette odorante | 42, 7, 2026 |
| EX-34 — Des jeunes poussent parmi les vieilles | nouveauté | non observable | clé absente de plants[] : cycle ; aujourd'hui, vivaces d'après l'encyclopédie : vivaces basses posées qui ont un pied de moins de 3 ans : 42 → 6 sur 18, dont 12 disparues et 0 sans jeune ; 7 → 5 sur 18, dont 12 disparues et 1 sans jeune ; 2026 → 6 sur 18, dont 12 disparues et 0 sans jeune | 42, 7, 2026 |
| EX-35 — Aucune espèce ne prend tout | nouveauté | échoue | 42 → au plus 119 pieds (Trèfle, an 3) et 39% du jardin (Trèfle, an 3), années hors seuil : 1, 3 (fin d'année du calendrier : 1, 3, 7, 9) ; 7 → au plus 67 pieds (Minette, an 8) et 35% du jardin (Minette, an 8), années hors seuil : 1, 8 (fin d'année du calendrier : 8) ; 2026 → au plus 104 pieds (Trèfle, an 1) et 49% du jardin (Trèfle, an 1), années hors seuil : 1, 2 (fin d'année du calendrier : 1, 2) | 42, 7, 2026 |
| EX-36 — Une touffe qui court ressort de l'autre côté de l'allée, sauf si la bêche l'a coupée | nouveauté | non observable | banc `touffes_allee` absent du pont | 42, 7, 2026 |
| EX-37 — La chenille va à l'ortie, la limace laisse le thym | nouveauté | non observable | banc `menu_ravageurs` absent du pont | 42, 7, 2026 |
| EX-38 — Après un gel de printemps, les vivaces repartent de leur souche | nouveauté | non observable | `temps_impose` absent du pont ou sans effet : Pluie prolongée en semaine 3, imposé gel | 42, 7, 2026 |
| EX-39 — Un pied de fraisier paillé garde plus de feuilles qu'un pied nu après le même gel | nouveauté | non observable | `temps_impose` absent du pont ou sans effet : Pluie prolongée en semaine 3, imposé gel | 42, 7, 2026 |
| EX-40 — Thym, lavande, armoise, menthe, consoude, violette et fraisier ont trois pieds à l'ouverture | nouveauté | échoue | sous trois pieds : 42 → Thym 1, Lavande 1, Armoise 1, Menthe 1, Consoude 1, Violette odorante 1, Fraisier 1 ; 7 → Thym 1, Lavande 1, Armoise 1, Menthe 1, Consoude 1, Violette odorante 1, Fraisier 1 ; 2026 → Thym 1, Lavande 1, Armoise 1, Menthe 1, Consoude 1, Violette odorante 1, Fraisier 1 | 42, 7, 2026 |
| EX-41 — Le carnet note la première soif, le premier pourpre, le premier réseau cassé, puis les explique une fois compris | nouveauté | échoue | arrivés dans la partie : soif, réseau cassé ; décrits : soif ; expliqués au palier : soif | 42 |
| EX-42 — L'encyclopédie raconte les réseaux, les profondeurs et les racines de chaque plante | nouveauté | échoue | 0 fiches de réseau ; 37 plantes sur 53 sans phrase sur leurs racines | 42 |
| EX-43 — Le trou creusé montre la terre, ses étages, l'eau, les racines et les fils, sans chiffre | nouveauté | à jouer par Nico |  |  |
| EX-44 — La soif et le sol se lisent à l'œil pendant un été sec | nouveauté | à jouer par Nico |  |  |
| EX-45 — Le parasite gêne un arbre affaibli, et laisse un arbre sain tranquille | nouveauté | non observable | banc `souches_arbres` absent du pont | 42, 7, 2026 |

- À reprendre : EX-6 (non-régression) : non observable, attendu passe

## Verdict sur image
- **EX-15** : échoue, inchangé. Sol mouillé 6 % plus clair [une paire d'images, graine 42, sous un voile de pluie]. `verif/images/ex15_base_apres_pluie.png`, `verif/images/ex15_base_trois_semaines_apres.png`.

## Lecture
- **EX-6**, seule alerte, connue : non-régression que le jeu actuel ne permet pas de mesurer (ni banc `allee`, ni `parcelles`). Elle se jugera au premier sprint.
- **EX-33, EX-34** : les nombres ci-dessus viennent d'une liste tirée de l'encyclopédie. Avec la liste du moteur : 21, 18 et 19 vivaces sur 36 ; un jeune pied chez 8, 7 et 8 vivaces basses sur 19 [dix ans, graines 42 / 7 / 2026].
  `plants[].cycle` vaudra « vivace », « annuelle » ou « bisannuelle » (`sprint_releve_vivaces`, tronçon 05).
- **EX-35** : la fin d'année est prise toutes les 52 semaines depuis l'ouverture, comme « dix relevés » dans l'exigence.

## Conclusion
**Conforme** à une ligne de base.
