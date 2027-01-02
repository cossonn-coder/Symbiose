#!/usr/bin/env bash
# SYMBIOSE — tools/capture_vm.sh (sprint JARDIN VIVANT, T0 — banc de capture VM)
#
# Lance le jeu Godot SUR LA VM SANS ÉCRAN (Xvfb + rendu logiciel llvmpipe) et
# écrit N images PNG via le Movie Maker de Godot. Ce sont les « yeux » de
# l'agent : il ouvre les PNG avec l'outil Read AVANT le F5 de Nico.
# Pas un livrable joueur ; le F5 de Nico n'est pas touché (mode capture inactif
# sans argument, cf. world/WorldView.Capture.cs).
#
# USAGE (depuis n'importe où) :
#   tools/capture_vm.sh [-o DOSSIER] [-b BANC] [-z ZOOM] [-c X,Y] [-n FRAMES] [-f FPS] [--no-build]
#     -o  dossier de sortie            (défaut /tmp/capture_symbiose, VIDÉ avant)
#     -b  monde/banc à monter          (défaut smoke ; full, propre, ou un banc
#                                       du registre Python BANCS)
#     -z  palier de zoom               (0.5 1 2 4 8 16 32 ; défaut = cadrage)
#     -c  point visé en cm monde X,Y   (défaut = centre du monde 1000,1000)
#     -s  souris en px écran X,Y       (survol : losange de plot, étiquette)
#     -g  slot de geste armé 0..9      (losange qui « respire »)
#     -v  vent imposé FORCE[,DIR_RAD]  (0 = calme ; DIR = d'où il vient) — T3
#     -m  météo imposée KIND[,INT[,DUREE_S]] (Canicule, « Pluie prolongée », Orage… ;
#                                       après DUREE_S s de jeu → météo du snapshot) — T4
#     -w  semaines de warmup           (défaut 12) — T4
#     --temps S:GENRE[,…]  temps imposé au MOTEUR ces semaines affichées de l'année, tous les ans
#                          (sec pluie gel beau canicule vent ; ex. --temps 1:gel) — RELÈVE DES VIVACES ⑥
#     --vieillir-graines ANS  la réserve de graines a cet âge à l'ouverture ; le signe des vieilles graines se
#                          voit au catalogue (ex. -w 0 --vieillir-graines 5 -E planter -n 55) — OUTILS, LES LIMITES ④
#     -d  défilé « jardin vivant » (F12) : 7 situations × 10 s de jeu — T5
#     -S  seed du monde                (défaut 42 ; 12345 = collapse d'effondrement) — T5
#     -r  orientation D35 0..3         (quarts de tour de vue) — D106 T2
#     -x  couches masquées N1,N2       (noms de nœuds, cf. perf_vm.sh) — D106 T2
#     -T  n semaines en TURBO après le montage (semaine paresseuse) — D106 T4
#     -p  saut caméra X,Y (cm monde) à la fin des semaines turbo — D106 T4
#     -l  planche des paliers ×0,5→×32 (touche L), SEC s de jeu par palier, sur la
#         plante la plus proche de -c ; copie la dernière image de chaque palier en
#         DOSSIER/planche_xN.png (prévoir -n ≥ 7×SEC×FPS + amorçage) — D106 T7
#     -a  aide clavier F1 affichée (mode Aide) — PLANTE ASSEMBLÉE ③
#     -P  debug palier3 au montage (info-bulle apprise) — PLANTE ASSEMBLÉE ⑦
#     -t  info-bulle en affichage technique (Maj+F3) — PLANTE ASSEMBLÉE ⑦
#     -D  F10 ×2 (reconstruction forcée du décor) après SEC s de jeu — FLUIDITÉ PC ②
#     -B  banc décor F10 ON dès le montage (4 motifs côte à côte) — FLUIDITÉ PC ③
#     -k  planche du kit d'éléments (touffes, fleurons) — PLANTE ASSEMBLÉE ④
#     -J  écran de chargement au montage (premières images) — HOUPPIER ④
#     -G  planche de l'atlas de gerbes (bois + feuilles, 4 paliers) — HOUPPIER ④
#     -Y  ESPECE : banc de la clé stable, coupe une branche d'un pied de cette espèce, verdict
#         `[CleStable]` dans godot.log — HOUPPIER ④ (prévoir -n ≥ 120)
#     -F  palette SNES (F11) allumée au montage — CASSÉ À L'ÉCRAN ① (banc mesure_da)
#     -O  ombres portées coupées (touche O) — CASSÉ À L'ÉCRAN ① (masque des sprites)
#     -H  maison + lisière transparentes (touche H) au montage — CASSÉ À L'ÉCRAN ②
#     --arbres  arbres pâlis (touche Maj+H) au montage — D208
#     -6  heatmap F6 ouverte au montage (1er champ du cycle) — CASSÉ À L'ÉCRAN ②
#     --f6 CHAMP  la même, sur ce champ ; `racines` suit la plante sous -s — SOUS-SOL COMMUN ⑥
#     -j  angle horaire du soleil imposé en degrés (−90 matin, 0 midi, 90 soir) ;
#         le journal donne l'angle ÉCRAN pour mesure_da.py --soleil — CASSÉ À L'ÉCRAN ③
#     -L  palette indexée coupée (F11) : la capture « avant » de ③
#     -K  planche de la faune (icônes ×2→×16, fond uni ; mesure_da --pas 1) — ⑤
#     -C  cueillette : clic « manger » sur chaque fruit du port le plus proche de -c,
#         verdict `[Cueillette]` dans godot.log — FORMES DES PLANTES ④
#     -A  OUTIL[,OUTIL] : achète ces outils à l'Atelier ; palette relevée avant et après au journal
#         `[AccesGestes]`, menu du clic droit ouvert à l'image — ACCÈS AUX GESTES ④ (-n ≥ 240)
#     -Q  1|VERBE : tiroir des gestes ouvert au montage ; avec un VERBE, ce geste est choisi dans le
#         tiroir après 4 s (journal `[Tiroir]`) — PALETTE & TIROIR ① (-n ≥ 60 avec un verbe)
#     -M  D118 (c) : compte le bois dessiné DEVANT la maison que le clic voit comme plante
#         (journal `[ClicMur]`, lecture seule) — PALETTE & TIROIR ③ (-n ≥ 60)
#     -I  planche des icônes de gestes (×4, silhouette ×4, ×2 ; un bloc par famille, ordre au
#         journal `[PlancheIcones]`) — ICÔNES & CURSEUR ①
#     -W  planche des animations du curseur-geste (repos + images, ×4 et ×2, point chaud marqué
#         en rouge ; ordre au journal `[PlancheAnimations]`) — ICÔNES & CURSEUR ④
#     -E  VERBE[@X,Y] : arme VERBE à 4 s et 1er clic au point MONDE X,Y (cm) ; la souris revient
#         sur -s (objet en main). `-E recolter` : clics fruit mûr / collet / fruit vert, journal
#         `[ObjetEnMain]` — GESTES LISIBLES ④ (banc objet_en_main)
#     -R  mode testeur : 4 s après le montage, le plan de test du banc (registre Python
#         BANC_PLAN_TEST) est joué geste par geste comme des clics ; journal `[Testeur]`,
#         onglet Automate ouvert à la fin — GESTES LISIBLES ⑤ (-n ≥ 30 + 40 par geste à 10 i/s)
#     -U  ouvert|ferme : jardinier automate branché au montage (touche A ; « ferme » = onglet
#         refermé, il joue quand même) — ses gestes sont joués au point visé — GESTES LISIBLES ⑤
#     -Z  encyclo:CLÉ | magazine:CLÉ : 2 s après le montage, la consultation s'ouvre sur cette
#         fiche et ses portraits (avec -P : niveau 3) — PRÉCUISSON SPLATS ⑦ (-n ≥ 40 à 10 i/s)
#         RETOURS F5 SPLATS ⑥ : `encyclo:CLÉ:suivante` (+ flèche → à 4 s, -n ≥ 60) ;
#         `ciel` (planche des 6 états de l'encart ciel) ; `semis` (onglet Semis intérieur) ;
#         `semis:X,Y` (repiquage du 1er godet vivant au point MONDE X,Y, journal `[Semis]`, -n ≥ 100)
#     -e  SEC : imprime le rapport C (touche C) dans godot.log après SEC s de jeu, entre
#         `[RapportC]` et `[/RapportC]` — RAPPORT PERF ② (rendu par palier, familles)
#     -y  SEC:Z1,Z2,… : parcours de paliers au même centre (ex. 20:4,8,16,32,1), SEC s chacun, puis
#         rapport C dans godot.log (`[RapportC]`) et sortie ; SANS Movie Maker (temps réel, durées
#         murales) — RETOURS F5 SPLATS ① (précuisson par palier × famille, latence d'arrivée)
#     -V  FAMILLE : planche ancien ↔ splats ×1→×32, même cadrage (-b/-c), splats allumés puis
#         éteints, composés dans Godot en DOSSIER/FAMILLE_xN.png (6 PNG) — RAPPORT PERF ③.
#         Sans Movie Maker (temps réel, attente de la file de cuisson) ; le jeu quitte seul.
#     -N  Z:SEC[:CMS] : BANC DE PAN à palier Z, la caméra traverse le jardin (axe x du monde, centré
#         sur -c) à CMS cm/s (défaut 150) pendant SEC s après le repos du montage ; distribution +
#         à-coups dans godot.log (`[BancPan] DEBUT/FIN`), puis sortie ; SANS Movie Maker — CUISSON
#         CADRÉE ① (ex. -b full -c 1000,1500 -v 0.6 -N 16:10)
#     -u  R : BANC DU VENT, marches 0→0,6→0,2, rampes 0,2→1,0→0,2 (R s chacune, défaut 10), marches
#         0,8→0,2 après le repos du montage ; sauts de pose / plantes figées / suivi dans godot.log
#         (`[BancVent] DEBUT/FIN`), puis sortie ; SANS Movie Maker — FENÊTRE MÉTÉO ①
#         (ex. -b full -c 1000,1500 -z 8 -u 10)
#     -i  BANC DES INSTRUMENTS : girouette + anémomètre forcés visibles (op debug instruments_meteo),
#         vent d'ouest/nord/est/sud × forces 0,3 et 1,0 × 4 vues ; planche DOSSIER/instruments.png
#         (palier -z, défaut ×4), lacets au journal `[BancInstruments]` ; SANS Movie Maker, le jeu
#         quitte seul — FENÊTRE MÉTÉO ⑥ (ex. -b smoke -i)
#     -X  BANC DES OUTILS INCARNÉS : grille d'outils au sol (9 outils × neuf/émoussé/rouillé/manche
#         cassé/sans manche) à ×4 et ×8, boîte aux lettres drapeau bas/levé + colis et chemin, aux
#         4 vues ; en tête l'inventaire visible (inventaire_*.png, pose_sol_x4.png — INVENTAIRE ②) ;
#         images dans DOSSIER (outils_o*_x*.png, boite_o*_*.png) ; SANS Movie Maker, le jeu
#         quitte seul — OUTILS INCARNÉS ⑦ (ex. -b full -X)
#     --atelier  BANC DE L'ATELIER BÂTI : pose réelle par le pont (debug Gaston ×2, site sondé),
#         chantier → bâti, heatmaps F6 lumière et humidité autour ; puis les 4 façades × 3 poses
#         (forcées côté vue) aux 4 vues, ×4 et ×8 ; images DOSSIER/atelier_*.png ; SANS Movie
#         Maker, le jeu quitte seul — ATELIER BÂTI ③ (ex. -b full --atelier)
#     --recolte ESPECES  CUEILLIR AU CLIC (noms de classe séparés par des virgules, ou `tout`) : un vrai geste par fruit
#         ou brin visé ; celui qu'on clique s'en va, les autres ne bougent pas ; avant / après en
#         DOSSIER/recolte_*.png ; SANS Movie Maker — D137 (ex. -b recolte_gardee -w 0 --recolte tout)
#     --interieur LIEU  BANC DE LA PIÈCE INTÉRIEURE (LIEU = abri | appentis | atelier), en perspective : 3 états
#         (vide de départ = vrai pont ; plein ; mêlé = blocs forgés côté vue), bulle et menu, un clic
#         simulé PAR objet, puis au vrai pont « Prendre » / « Ranger ici » pour chaque outil et le
#         bâtiment vu dehors ; verdicts `[BancPiece]` dans godot.log (ÉCHEC → code de sortie 1), images
#         DOSSIER/piece_LIEU_*.png ; SANS Movie Maker — D185 (ex. -b full --interieur abri)
#     --brouette  BANC DE LA BROUETTE : montée, prise, menée, chargée (outils, broyeur, terre), laissée au vrai pont, puis blocs forgés
#         (vide, outils, broyeur, brancards cassés) aux 4 vues ×4 et ×8 et inventaires ; verdicts
#         `[BancBrouette]` (ÉCHEC → code 1), images DOSSIER/brouette_*.png et terre_*.png ; SANS Movie Maker — BROUETTE ②
#         (ex. -b full --brouette)
#     --eau  BANC DE L'EAU DE L'ARROSOIR : arroser jusqu'à vide, remplir au puits et à la rivière par de vrais
#         clics au vrai pont, puis le puits aux 4 vues ×2, ×4, ×8 ; verdicts `[BancEau]` (ÉCHEC → code 1), images
#         DOSSIER/eau_*.png ; SANS Movie Maker — EAU DE L'ARROSOIR ② (ex. -b full -S 1 --eau : la graine 1 a une rivière)
#     --tonne  BANC DE LA TONNE À EAU : catalogue, colis, pose à la façade, menu, remplissage par la pluie, arrosoir,
#         couvercle au vrai pont, puis les états forgés (4 niveaux, couvercle, cerclage sauté, glace) aux 4 vues ;
#         verdicts `[BancTonne]` (ÉCHEC → code 1), images DOSSIER/tonne_*.png ; SANS Movie Maker — TONNE À EAU ②
#         (ex. -b full -w 2 --tonne, départ au printemps ; --tonne-forge : les états forgés seuls)
#     --reseaux  BANC DES RÉSEAUX DE CHAMPIGNONS : une parcelle bêchée par un vrai clic au palier -z, ses fils
#         blancs à trois âges, puis après, puis bêchée de nouveau ; `--reseaux-densite D` choisit une parcelle
#         dont le réseau vaut D (défaut : le plus dense). Avec `-b moutarde_ble` : les deux carrés de plantain
#         aux semaines 59, 64 et 69. Verdicts `[BancReseaux]` (ÉCHEC → code 1), images DOSSIER/*.png ; SANS
#         Movie Maker — RÉSEAUX FONGIQUES ⑤ (ex. -b full -w 0 -z 8 --reseaux)
#     --trou LISTE  BANC DU TROU : chaque parcelle de LISTE est creusée par un vrai clic, vue à ×16 et ×8 la bêche
#         dessus, puis sans elle (racines et fils disparaissent, le trou reste) et relue une semaine plus tard, puis un tas déplacé en deux clics. LISTE =
#         `TUILE` (la parcelle la plus dégagée) ou `TUILE:R:C`, séparés par des virgules ; `+eau` à la fin = arrosée d'abord. Verdicts `[BancTrou]` (ÉCHEC → code 1), images
#         DOSSIER/trou_*.png ; SANS Movie Maker — LIRE SOUS TERRE ④ (ex. -b full -w 12 --trou NE,E+eau,O,E:4:9)
#     --clic  BANC DU CLIC SUR TERRE HAUTE : la parcelle, la plante, le pot et le champignon dessinés sous la souris sont-ils
#         ceux que le clic prend ? 4 vues, relief du jardin puis tas de 60 cm et trous ; juge = le maillage peint. Verdicts
#         `[BancClic]` (ÉCHEC → code 1), images DOSSIER/clic_*.png ; SANS Movie Maker — PETITS CORRECTIFS ⑤ (ex. -b full --clic)
#     --terre  BANC DU TROU ET DU TAS VISIBLES, et du JEUNE ARBRE : trou et tas sans rien en main, trou en eau, berge gagnée par
#         la mare, trou à moitié comblé, 4 vues, arbre en pot puis repiqué. Verdicts `[BancTerre]` (ÉCHEC → code 1), images
#         DOSSIER/terre_*.png ; SANS Movie Maker — PETITS CORRECTIFS ⑥ (ex. -b full --terre)
#     --soif  BANC DE LA SOIF : chaque espèce du banc, saine puis à deux doses du signe `secheresse`, à ×2, ×4 et ×8,
#         même cadre ; images DOSSIER/ESPECE_xN_iDOSE.png ; `--soif-especes A,B` n'en garde que quelques-unes (noms de
#         classe) ; `--soif-cause gel` pose un autre signe, pour vérifier qu'on ne les confond pas ; SANS Movie Maker — DEC-68 (ex. -b planche_especes -w 0 -v 0 --soif ; arbres : -b houppiers)
#     --rapports SEC  BANC DES RAPPORTS : appuie sur Maj+C, C puis Z, SEC s entre chaque ; textes copiés dans
#         godot.log (`[PressePapier]`), pire image pendant l'attente (`[BancTouches]`). Maj+C écrit deux
#         vrais fichiers : lancer avec XDG_DATA_HOME=<dossier jetable>. SANS Movie Maker — RAPPORTS COURTS ③
#     --gels  BANC DES GELS SIMULÉS (D154 D6) : turbo, puis ×4 appel synchrone au pont pendant un
#         step en vol, ×8 attente forcée dans le _Process, ×16 perte de focus simulée + image géante ;
#         rapport C extrait en DOSSIER/rapport_gels.txt et VÉRIFIÉ par tools/verifier_gels.py
#         (code de sortie) ; SANS Movie Maker, le jeu quitte seul — RAPPORT DES GELS ④
#         (ex. tools/capture_vm.sh -b smoke --gels)
#     --tair  T  température de l'air imposée (°C) dans le bloc `weather` reçu par la vue (la
#         simulation n'en sait rien) : glace de bord de la rivière — RIVIÈRE EN SPLATS ③
#     --fiche  la FICHE de la plante la plus proche de -c (touche F2 puis clic, 1 s après le montage) :
#         sa ligne « racines », ses stress ; fiche pas ouverte → code 1 — D199 h (-c et -n ≥ 15 à 10 i/s ;
#         ex. -b full -w 12 -z 4 -c 315,815 --fiche -n 20)
#     --seize  le jeu ne voit que 16 prises de texture par shader, comme sur le PC de Nico (la VM en a 32) :
#         un shader qui en demande trop y lit du blanc. À faire, et à REGARDER, dès qu'un shader change.
#         Une capture --seize réussie retient l'empreinte des shaders ; les suivantes, sans l'option,
#         préviennent (« shader changé ») si elle n'est plus la même. Mémoire : CAPTURE_CACHE, un dossier
#         (défaut ~/.cache/symbiose) — D199 j
#     -n  nombre d'images              (défaut 3)
#     -f  images/s simulées            (défaut 10 → 3 images = 0,3 s de jeu)
#   Sortie : DOSSIER/frame00000000.png, frame00000001.png, … (1920×1080).
#   Exemple : tools/capture_vm.sh -b smoke -z 8 -c 600,600 -n 3
#   Code de sortie : 0 si tout y est. Sinon 1, avec la raison : images manquantes, banc sans sa ligne de fin,
#   Godot arrêté sur une erreur, dossier de sortie déjà pris par une autre capture (en choisir un avec -o).
#   Plusieurs captures à la fois : oui, chacune prend un écran virtuel libre (CAPTURE_DISPLAY=N pour
#   l'imposer) et le dit au départ : `[capture] écran :N, processus P`.
#
# MESURES (2026-10-15, VM, llvmpipe) : ~10-20 s pour 3 images du smoke
#   (amorçage Godot + pont Python + warmup inclus) ; rendu ~12 % du temps réel
#   → animation lente à capturer, préférer peu d'images. Les FPS sont FIXES
#   (Movie Maker) : le temps de jeu avance de 1/FPS par image, quel que soit
#   le temps de calcul réel → capture déterministe à seed égale.
#
# DÉPENDANCES HORS DÉPÔT (jamais committées) :
#   ~/opt/godot/Godot_v4.6-stable_mono_linux_x86_64/  Godot 4.6 stable .NET
#   ~/opt/xvfb/root/   Xvfb + deps extraits des .deb Debian (dpkg-deb -x, sans
#     sudo). Xvfb cherche `xkbcomp` dans un chemin COMPILÉ (/usr/bin) : la copie
#     `Xvfb-patched` a ce chemin remplacé par /tmp/xk (même longueur d'octets),
#     et ce script y relie xkbcomp à chaque lancement (/tmp vidé au reboot).
#   Réinstallation : cf. sprints/rendu/pixelart/sprint_jardin_vivant/00_etat.md.
set -euo pipefail

. "$(dirname "${BASH_SOURCE[0]}")/lib_vm_godot.sh"   # DEPOT GODOT XROOT + vm_* (D106 T1)
SORTIE=/tmp/capture_symbiose BANC=smoke ZOOM="" CENTRE="" SOURIS="" GESTE="" VENT="" METEO="" SEMAINES="" DEFILE="" GRAINE="" ORIENT="" CACHER="" TURBO="" PAN="" PLANCHE="" AIDE="" KIT="" PAL3="" TECH="" DECORF10="" DECORBANC="" FAUNE="" PALETTE="" CUEILLETTE="" ACCES="" TIROIR="" CLICMUR="" OMBRES="" MAISON="" ARBRES="" F6="" HEURE="" SANSLUT="" FICHE="" SEIZE="" FRAMES=3 FPS=10 BUILD=1

while [ $# -gt 0 ]; do
  case "$1" in
    -o) SORTIE="$2"; shift 2 ;;
    -b) BANC="$2"; shift 2 ;;
    -z) ZOOM="$2"; shift 2 ;;
    -c) CENTRE="$2"; shift 2 ;;
    -s) SOURIS="$2"; shift 2 ;;
    -g) GESTE="$2"; shift 2 ;;
    -v) VENT="$2"; shift 2 ;;
    -m) METEO="$2"; shift 2 ;;
    -w) SEMAINES="$2"; shift 2 ;;
    --temps) TEMPS="$2"; shift 2 ;;
    --vieillir-graines) AGEGRAINES="$2"; shift 2 ;;
    -d) DEFILE=1; shift ;;
    -S) GRAINE="$2"; shift 2 ;;
    -r) ORIENT="$2"; shift 2 ;;
    -x) CACHER="$2"; shift 2 ;;
    -n) FRAMES="$2"; shift 2 ;;
    -f) FPS="$2"; shift 2 ;;
    --no-build) BUILD=0; shift ;;
    -T) TURBO="$2"; shift 2 ;;
    -p) PAN="$2"; shift 2 ;;
    -l) PLANCHE="$2"; shift 2 ;;
    -a) AIDE=1; shift ;;
    -k) KIT=1; shift ;;
    -G) GERBES=1; shift ;;
    -J) CHARGEMENT=1; shift ;;
    -Y) CLESTABLE="$2"; shift 2 ;;
    -F) PALETTE=1; shift ;;
    -O) OMBRES=1; shift ;;
    -H) MAISON=1; shift ;;
    --arbres) ARBRES=1; shift ;;
    -6) F6=1; shift ;;
    --f6) F6="$2"; shift 2 ;;
    -j) HEURE="$2"; shift 2 ;;
    -L) SANSLUT=1; shift ;;
    -K) FAUNE=1; shift ;;
    -C) CUEILLETTE=1; shift ;;
    -A) ACCES="$2"; shift 2 ;;
    -Q) TIROIR="$2"; shift 2 ;;
    -M) CLICMUR=1; shift ;;
    -E) OBJET="$2"; shift 2 ;;
    -R) TESTEUR=1; shift ;;
    -U) AUTOMATE="$2"; shift 2 ;;
    -I) ICONES=1; shift ;;
    -W) ICONES=2; shift ;;
    -D) DECORF10="$2"; shift 2 ;;
    -B) DECORBANC=1; shift ;;
    -P) PAL3=1; shift ;;
    -Z) PORTRAITS="$2"; shift 2 ;;
    -t) TECH=1; shift ;;
    -e) RAPPORT="$2"; shift 2 ;;
    -V) COMPARAISON="$2"; shift 2 ;;
    -y) PARCOURS="$2"; shift 2 ;;
    -N) BANCPAN="$2"; shift 2 ;;
    -u) VENTRAMPE="$2"; shift 2 ;;
    -i) INSTRUMENTS=1; shift ;;
    -X) OUTILSBANC=1; shift ;;
    --atelier) ATELIERBANC=1; shift ;;
    --brouette) BROUETTEBANC=1; shift ;;
    --eau) EAUBANC=1; shift ;;
    --tonne) TONNEBANC=1; shift ;;
    --tonne-forge) TONNEBANC=forge; shift ;;
    --interieur) INTERIEURBANC="$2"; shift 2 ;;
    --recolte) RECOLTEBANC="$2"; shift 2 ;;
    --reseaux) RESEAUXBANC=1; shift ;;
    --reseaux-densite) RESEAUXBANC=1; RESEAUXDENSITE="$2"; shift 2 ;;
    --trou) TROUBANC="$2"; shift 2 ;;
    --clic) CLICBANC=1; shift ;;
    --terre) TERREBANC=1; shift ;;
    --soif) SOIFBANC=1; shift ;;
    --soif-cause) SOIFBANC=1; SOIFCAUSE="$2"; shift 2 ;;
    --soif-especes) SOIFBANC=1; SOIFESPECES="$2"; shift 2 ;;
    --rapports) TOUCHESRAPPORT="$2"; shift 2 ;;
    --gels) GELS=1; shift ;;
    --tair) TAIR="$2"; shift 2 ;;
    --fiche) FICHE=1; shift ;;
    --seize) SEIZE=1; shift ;;
    -h|--help) sed -n '2,/^set -euo/{/^set -euo/!p}' "$0"; exit 0 ;;
    *) echo "option inconnue : $1" >&2; exit 2 ;;
  esac
done

if [ -n "$FICHE" ] && [ -z "$CENTRE" ]; then echo "--fiche : dire quelle plante viser, avec -c X,Y" >&2; exit 2; fi

vm_verifier
SORTIE="$(realpath -m "$SORTIE")"
vm_verrou "$SORTIE"

# 1. Build C# (filet de compilation) — le Movie Maker lance les DLL compilées.
if [ "$BUILD" = 1 ]; then vm_build; fi

# Les 16 prises de texture (EX-32) : petite bibliothèque, compilée ici si sa source a changé.
CAPTURE_CACHE="${CAPTURE_CACHE:-$HOME/.cache/symbiose}"
PRISES="$CAPTURE_CACHE/seize_prises.so" MEMOIRE="$CAPTURE_CACHE/shaders.sha256"
mkdir -p "$CAPTURE_CACHE"
if [ ! "$PRISES" -nt "$DEPOT/tools/seize_prises.c" ]; then
  gcc -shared -fPIC -o "$PRISES.$$" "$DEPOT/tools/seize_prises.c" -ldl
  mv "$PRISES.$$" "$PRISES"   # d'un coup : deux captures peuvent la compiler ensemble
fi

# Empreinte des shaders : les fichiers, leurs inclus, et les .cs qui en écrivent un en texte.
empreinte_shaders() {
  (cd "$DEPOT" && {
    find . \( -name '.?*' -o -name bin -o -name obj \) -prune -o -type f \( -name '*.gdshader' -o -name '*.gdshaderinc' \) -print
    grep -rl --include='*.cs' --exclude-dir='.?*' --exclude-dir=bin --exclude-dir=obj shader_type .
  } | LC_ALL=C sort | tr '\n' '\0' | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
}
EMPREINTE="$(empreinte_shaders)"

# 2. Xvfb sur un écran virtuel libre (démarré ici, tué en sortie).
vm_xvfb "${CAPTURE_DISPLAY:-}"
echo "[capture] écran $ECRAN, processus $XPID"

# Toutes les sorties passent ici ($1 = code du verdict) : Godot en erreur, les 16 prises, les shaders.
CODE_GODOT=0
fin() {
  local code=$1
  kill "$XPID" 2>/dev/null || true
  if [ "$CODE_GODOT" -ne 0 ]; then
    echo "Godot s'est arrêté sur une erreur, code $CODE_GODOT (cf. $SORTIE/godot.log)" >&2; code=1
  fi
  if [ -n "$SEIZE" ]; then
    grep -q 'prises de texture : 16' "$SORTIE/godot.log" || { echo "--seize : le jeu n'a pas vu 16 prises" >&2; code=1; }
    [ "$code" -ne 0 ] || echo "$EMPREINTE" >"$MEMOIRE"
  elif [ ! -f "$MEMOIRE" ]; then
    echo "⚠️  aucune capture --seize en mémoire : les shaders n'ont pas été vus avec 16 prises." >&2
  elif [ "$(cat "$MEMOIRE")" != "$EMPREINTE" ]; then
    echo "⚠️  shader changé depuis la dernière capture --seize : en refaire une, et la regarder." >&2
  fi
  exit "$code"
}
trap 'fin $?' EXIT

# 3. Godot en rendu logiciel + Movie Maker → PNG.
rm -rf "$SORTIE"; mkdir -p "$SORTIE"
ARGS=(--capture-banc="$BANC")
[ -n "$ZOOM" ] && ARGS+=(--capture-zoom="$ZOOM")
[ -n "$CENTRE" ] && ARGS+=(--capture-centre="$CENTRE")
[ -n "$SOURIS" ] && ARGS+=(--capture-souris="$SOURIS")
[ -n "$GESTE" ] && ARGS+=(--capture-geste="$GESTE")
[ -n "$VENT" ] && ARGS+=(--capture-vent="$VENT")
[ -n "$METEO" ] && ARGS+=(--capture-meteo="$METEO")
[ -n "$SEMAINES" ] && ARGS+=(--capture-semaines="$SEMAINES")
[ -n "${TEMPS:-}" ] && ARGS+=(--capture-temps="$TEMPS")
[ -n "${AGEGRAINES:-}" ] && ARGS+=(--capture-vieillir-graines="$AGEGRAINES")
[ -n "$DEFILE" ] && ARGS+=(--capture-defile=1)
[ -n "$GRAINE" ] && ARGS+=(--capture-seed="$GRAINE")
[ -n "$ORIENT" ] && ARGS+=(--capture-orient="$ORIENT")
[ -n "$CACHER" ] && ARGS+=(--capture-cacher="$CACHER")
[ -n "$TURBO" ] && ARGS+=(--capture-turbo="$TURBO")
[ -n "$PAN" ] && ARGS+=(--capture-pan="$PAN")
[ -n "$PLANCHE" ] && ARGS+=(--capture-planche="$PLANCHE")
[ -n "$AIDE" ] && ARGS+=(--capture-aide=1)
[ -n "$KIT" ] && ARGS+=(--capture-kit=1)
[ -n "${GERBES:-}" ] && ARGS+=(--capture-gerbes=1)
[ -n "${CHARGEMENT:-}" ] && ARGS+=(--capture-chargement=1)
[ -n "${CLESTABLE:-}" ] && ARGS+=(--capture-cle-stable="$CLESTABLE")
[ -n "$PAL3" ] && ARGS+=(--capture-palier3=1)
[ -n "$TECH" ] && ARGS+=(--capture-technique=1)
[ -n "$DECORF10" ] && ARGS+=(--capture-decor-f10="$DECORF10")
[ -n "$DECORBANC" ] && ARGS+=(--capture-decor-banc=1)
[ -n "$PALETTE" ] && ARGS+=(--capture-palette=1)
[ -n "$OMBRES" ] && ARGS+=(--capture-ombres=0)
[ -n "$MAISON" ] && ARGS+=(--capture-maison=1)
[ -n "$ARBRES" ] && ARGS+=(--capture-arbres=1)
[ -n "$F6" ] && ARGS+=(--capture-f6="$F6")
[ -n "$HEURE" ] && ARGS+=(--capture-heure="$HEURE")
[ -n "$SANSLUT" ] && ARGS+=(--capture-lut=0)
[ -n "$FAUNE" ] && ARGS+=(--capture-faune=1)
[ -n "$CUEILLETTE" ] && ARGS+=(--capture-cueillette=1)
[ -n "$ACCES" ] && ARGS+=(--capture-acces="$ACCES")
[ -n "$TIROIR" ] && ARGS+=(--capture-tiroir="$TIROIR")
[ -n "$CLICMUR" ] && ARGS+=(--capture-clicmur=1)
[ -n "${ICONES:-}" ] && ARGS+=(--capture-icones="$ICONES")
[ -n "${OBJET:-}" ] && ARGS+=(--capture-objet="$OBJET")
[ -n "${TESTEUR:-}" ] && ARGS+=(--capture-testeur=1)
[ -n "${AUTOMATE:-}" ] && ARGS+=(--capture-banc-automate="$AUTOMATE")
[ -n "${PORTRAITS:-}" ] && ARGS+=(--capture-portraits="$PORTRAITS")
[ -n "${RAPPORT:-}" ] && ARGS+=(--capture-rapport="$RAPPORT")
[ -n "$FICHE" ] && ARGS+=(--capture-fiche=1)
[ -n "${TAIR:-}" ] && ARGS+=(--capture-tair="$TAIR")
# Planche ancien ↔ splats (RAPPORT PERF ③) : pas de Movie Maker, Godot écrit ses PNG et quitte.
FILM=(--write-movie "$SORTIE/frame.png" --fixed-fps "$FPS" --quit-after "$FRAMES")
if [ -n "${PARCOURS:-}" ]; then
  ARGS+=(--capture-paliers="$PARCOURS")
  FILM=()
fi
if [ -n "${BANCPAN:-}" ]; then
  ARGS+=(--capture-banc-pan="$BANCPAN")
  FILM=()
fi
if [ -n "${VENTRAMPE:-}" ]; then
  ARGS+=(--capture-vent-rampe="$VENTRAMPE")
  FILM=()
fi
if [ -n "${INSTRUMENTS:-}" ]; then
  ARGS+=(--capture-instruments="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${OUTILSBANC:-}" ]; then
  ARGS+=(--capture-outils="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${ATELIERBANC:-}" ]; then
  ARGS+=(--capture-atelier="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${BROUETTEBANC:-}" ]; then
  ARGS+=(--capture-brouette="$(cd "$SORTIE" && pwd)" --capture-interieur-lieu=atelier)
  FILM=()
fi
if [ -n "${EAUBANC:-}" ]; then
  ARGS+=(--capture-eau="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${TONNEBANC:-}" ]; then
  ARGS+=(--capture-tonne="$(cd "$SORTIE" && pwd)")
  [ "$TONNEBANC" = forge ] && ARGS+=(--capture-tonne-forge=1)
  FILM=()
fi
if [ -n "${RECOLTEBANC:-}" ]; then
  ARGS+=(--capture-recolte="$(cd "$SORTIE" && pwd)" --capture-recolte-especes="$RECOLTEBANC")
  FILM=()
fi
if [ -n "${INTERIEURBANC:-}" ]; then
  case "$INTERIEURBANC" in abri|appentis|atelier) ;; *) echo "--interieur : abri, appentis ou atelier" >&2; exit 2 ;; esac
  ARGS+=(--capture-interieur-lieu="$INTERIEURBANC")
  ARGS+=(--capture-interieur="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${RESEAUXBANC:-}" ]; then
  ARGS+=(--capture-reseaux="$(cd "$SORTIE" && pwd)")
  [ -n "${RESEAUXDENSITE:-}" ] && ARGS+=(--capture-reseaux-densite="$RESEAUXDENSITE")
  FILM=()
fi
if [ -n "${TROUBANC:-}" ]; then
  ARGS+=(--capture-trou="$(cd "$SORTIE" && pwd)" --capture-trou-liste="$TROUBANC")
  FILM=()
fi
if [ -n "${TERREBANC:-}" ]; then
  ARGS+=(--capture-terre="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${CLICBANC:-}" ]; then
  ARGS+=(--capture-clic="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
if [ -n "${SOIFBANC:-}" ]; then
  ARGS+=(--capture-soif="$(cd "$SORTIE" && pwd)")
  [ -n "${SOIFESPECES:-}" ] && ARGS+=(--capture-soif-especes="$SOIFESPECES")
  [ -n "${SOIFCAUSE:-}" ] && ARGS+=(--capture-soif-cause="$SOIFCAUSE")
  FILM=()
fi
if [ -n "${TOUCHESRAPPORT:-}" ]; then
  ARGS+=(--capture-touches-rapport="$TOUCHESRAPPORT")
  FILM=()
fi
if [ -n "${GELS:-}" ]; then
  ARGS+=(--capture-gels=1)
  FILM=()
fi
if [ -n "${COMPARAISON:-}" ]; then
  ARGS+=(--capture-comparaison="$COMPARAISON" --capture-comparaison-dir="$(cd "$SORTIE" && pwd)")
  FILM=()
fi
DISPLAY="$ECRAN" LIBGL_ALWAYS_SOFTWARE=1 LD_PRELOAD="$PRISES" SYMBIOSE_PRISES="${SEIZE:+16}" "$GODOT" --path "$DEPOT" \
  --rendering-driver opengl3 --resolution 1920x1080 "${FILM[@]}" \
  -- "${ARGS[@]}" >"$SORTIE/godot.log" 2>&1 9>&- || CODE_GODOT=$?
rm -f "$SORTIE/frame.wav"

# Planche (D106 T7) : le jeu journalise « [Planche] fin ×N — frame F » ; F compte
# les images dessinées, l'image Movie Maker n° F−1 est la dernière du palier.
if [ -n "$PLANCHE" ]; then
  grep -o '\[Planche\] fin ×[0-9.,]* — frame [0-9]*' "$SORTIE/godot.log" | while read -r _ _ Z _ _ F; do
    SRC=$(printf '%s/frame%08d.png' "$SORTIE" $((F - 1)))
    [ -f "$SRC" ] && cp "$SRC" "$SORTIE/planche_x${Z#×}.png"
  done
  ls "$SORTIE"/planche_x*.png 2>/dev/null || echo "planche : aucun palier complet (augmenter -n)" >&2
fi

if [ -n "${COMPARAISON:-}" ]; then
  N=$(ls "$SORTIE/${COMPARAISON}"_x*.png 2>/dev/null | wc -l)
  echo "$N planche(s) dans $SORTIE (journal : $SORTIE/godot.log)"
  [ "$N" -eq 6 ]; exit
fi
if [ -n "${OUTILSBANC:-}" ]; then
  grep -q '\[BancOutils\] FIN' "$SORTIE/godot.log" && ls "$SORTIE"/outils_o*.png "$SORTIE"/boite_o*.png "$SORTIE"/inventaire_*.png "$SORTIE"/pose_sol_*.png; exit
fi
if [ -n "${ATELIERBANC:-}" ]; then
  grep -q '\[BancAtelier\] FIN' "$SORTIE/godot.log" && ls "$SORTIE"/atelier_*.png; exit
fi
if [ -n "${BROUETTEBANC:-}" ]; then
  grep '\[BancBrouette\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancBrouette\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${EAUBANC:-}" ]; then
  grep '\[BancEau\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancEau\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${RESEAUXBANC:-}" ]; then
  grep '\[BancReseaux\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancReseaux\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${TROUBANC:-}" ]; then
  grep '\[BancTrou\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancTrou\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${TERREBANC:-}" ]; then
  grep '\[BancTerre\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancTerre\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${CLICBANC:-}" ]; then
  grep '\[BancClic\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancClic\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${TONNEBANC:-}" ]; then
  grep '\[BancTonne\]\|ÉCHEC' "$SORTIE/godot.log" || true
  grep -q '\[BancTonne\] FIN' "$SORTIE/godot.log" && ! grep -q 'ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${RECOLTEBANC:-}" ]; then
  grep '\[BancRecolte\]' "$SORTIE/godot.log" || true
  grep -q '\[BancRecolte\] FIN' "$SORTIE/godot.log" && ! grep -q '\[BancRecolte\].*ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${INTERIEURBANC:-}" ]; then
  grep '\[BancPiece\]' "$SORTIE/godot.log" | grep -E 'BILAN|ÉCHEC|FIN' || true
  ls "$SORTIE"/piece_*.png
  grep -q '\[BancPiece\] FIN' "$SORTIE/godot.log" && ! grep -q '\[BancPiece\].*ÉCHEC' "$SORTIE/godot.log"; exit
fi
if [ -n "${INSTRUMENTS:-}" ]; then
  grep -q '\[BancInstruments\] FIN' "$SORTIE/godot.log" && echo "planche $SORTIE/instruments.png"; exit
fi
if [ -n "${SOIFBANC:-}" ]; then
  grep '\[BancSoif\] FIN' "$SORTIE/godot.log"; exit
fi
if [ -n "${TOUCHESRAPPORT:-}" ]; then
  grep '\[BancTouches\]' "$SORTIE/godot.log" || true
  grep -q '\[BancTouches\] FIN' "$SORTIE/godot.log"; exit
fi
if [ -n "${GELS:-}" ]; then
  sed -n '/^\[RapportC\]/,/^\[\/RapportC\]/p' "$SORTIE/godot.log" >"$SORTIE/rapport_gels.txt"
  grep -q '\[BancGels\] FIN' "$SORTIE/godot.log" || { echo "banc des gels inachevé (cf. $SORTIE/godot.log)" >&2; exit 1; }
  python3 "$DEPOT/tools/verifier_gels.py" "$SORTIE/rapport_gels.txt"; exit
fi
if [ -n "${BANCPAN:-}" ]; then
  grep -q '\[BancPan\] FIN' "$SORTIE/godot.log" && echo "banc de pan dans $SORTIE/godot.log"; exit
fi
if [ -n "${VENTRAMPE:-}" ]; then
  grep -q '\[BancVent\] FIN' "$SORTIE/godot.log" && echo "banc du vent dans $SORTIE/godot.log"; exit
fi
if [ -n "${PARCOURS:-}" ]; then
  grep -q '\[/RapportC\]' "$SORTIE/godot.log" && echo "rapport C dans $SORTIE/godot.log"; exit
fi
N=$(find "$SORTIE" -maxdepth 1 -name 'frame*.png' | wc -l)
echo "$N image(s) dans $SORTIE (journal : $SORTIE/godot.log)"
# Ces deux bancs quittent seuls, avant les -n images : c'est leur verdict qui dit s'ils ont fini.
if [ -n "$CUEILLETTE" ]; then
  grep '\[Cueillette\]' "$SORTIE/godot.log" || true
  grep -q '\[Cueillette\] position → index' "$SORTIE/godot.log"; exit
fi
if [ -n "${CLESTABLE:-}" ]; then
  grep '\[CleStable\]' "$SORTIE/godot.log" || true
  grep -q '\[CleStable\].* OK$' "$SORTIE/godot.log"; exit
fi
if [ "$N" -lt "$FRAMES" ]; then echo "image(s) manquante(s) : $((FRAMES - N))" >&2; exit 1; fi
if [ -n "$FICHE" ]; then
  grep '\[Fiche\]' "$SORTIE/godot.log" || true
  grep -q '\[Fiche\] ouverte' "$SORTIE/godot.log" || { echo "fiche pas ouverte (augmenter -n ?)" >&2; exit 1; }
fi
