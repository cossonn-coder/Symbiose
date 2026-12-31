# Exigences — epic Sous-sol
Accordées par Nico le 2026-12-23. Format lu par `tools/verif/controle.py exigences`. Les bancs et données « à ajouter au pont » le sont par le sprint nommé.

### EX-1 — La même graine de monde donne deux fois le même jardin
- **Sert** : règle : golden
- **Sprint** : `sprint_sous_sol_commun`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : le snapshot complet de deux parties identiques
- **Où** : `step_week` → `snapshot`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 30 semaines
- **Seuil** : aucune différence
- **État** : passe

### EX-2 — Une semaine du jeu ne coûte pas plus de 20 % de plus qu'avant l'epic
- **Sert** : règle : budget de tick
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : temps processeur du serveur pour dix ans, rapporté à la même partie jouée sur le commit de départ de l'epic, les deux lancées ensemble
- **Où** : temps processeur du sous-processus du pont, automate éteint
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 520 semaines
- **Seuil** : moyenne des trois rapports ≤ 1,20 sur les dix ans, et ≤ 1,20 sur la seule dixième année
- **État** : échoue

### EX-3 — Deux graines de monde donnent deux terrains
- **Sert** : UC-9
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : relief, humus et profondeurs de chaque tuile, à l'ouverture
- **Où** : `fields` → `altitude` et `om_active` ; `world.tiles[].profil` (surface, milieu, fond), à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 0 semaine
- **Seuil** : `altitude` diffère sur au moins 6 tuiles sur 8 entre deux graines ; au moins 5 profils différents en tout
- **État** : passe

### EX-4 — La nature du dessus de chaque tuile ne change pas
- **Sert** : UC-9
- **Sprint** : `sprint_sous_sol_commun`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : le type de sol des huit tuiles
- **Où** : `world.tiles[].soil`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 0 semaine
- **Seuil** : le même que sur le commit de départ, pour les huit tuiles
- **État** : passe

### EX-5 — Le pommier planté au bord profite de la terre soignée de l'autre côté de l'allée
- **Sert** : UC-1
- **Sprint** : `sprint_sous_sol_commun`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : nourriture reçue par un pommier adulte à moins de 50 cm du bord, terre pauvre chez lui, avec et sans un bac de compost (40) partagé à parts égales entre les parcelles d'en face où il puise, puis arrosées (DEC-36)
- **Où** : `plants[].nourriture` (part reçue, N, P, K), à ajouter au pont par `sprint_sous_sol_commun` ; banc `allee`, à ajouter par `sprint_sous_sol_commun`
- **Monde** : banc `allee`
- **Graines** : 42, 7, 2026
- **Durée** : 30 semaines
- **Seuil** : part reçue du nutriment qui manque : au moins 5 % de plus avec l'apport ; aujourd'hui l'apport ne change rien
- **État** : passe

### EX-6 — Personne ne puise sous la maison, et un pot garde ses racines
- **Sert** : UC-1
- **Sprint** : `sprint_sous_sol_commun`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : plantes en pot et plantes le long du mur : nourriture reçue quand la terre voisine du pot est enrichie ; parcelles où puisent les plantes le long du mur
- **Où** : `plants[].nourriture` ; `plants[].parcelles` (parcelles du monde où la plante puise) et banc `allee`, à ajouter au pont par `sprint_sous_sol_commun`
- **Monde** : banc `allee`
- **Graines** : 42, 7
- **Durée** : 10 semaines
- **Seuil** : aucune différence pour la plante en pot (écart < 0,001) ; aucune parcelle sous la maison
- **État** : passe

### EX-7 — Une graine lève au pied d'un arbre
- **Sert** : UC-2
- **Sprint** : `sprint_sous_sol_commun`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : plantains levés sur 60 graines semées à moins de 1,5 m d'un pommier adulte, comparés à 60 graines en terre libre
- **Où** : `plants[]` nommées Plantain ; banc `pied_arbre`, à ajouter au pont par `sprint_sous_sol_commun`
- **Monde** : banc `pied_arbre`
- **Graines** : 42, 7, 2026
- **Durée** : 30 semaines
- **Seuil** : levées sous l'arbre ≥ 60 % des levées en terre libre ; aujourd'hui moins de 15 %
- **État** : passe

### EX-8 — Au pied de l'arbre, la jeune plante vit moins bien qu'en terre libre
- **Sert** : UC-2
- **Sprint** : `sprint_nourriture_racines`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : part des levées encore vivantes en octobre, sous l'arbre et en terre libre
- **Où** : même banc que la précédente, à ajouter au pont par `sprint_sous_sol_commun`
- **Monde** : banc `pied_arbre`
- **Graines** : 42, 7, 2026
- **Durée** : 30 semaines
- **Seuil** : survie sous l'arbre < survie en terre libre, et ≥ 25 %, pour chaque graine
- **État** : passe

### EX-9 — Sans pluie, le dessus sèche d'abord, puis le milieu, puis le fond
- **Sert** : UC-3
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : part de la réserve d'eau à chaque étage, moyenne des tuiles hors mare
- **Où** : `fields` → `eau_haut`, `eau_milieu`, `eau_fond` (1 = réserve pleine), à ajouter au pont par `sprint_trois_profondeurs` ; temps imposé : option `temps_impose` de `init`, à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 16 semaines, sans pluie des semaines 12 à 24 de l'année
- **Seuil** : haut sous 0,3 avant que le milieu passe sous 0,6 ; fond > 0,7 à la fin
- **État** : passe

### EX-10 — Les plantes à racines courtes flétrissent avant celles qui vont au fond
- **Sert** : UC-3
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : première semaine où la moitié du groupe est flétrie : achillée, fraisier, pissenlit d'un côté (DEC-58 : ni thym, plante de sécheresse, ni menthe et violette, posées à l'ombre), arbres et consoude de l'autre
- **Où** : `plants[].leaf_symptoms`, signe `secheresse` (celui que l'écran dessine), et `plants[].eau_recue` (0 à 1), à ajouter au pont par `sprint_trois_profondeurs` ; même temps imposé
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 16 semaines
- **Seuil** : les racines courtes au moins 2 semaines avant les arbres ; la consoude jamais avant les arbres
- **État** : passe

### EX-11 — Une plante flétrie se redresse la semaine qui suit une vraie pluie ou un arrosoir
- **Sert** : UC-3
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : signe `secheresse` des plantes herbacées assoiffées, avant et après une semaine de pluie imposée
- **Où** : `plants[].leaf_symptoms`, signe `secheresse` ; même temps imposé, puis pluie, à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 2 semaines après la fin du sec
- **Seuil** : au moins 80 % des herbacées flétries et vivantes ne le sont plus
- **État** : passe

### EX-12 — Un arrosoir remplit le dessus, et le reste descend
- **Sert** : UC-3
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau du haut et du milieu de la parcelle visée, avec et sans arrosage, sur terre sèche
- **Où** : `fields` → `eau_haut`, `eau_milieu`, à ajouter au pont par `sprint_trois_profondeurs` ; geste `arroser`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 0 semaine puis 1 semaine
- **Seuil** : haut ≥ 0,9 juste après ; milieu plus haut qu'avec la même terre non arrosée une semaine après
- **État** : passe

### EX-13 — Une tuile ordinaire ne reste pas gorgée
- **Sert** : UC-4
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : part des parcelles dont le haut est gorgé en juin, juillet et août, tuile de la mare exclue
- **Où** : `fields` → `eau_haut` > 1,2, à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 156 semaines, étés 2 et 3
- **Seuil** : ≤ 10 % des parcelles hors profils sur roche
- **État** : passe

### EX-14 — Le sable s'éclaircit d'abord, l'argile en dernier
- **Sert** : UC-4
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : nombre de semaines pour que le haut passe sous 0,7 de sa réserve, là où la terre s'éclaircit à l'écran, en moyenne sur la tuile, après quatre semaines de pluie imposée (DEC-38)
- **Où** : banc `deux_terres` (sable, terre, argile sur toute la profondeur), à ajouter au pont par `sprint_trois_profondeurs` ; `eau_haut`
- **Monde** : banc `deux_terres`
- **Graines** : 42, 7, 2026
- **Durée** : 12 semaines
- **Seuil** : sable ≤ terre ≤ argile, et argile au moins 1 semaine après le sable
- **État** : passe

### EX-15 — La terre mouillée se voit plus sombre, et s'éclaircit en séchant
- **Sert** : UC-4
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : image
- **Observer** : luminosité moyenne du sol nu, même lieu, juste après la pluie puis trois semaines sèches après, sans la couche de pluie et de brume (DEC-67)
- **Où** : `tools/capture_vm.sh`, tuile de terre, palier ×8, couche `Weather` masquée sur les deux images (`-x Weather`)
- **Monde** : full
- **Graines** : 42
- **Durée** : 4 semaines
- **Seuil** : sol mouillé au moins 10 % plus sombre
- **État** : passe

### EX-16 — Les rives ne sont plus à sec
- **Sert** : UC-4
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau du haut des deux rangs de parcelles côté rivière, comparée aux mêmes parcelles du même jardin ouvert sans l'effet de la rivière (DEC-37)
- **Où** : `fields` → `eau_haut` ; option `sans_riviere` de `init` (la rivière ne prend ni ne donne d'eau à ses bords, tout le reste est identique) ; les deux à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 7, 2026
- **Durée** : 104 semaines, moyenne de l'an 2
- **Seuil** : chaque rive garde ≥ 90 % de l'eau qu'elle a sans la rivière
- **État** : passe

### EX-17 — La mare, la sphaigne et le rossolis restent
- **Sert** : UC-4
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : présence de la mare, de la sphaigne et du rossolis
- **Où** : snapshot : cartes d'eau de surface ; `plants[]` nommées Sphaigne et Rossolis
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 104 semaines
- **Seuil** : mare présente ; au moins une sphaigne et un rossolis vivants, pour chaque graine
- **État** : passe

### EX-18 — La même plante gagne sur le sable quand il pleut, sur l'argile quand il fait sec
- **Sert** : UC-9
- **Sprint** : `sprint_trois_profondeurs`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : croissance et réserves de neuf plantains sur sable et neuf sur argile, printemps très pluvieux puis été sans pluie, à nourriture égale (les deux terres au plafond d'azote, DEC-40)
- **Où** : `plants[].bilan` (sucres gagnés dans la semaine), à ajouter au pont par `sprint_trois_profondeurs` ; temps imposé : option `temps_impose` de `init`, à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : banc `deux_terres`
- **Graines** : 42, 7, 2026
- **Durée** : 26 semaines
- **Seuil** : somme du printemps : sable ≥ 1,1 × argile ; somme de l'été : argile ≥ 1,1 × sable
- **État** : passe

### EX-19 — Une lignée à racines profondes tient mieux le sable sec, et pousse moins en terre arrosée
- **Sert** : UC-9
- **Sprint** : `sprint_nourriture_racines`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : survie et sucres gagnés de deux lignées de plantain, profondeur de racines basse et haute
- **Où** : gène `profondeur_racines` dans `plants[].genes` ; banc `lignees_racines`, à ajouter au pont par `sprint_nourriture_racines`
- **Monde** : banc `lignees_racines`
- **Graines** : 42, 7, 2026
- **Durée** : 26 semaines
- **Seuil** : été sec sur sable : la profonde a au moins autant de survivantes et plus de sucres ; été arrosé : la courte gagne au moins 5 % de plus
- **État** : passe

### EX-20 — Au printemps froid, les feuilles sont pourpres puis reverdissent ; en terre pauvre, elles le restent
- **Sert** : UC-6
- **Sprint** : `sprint_nourriture_racines`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : le signe « feuilles pourpres » de plantains en terre riche et en terre pauvre en phosphore
- **Où** : `plants[].leaf_symptoms`, signe `pourpre`, et banc `phosphore`, à ajouter au pont par `sprint_nourriture_racines`
- **Monde** : banc `phosphore`
- **Graines** : 42, 7, 2026
- **Durée** : de la semaine 1 à la semaine 20
- **Seuil** : terre riche : pourpre avant la semaine 8, plus aucun en semaine 20 ; terre pauvre : pourpre encore en semaine 20
- **État** : passe

### EX-21 — Bêcher ne touche que le dessus
- **Sert** : UC-5
- **Sprint** : `sprint_nourriture_racines`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau et azote du milieu et du fond de la parcelle bêchée, avant et juste après le geste
- **Où** : `fields` → `eau_milieu`, `eau_fond`, et `n_milieu`, `n_fond`, à ajouter au pont par `sprint_nourriture_racines` ; geste `becher`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 0 semaine
- **Seuil** : écart < 0,001
- **État** : passe

### EX-22 — Arrosée peu souvent mais beaucoup, une plante descend ses racines
- **Sert** : UC-3
- **Sprint** : `sprint_nourriture_racines`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : part des racines au milieu et au fond, pour deux carrés de plantain qui reçoivent la même eau : un gros arrosage toutes les quatre semaines, ou un petit chaque semaine
- **Où** : `plants[].racines_etages` (trois parts), à ajouter au pont par `sprint_nourriture_racines` ; banc `arrosages`, à ajouter par `sprint_nourriture_racines`
- **Monde** : banc `arrosages`
- **Graines** : 42, 7, 2026
- **Durée** : 20 semaines, à partir de mai, sans pluie
- **Seuil** : part du milieu et du fond au moins 5 % plus grande avec le gros arrosage rare
- **État** : passe

### EX-23 — Après la bêche, plus de champignons visibles sur la partie bêchée
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : champignons sortis sur la moitié bêchée et sur la moitié intacte d'une même tuile, le premier automne
- **Où** : snapshot → `carpophores`, avec le réseau de chacun
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 40 semaines, geste en mars
- **Seuil** : aucun champignon de l'humus sur la moitié bêchée ; au moins un sur la moitié intacte
- **État** : passe

### EX-24 — Là où vivent les champignons du bois, le parasite prend moins de place
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : réseau du parasite sur deux souches égales, l'une déjà occupée par les champignons du bois
- **Où** : `fields` → `reseau_parasite` et `reseau_bois` ; banc `souches`, à ajouter au pont par `sprint_reseaux_fongiques`
- **Monde** : banc `souches`
- **Graines** : 42, 7, 2026
- **Durée** : 104 semaines
- **Seuil** : sur la souche occupée, au plus la moitié de ce qu'il prend sur l'autre
- **État** : passe

### EX-25 — La bêche efface le réseau, qui revient depuis le bord intact
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : réseau des racines sur la moitié bêchée, rang par rang depuis le bord intact
- **Où** : `fields` → `reseau_racines`, à ajouter au pont par `sprint_reseaux_fongiques` ; geste `becher` en mars
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 40 semaines
- **Seuil** : moins de 0,1 juste après ; le rang du bord revient à la moitié du côté intact entre 12 et 36 semaines, et avant le troisième rang
- **État** : passe

### EX-26 — Bêcher montre des fils blancs, un instant
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : la motte retournée, là où le réseau vivait et là où il manque
- **Où** : écran de jeu, palier ×8
- **Monde** : full
- **Graines** : sans objet
- **Durée** : le temps du geste
- **Seuil** : Nico voit les fils blancs sans qu'on les lui montre, et n'en voit pas en terre déjà bêchée
- **État** : passe

### EX-27 — La grelinette laisse le réseau en place
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : réseau des racines avant et après le geste
- **Où** : `fields` → `reseau_racines`, à ajouter au pont par `sprint_reseaux_fongiques` ; avant lui, `mycelium` ; geste `grelinette`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 0 semaine
- **Seuil** : baisse < 5 %
- **État** : passe

### EX-28 — Après un an de moutarde, le réseau est bien plus faible qu'après le blé
- **Sert** : UC-6
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : réseau des racines au premier printemps, sous l'ancien carré de moutarde et sous l'ancien carré de blé
- **Où** : `fields` → `reseau_racines` ; banc `moutarde_ble`, à ajouter au pont par `sprint_reseaux_fongiques`
- **Monde** : banc `moutarde_ble`
- **Graines** : 42, 7, 2026
- **Durée** : 56 semaines
- **Seuil** : après moutarde ≤ la moitié d'après blé
- **État** : passe

### EX-29 — Le plantain rougit après la moutarde, faute de champignons
- **Sert** : UC-6
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : signe pourpre des plantains, semaines 4 à 26 de l'an 2, compté en plantains × semaines ; les sucres gagnés, pour information seulement (DEC-64)
- **Où** : `plants[].bilan`, `plants[].leaf_symptoms` ; même banc, à ajouter au pont par `sprint_reseaux_fongiques`
- **Monde** : banc `moutarde_ble`, dix-huit plantains par carré, trois rangs à un mètre ; le seuil ne vaut que pour ce semis
- **Graines** : 42, 7, 2026
- **Durée** : 78 semaines
- **Seuil** : au moins 100 plantains × semaines pourpres de plus après la moutarde qu'après le blé, sur chaque graine
- **État** : passe

### EX-30 — La moutarde semée en septembre garde l'azote de l'hiver
- **Sert** : UC-6
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : azote descendu au milieu et au fond à la fin de l'hiver, sous moutarde et sous terre nue
- **Où** : `fields` → `n_milieu`, `n_fond` ; même banc, variante couvert, à ajouter au pont par `sprint_reseaux_fongiques`
- **Monde** : banc `moutarde_ble`
- **Graines** : 42, 7, 2026
- **Durée** : de la semaine 24 à la semaine 52
- **Seuil** : au moins 20 % d'azote en moins au milieu sous la moutarde
- **État** : passe

### EX-31 — Les champignons ne sortent pas tous la même semaine
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : semaines de sortie des champignons visibles, par réseau et par tuile
- **Où** : snapshot → `carpophores`, avec le réseau de chacun, à ajouter au pont par `sprint_reseaux_fongiques`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 104 semaines
- **Seuil** : sur les semaines d'automne où il en sort : au plus la moitié des tuiles sortent la même semaine, et deux réseaux n'ont pas le même calendrier
- **État** : passe

### EX-32 — Le parasite tient là où la forêt borde le jardin, sans tuer un arbre sain
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : réseau du parasite et arbres morts
- **Où** : `fields` → `reseau_parasite`, à ajouter au pont par `sprint_reseaux_fongiques` ; `plants[].cause_bilan`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 520 semaines
- **Seuil** : graines 7 et 2026, bordées de forêt : plus de 0,05 sur au moins une parcelle après dix ans ; graine 42, sans forêt : il peut disparaître ; dans les trois, aucun arbre jugé sain le mois d'avant ne meurt du parasite
- **État** : passe

### EX-33 — Les vivaces posées à l'ouverture sont encore là dix ans après, sans jardinier
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : espèces vivaces posées à l'ouverture encore présentes, les plantes au bilan positif en plein été de l'an 1 étant dites bien placées
- **Où** : `plants[]`, automate éteint ; `plants[].cycle` (vivace ou non), à ajouter au pont par `sprint_releve_vivaces`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 520 semaines
- **Seuil** : au moins cinq espèces posées sur six, quel que soit leur nombre, pour chaque graine
- **État** : passe

### EX-34 — Des jeunes poussent parmi les vieilles
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : âge des pieds des vivaces basses posées à l'ouverture : cycle vivace, strate sol, basse ou moyenne à l'ouverture ; une espèce disparue compte comme sans jeune
- **Où** : `plants[].age_years`, `plants[].strate` ; `plants[].cycle` (vivace ou non), à ajouter au pont par `sprint_releve_vivaces`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 520 semaines
- **Seuil** : au moins la moitié des espèces posées, quel que soit leur nombre, ont un pied de moins de 3 ans, pour chaque graine
- **État** : passe

### EX-35 — Aucune espèce ne prend tout
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : nombre de pieds de chaque espèce, à la fin de chaque année
- **Où** : `plants[]`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 520 semaines, dix relevés
- **Seuil** : au plus 100 pieds par espèce, et au plus le tiers des plantes du jardin, à la fin de chacune des dix années, pour chaque graine
- **État** : passe

### EX-36 — Une touffe qui court ressort de l'autre côté de l'allée, sauf si la bêche l'a coupée
- **Sert** : UC-1
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : pieds de bambou, ortie, menthe ou framboisier sur la tuile voisine de leur mère
- **Où** : banc `touffes_allee`, à ajouter au pont par `sprint_releve_vivaces` ; geste `becher` au bord
- **Monde** : banc `touffes_allee`
- **Graines** : 42, 7, 2026
- **Durée** : 260 semaines
- **Seuil** : au moins une traversée sans bêche ; aucune quand le bord est bêché chaque printemps
- **État** : passe

### EX-37 — La chenille va à l'ortie, la limace laisse le thym
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : feuillage perdu par l'ortie, le thym et la lavande, avec les mêmes ravageurs
- **Où** : `plants[].feuillage_bilan` ; banc `menu_ravageurs`, à ajouter au pont par `sprint_releve_vivaces`
- **Monde** : banc `menu_ravageurs`
- **Graines** : 42, 7, 2026
- **Durée** : 26 semaines
- **Seuil** : la chenille prend au moins 4 fois plus à l'ortie qu'au thym ; la limace au moins 3 fois plus à la laitue ou au basilic qu'au thym
- **État** : passe

### EX-38 — Après un gel de printemps, les vivaces repartent de leur souche
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : fraisiers, menthes et bambous vivants avant une semaine de gel tardif imposée en début de printemps, puis huit semaines après ; feuillage juste après le gel
- **Où** : `plants[]`, `plants[].feuillage_bilan` ; temps imposé : option `temps_impose` de `init`, à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 8 semaines après le gel
- **Seuil** : feuillage perdu d'au moins la moitié juste après ; au moins 90 % des pieds vivants huit semaines après
- **État** : passe

### EX-39 — Un pied de fraisier paillé garde plus de feuilles qu'un pied nu après le même gel
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : feuillage de deux fraisiers voisins, l'un paillé, la semaine du gel
- **Où** : `plants[].feuillage_bilan` ; geste `pailler` ; même temps imposé, à ajouter au pont par `sprint_trois_profondeurs`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 1 semaine
- **Seuil** : le pied paillé garde au moins 10 points de feuillage de plus
- **État** : passe

### EX-40 — Thym, lavande, armoise, menthe, consoude, violette et fraisier ont trois pieds à l'ouverture
- **Sert** : UC-7
- **Sprint** : `sprint_releve_vivaces`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : nombre de pieds vivants de ces sept espèces au premier affichage
- **Où** : `plants[]`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 0 semaine
- **Seuil** : au moins trois pieds de chacune, pour chaque graine
- **État** : passe

### EX-41 — Le carnet note la première soif, le premier pourpre, le premier réseau cassé, puis les explique une fois compris
- **Sert** : UC-3, UC-5, UC-6
- **Sprint** : `sprint_lire_sous_terre`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les entrées du carnet après chacun de ces événements, avant et après le palier de maîtrise
- **Où** : `carnet`
- **Monde** : full
- **Graines** : 42
- **Durée** : 52 semaines (DEC-61 : le pourpre se voit nettement à partir de la 43e)
- **Seuil** : une entrée descriptive par événement ; au palier, l'entrée dit la cause
- **État** : passe

### EX-42 — L'encyclopédie raconte les réseaux, les profondeurs et les racines de chaque plante
- **Sert** : UC-8
- **Sprint** : `sprint_lire_sous_terre`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : les fiches des quatre réseaux et la phrase « racines » des fiches de plantes
- **Où** : `encyclopedie`
- **Monde** : full
- **Graines** : 42
- **Durée** : 0 semaine
- **Seuil** : quatre fiches de réseau ; une phrase sur les racines pour chaque espèce du catalogue
- **État** : passe

### EX-43 — Le trou creusé montre la terre, ses étages, l'eau, les racines et les fils, sans chiffre
- **Sert** : UC-8
- **Sprint** : `sprint_lire_sous_terre`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : la vue dans le trou, sur une tuile de sable, une d'argile et une terre mince sur roche
- **Où** : écran de jeu, palier ×16
- **Monde** : full
- **Graines** : sans objet
- **Durée** : le temps du geste
- **Seuil** : Nico dit sans aide laquelle est sèche, laquelle a un fond de roche, et où sont les racines
- **État** : passe

### EX-44 — La soif et le sol se lisent à l'œil pendant un été sec
- **Sert** : UC-3, UC-4, UC-9
- **Sprint** : `sprint_lire_sous_terre`
- **Genre** : nouveauté
- **Preuve** : Nico
- **Observer** : la couleur de la terre et le port des plantes, semaine après semaine
- **Où** : écran de jeu, paliers ×2, ×4 et ×8 (DEC-68)
- **Monde** : full
- **Graines** : sans objet
- **Durée** : 12 semaines d'été sec
- **Seuil** : Nico dit sans info-bulle quelle plante a soif et quelle terre garde l'eau
- **État** : échoue

### EX-45 — Le parasite gêne un arbre affaibli, et laisse un arbre sain tranquille
- **Sert** : UC-5
- **Sprint** : `sprint_reseaux_fongiques`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : réserves de quatre pommiers du même âge : sain ou affaibli, avec ou sans parasite sous les racines
- **Où** : `plants[].reserves` ; `fields` → `reseau_parasite` ; banc `souches`, variante arbres, à ajouter au pont par `sprint_reseaux_fongiques`
- **Monde** : banc `souches`
- **Graines** : 42, 7, 2026
- **Durée** : 26 semaines
- **Seuil** : affaibli : au moins 5 % de réserves en moins avec le parasite ; sain : écart < 0,001
- **État** : passe

### EX-46 — Une canicule vide la terre plus vite qu'un beau temps ordinaire
- **Sert** : UC-3
- **Sprint** : `sprint_air_qui_seche`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau du haut, moyenne des tuiles hors mare, dans deux parties jumelles : pluie imposée les semaines 12 et 13, puis canicule dans l'une et beau temps dans l'autre les semaines 14 et 15 ; eau perdue de la semaine 13 à la semaine 15 ; une troisième partie jumelle en temps `sec` sert de témoin (la canicule garde la petite pluie de fond, elle vide donc moins qu'un temps sans une goutte)
- **Où** : `fields` → `eau_haut` ; option `temps_impose` de `init`, genres `canicule` et `beau` à ajouter au pont par `sprint_air_qui_seche`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 6 semaines
- **Seuil** : eau perdue sous la canicule ≥ 1,10 fois celle du beau temps, et moins que celle du temps `sec`, pour chaque graine
- **État** : passe

### EX-47 — À l'abri du vent, la terre garde son eau plus longtemps
- **Sert** : UC-3
- **Sprint** : `sprint_air_qui_seche`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau du haut des parcelles abritées (vent local sous la moitié du plus fort du jardin, tuiles hors mare), après pluie imposée les semaines 12 et 13 puis grand vent les semaines 14 et 15, comparée aux mêmes parcelles du même jardin ouvert sans abri
- **Où** : `fields` → `eau_haut` et `vent` ; `temps_impose`, genre `vent` ; option `sans_abri` de `init` (pour ce qui est de sécher, le vent vaut partout celui qui souffle en terrain découvert, comme si rien ne l'arrêtait ; tout le reste est identique) ; les deux à ajouter au pont par `sprint_air_qui_seche`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 6 semaines
- **Seuil** : en semaine 15, l'eau restante à l'abri ≥ 1,10 fois la même sans abri, pour chaque graine
- **État** : passe

### EX-48 — Sur l'argile ordinaire, les plantes n'étouffent plus
- **Sert** : UC-4
- **Sprint** : `sprint_air_qui_seche`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : part des plantes vivantes des tuiles d'argile, tuile de la mare exclue, qui portent le signe `asphyxie`, relevée chaque semaine
- **Où** : `plants[].leaf_symptoms`, signe `asphyxie` ; `world.tiles[].soil`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 156 semaines, ans 2 et 3
- **Seuil** : ≤ 10 % en moyenne sur les deux ans toutes tuiles d'argile ensemble, et ≤ 20 % sur chacune d'elles, pour chaque graine
- **État** : passe

### EX-49 — L'argile punit encore une très longue pluie, le sable non
- **Sert** : UC-9
- **Sprint** : `sprint_air_qui_seche`
- **Genre** : non-régression
- **Preuve** : machine
- **Observer** : part des plantes vivantes qui portent le signe `asphyxie`, sur les tuiles d'argile et sur les tuiles de sable, tuile de la mare exclue, après pluie imposée des semaines 11 à 26
- **Où** : `plants[].leaf_symptoms`, signe `asphyxie` ; `temps_impose`, genre `pluie`
- **Monde** : full
- **Graines** : 42, 7, 2026
- **Durée** : 16 semaines
- **Seuil** : en semaine 26, argile ≥ 10 %, et sur le sable une plante au plus, pour chaque graine
- **État** : passe

### EX-50 — Drainer rend l'air à une terre gorgée
- **Sert** : UC-4
- **Sprint** : `sprint_air_qui_seche`
- **Genre** : nouveauté
- **Preuve** : machine
- **Observer** : eau du haut d'une parcelle d'argile gorgée (au-dessus de 1,05 après six semaines de pluie imposée, sans flaque), juste après le geste, et une semaine plus tard contre la même parcelle non drainée
- **Où** : geste `drainer` ; `fields` → `eau_haut` ; `temps_impose`, genres `pluie` puis `beau`
- **Monde** : full
- **Graines** : 42, 7
- **Durée** : 8 semaines
- **Seuil** : juste après : entre 0,90 et 1,00 (l'eau en trop s'en va, la réserve reste) ; une semaine après : au moins 0,05 plus basse que sans le geste
- **État** : passe
