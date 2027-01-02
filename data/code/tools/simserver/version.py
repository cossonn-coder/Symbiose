"""
SYMBIOSE — tools/simserver/version.py
Version du protocole/moteur + constantes de repli partagées par les handlers.

Éclaté de l'ex-`tools/sim_server.py` (Sprint refactor global, SS⑤) : ces
constantes étaient en tête du module monolithe ; elles vivent désormais ici,
importées par les mixins de commandes / actions / sérialisation.
"""
from __future__ import annotations

# Version du protocole/moteur exposée dès le v0 (même philosophie que le futur
# save JSON : casse explicite si schéma incompatible). Locale au serveur pour
# l'instant — le « sprint save global » décidera où la centraliser.
# 0.2.0 (tranche 4) : commande `action` + bloc `player` dans le snapshot.
# 0.2.1 (tranche 5) : `target.segment` optionnel sur `tailler` (taille au clic).
# 0.2.2 (tranche 6·A) : 3 hints d'organes par plante au snapshot
#       (foliage_density, organ, organ_site) — pur rendu, lecture seule.
# 0.2.3 (tranche 6·B) : bloc `sprites` au snapshot (vie macro, D31 côté vue) —
#       par tuile et par guilde, tableaux COMPACTS [r, c, x_frac, y_frac,
#       activite]. Compact d'emblée : mesuré 705 Ko/snapshot en format objet
#       verbeux au pic d'automne du monde full (~8600 sprites) vs 210 Ko en
#       tableaux — la mitigation prévue au kickoff §4 s'impose à la mesure.
# 0.3.0 (tranche 6·C, fin de tranche) : commande `fields` (mode debug champs
#       écologiques) — registre par introspection + grilles par tuile à la
#       demande, HORS snapshot (volume : la vue ne paie que l'overlay ouvert).
# 0.3.1 (post-intégration) : `target.guilde` optionnel sur `ecraser` (écraser le
#       sprite cliqué quelle que soit sa guilde — défaut `ravageur` = compat).
# 0.3.2 (écraser·volet 2) : `ecraser` route aussi vers une PLANTE quand le `target`
#       la désigne par position (`x_cm`/`y_cm`, + `segment` optionnel) au lieu de
#       `r`/`c`+`guilde` — déforme / écime / fait mourir (sentier). Routage sur la
#       FORME du target (Q6) ; compat guilde animale inchangée.
# 0.3.3 (planter·arroser, sprint éponyme) : verbes `planter` (target tile +
#       `x_cm`/`y_cm` + `params.species`, clé catalogue) et `arroser` (target tile +
#       `x_cm`/`y_cm`, `params.urgence`/`phase`) — gestes sur le MILIEU. La position
#       continue se RÉSOUT en plot-foyer (`floor(/PLOT_CM)`) côté serveur, les
#       façades écrivent au plot. Banque-joueur attachée à l'init (remplie à la
#       récolte) + exposée au snapshot (`player.seeds`, lots plantables).
# 0.3.4 (décompo·compost ③, organes-fruits, absorbe D19) : le snapshot expose
#       `plant.fruits` = liste de fruits TRACÉS (vrai état moteur ≠ proxy `organ`),
#       chacun {segment, maturite, masse}. Le geste `manger` accepte
#       `target.fruit` (index dans cette liste) → consomme CE fruit, gain ∝ sa
#       maturité, l'organe disparaît (déplétion réelle). `manger` sans `fruit`
#       garde le mode générique (legacy). Nouaison/maturation/chute pilotées par
#       engine._tick_fruits ; les sur-mûrs tombent en litière `fruit`.
# 0.3.5 (décompo·compost ⑤, structures posables) : le snapshot expose
#       `eco.structures` par tuile (liste de {kind, plot, compost_mur}) — l'index
#       implicite = position dans la liste = `target.structure` des gestes. Six
#       verbes neufs au routeur : `poser_bac`/`poser_pile` (target plot {r,c},
#       planification), `composter`/`empiler_bois` (target plot {r,c} + `structure`,
#       déplacent la litière → contenu), `retourner` (target {structure}, accélère
#       la maturation), `epandre` (target plot {r,c} + `structure`, `params.q`
#       optionnel — restitue le compost mûr au sol en trio humus, borné par la
#       jauge). La pile pose en plus une rondelle `auxiliaire` (habitat §4.1).
# 0.3.6 (vue·rattrapage 02, cycle de vie visible) : le snapshot expose les
#       PLANTES MORTES persistantes (squelettes ②B) au lieu de les sauter —
#       chacune porte `dead=true` + {stade_mort ("seche"/"couchee"), bois_restant,
#       semaines_mort} et sa structure (silhouette nue à dessiner). Les vivantes
#       gagnent `dead=false` (drapeau explicite). PUR ajout de sérialisation
#       (lecture seule, `tile.plants` contient déjà les morts) → golden NEUTRE.
#       Champs optionnels côté vue (tolérance pré-0.3.6, comme les bumps précédents).
# 0.3.7 (vue·rattrapage 03, litière au sol) : le snapshot expose `litiere` par
#       tuile = `[[r, c, tissu_dominant, masse], …]`, la couche fraîche de
#       nécromasse de SURFACE par plot non vide (dominant = parcelle de plus
#       grande masse hors `diffus` ; masse = Σ des parcelles de surface ;
#       `diffus`, exsudats/humus permanent, écarté car non rendu). Liste creuse
#       (plots sans litière de surface OMIS). PUR ajout de sérialisation
#       (`eco.litiere` rempli par le tick) → golden NEUTRE. La vue dessine en
#       03·B (indice écologique discret, philo #5).
# 0.3.8 (vue·rattrapage 03 correctif F5) : chaque structure du bloc `structures`
#       gagne `contenu` = masse BRUTE en cours de maturation (Σ des parcelles
#       `st.contenu`), à côté de `compost_mur` (mûr). La vue remplit la caisse/
#       pile ∝ (contenu + compost_mur) → on VOIT le bac se remplir au compostage
#       (le brut, avant maturation) et se vider à l'épandage (le mûr). PUR ajout
#       de sérialisation (`st.contenu` déjà rempli par `composter`) → golden NEUTRE.
# 0.3.9 (pollinisation ③, butineurs déterministes §F) : le snapshot expose
#       `foragers` par tuile = `[[guild, r, c, x_frac, y_frac, espèce-cible,
#       charge], …]`, les agents butineurs (abeille/syrphe/papillon) échantillonnés
#       et marchés fleur-en-fleur par engine._tick_butineurs (eco.foragers). Ils
#       déposent réellement le pollen conspécifique dans `pollen_recu` (lu par la
#       nouaison §B au tronçon ④). PUR ajout de sérialisation (état transient déjà
#       calculé par le tick, n'écrit que pollen_recu/eco.foragers) → golden NEUTRE.
#       Champ optionnel côté vue (tolérance pré-0.3.9, comme les bumps précédents).
# 0.4.0 (pollinisation ⑥, ruche & miel §H/§I — couche joueur) : chaque structure du
#       bloc `structures` gagne `essaim` ∈ [0,1] (peuplement) et `miel` ∈ [0,MIEL_MAX]
#       (réserve), à 0 pour bac/pile. Deux verbes neufs au routeur : `poser_ruche`
#       (target plot {r,c}, planification — pose une ruche VIDE qui capture un essaim
#       sauvage au tick si le champ abeille local suffit) et `recolter_miel` (target
#       {structure} index — transfère le miel → Vigueur joueur, gain ∝ réserve, gaté
#       par l'équipement apicole débloqué par MAÎTRISE du concept pollinisation ;
#       sans équipement → récolte partielle, l'alarme/piqûre §J vient au ⑦). La ruche
#       peuplée renforce l'habitat abeille local (§H.2). Moteur ⑥ → golden NEUTRE
#       (le smoke n'instancie aucune ruche). Champs optionnels côté vue.
# 0.4.1 (pollinisation ⑦, piqûre — alarme émergente §J — couche joueur) : le snapshot
#       expose `alarme` par tuile = liste CREUSE `[[r, c, intensite], …]`, les foyers
#       de phéromone d'alarme apienne (champ `eco.alarme`). Posés au plot d'une action
#       directe coûteuse — `ecraser` une ABEILLE (gestes.py) ou `recolter_miel` SANS
#       équipement (ruche.py reçoit `eco` en plus) — et décrus chaque tick
#       (engine étape 13f, `fields.alarme.tick_alarme`). Pas de verbe neuf au routeur
#       (effet de bord des verbes existants). Godot lit l'intensité au curseur → les
#       abeilles du rayon PIQUENT (coût Vigueur + perturbation appliqués TEMPS RÉEL
#       côté vue, §J.3). Le moteur ne réinjecte l'alarme dans AUCUN champ figé (pur
#       puits) → golden NEUTRE (§J.4 ; le smoke n'écrase aucune abeille, ne récolte
#       aucun miel). Champ optionnel côté vue (tolérance pré-0.4.1).
# 0.5.0 (thermique ⑧, snapshot météo + carte température — 1er bloc du sprint
#       thermique au pont) : le snapshot gagne DEUX blocs lecture-seule. `weather`
#       = scalaire GLOBAL du tick courant (météo de `week-1`, recalculée par le
#       helper PUR sim.weather.weather_state) : {kind, intensity, scope
#       ("global"/"local"), nebulosite, t_air, signs} ; `signs` = préavis
#       diégétiques (weather_signs, horizon 2) avec flag `signed` (filtrage palier
#       D12 laissé à la vue). `temperature` = par tuile {snow (manteau ⑦),
#       t_sol (grille 2D rows×cols de la T de surface ⑤)} — états déjà calculés,
#       lus directement ; T_air uniforme NON dupliquée par plot. Mineure car schéma
#       ÉTENDU (pas cassé) : PUR ajout lecture-seule → golden NEUTRE, champs
#       optionnels côté vue (tolérance pré-0.5.0). Refactor léger associé : helper
#       partagé `weather_state` rebranché côté engine (boucle.py étape 1) ET snapshot
#       → un seul calcul météo, jamais deux qui dérivent (valeurs identiques, golden
#       inchangé). ⑨ (rendu Godot) + ⑩ (heatmap debug) consommeront ces blocs.
# 0.5.1 (sémiologie foliaire ①, D33) : le bool `chlorose` par plante est RETIRÉ et
#       fondu dans une LISTE `leaf_symptoms` = `[{cause, intensity}]` triée par
#       intensité décroissante (départage priorité fixe). Détecteurs CHRONIQUES purs
#       (sim/semiologie) — chlorose/sécheresse/asphyxie/ravageurs/sénescence —
#       chacun miroir du SEUIL de la mécanique qui blesse (le signe ne ment pas).
#       Liste vide = plante saine. Schéma ÉTENDU (chlorose bool → leaf_symptoms) :
#       PUR recalcul lecture-seule → golden NEUTRE (espèces neutres + sols drainants
#       du smoke ⇒ aucun symptôme). Champ optionnel côté vue (tolérance pré-0.5.1 ;
#       la vue consomme encore `chlorose` au ②/③ → retrait C# au tronçon ③). Les
#       marques ÉVÉNEMENTIELLES (maladie/gel/grele, décroissantes) arrivent au ②.
# 0.5.2 (mort par stress chronique ① + signe ③) : nouvelle cause `ombre` (carence
#       lumineuse chronique, étiolement) dans la LISTE `leaf_symptoms` — miroir du
#       dégât `shade_stress_damage` (shade_memory → santé). Extension de DONNÉES
#       (liste de causes ouverte), pas de schéma : la vue ignore une cause inconnue
#       (tolérance pré-0.5.2). À FAIRE côté C# : mapping couleur+texture du cas
#       « ombre » dans PlantRenderer (dette vue, hors moteur Python).
# 0.5.3 (plasticité ⑤, signe d'acclimatation P3) : nouvelle cause `acclimatation`
#       (durcissement plastique visible — feuillage coriace/glauque/cireux) dans la
#       LISTE `leaf_symptoms`. RÉPONSE, pas dégât : intensité = la plus forte
#       sur-expression des gènes adaptogènes, en rampe [EXPR_MIN, EXPR_MAX] de la
#       dynamique d'expression (sim/semiologie.acclimatation). Extension de DONNÉES
#       (liste de causes ouverte), pas de schéma : la vue ignore une cause inconnue
#       (tolérance pré-0.5.3). Détecteur = lecture pure (hors _PLANT_ATTRS du golden)
#       → golden NEUTRE (espèces du smoke sans stress vécu ⇒ expression = EXPR_MIN ⇒
#       aucun signe). Côté C# : teinte glauque dans ColorantTints (PlantRenderer).
# 0.5.4 (bancs d'essai ⑤, sélecteur Godot) : commande `list_bancs` → `{bancs:
#       [...]}` = `sorted(BANCS)`, le registre des bancs d'essai. AUCUN moteur
#       requis (lecture du registre) → appelable avant `init`, sert à PEUPLER le
#       menu Godot (le C# ne duplique pas les noms : Python reste source unique,
#       un menu périmé = le piège D47). Pur ajout de commande lecture-seule →
#       golden NEUTRE. Un vieux binaire pré-0.5.4 répond « commande inconnue » →
#       SimBridge.ListBancs() renvoie [] → le sélecteur retombe sur full/smoke.
# 0.5.5 (rendu feuillage ⑤, croissance progressive — 1er tronçon au pont) : le
#       miroir C# du segment (`record struct Segment`, core/PlantStructure.cs)
#       LIT désormais `age_weeks` du snapshot de structure, qui pilote côté vue le
#       facteur `leafGrowth ∈ [0,1]` (la jeune feuille grandit sur ~1,5 sem, E1).
#       ⚠️ Aucun changement de sérialisation Python : `age_weeks` est DÉJÀ émis par
#       `Segment.to_dict()` (plants/base/stades.py) dans `structure_to_dict()` —
#       on ne fait que le CONSOMMER côté C# (champ jusqu'ici ignoré au parse).
#       TRANSPORT pur (donnée déjà calculée par la morphogénèse) → golden NEUTRE.
#       Champ tolérant côté vue (un snapshot pré-0.5.5 émet déjà la clé ; un binaire
#       plus vieux qui ne l'émettrait pas → leafGrowth = 1 par défaut, pas de pop-in).
# 0.5.6 (rendu feuillage ⑥, chute + litière — DERNIER tronçon du sprint) : le bloc
#       `litiere` par tuile gagne un 5ᵉ champ par plot → `[r, c, tissu_dominant,
#       masse, age_sem]`. `age_sem` = ÂGE MOYEN pondéré par la masse des parcelles
#       de SURFACE (état de décompo, semaines depuis dépôt), donnée DÉJÀ calculée
#       par le moteur (`Parcelle.age_sem`) → simple TRANSPORT, golden NEUTRE. La vue
#       rend la litière de FEUILLES (tissu `feuille`) en SILHOUETTES d'espèce
#       (LeafLitterLayer, repli Elliptique car l'espèce d'origine N'EST PAS traçable
#       côté moteur — la Parcelle est typée par tissu, pas par espèce, §6.3) et
#       DÉRIVE leur teinte morte/sèche vers le sol ∝ age_sem (assombrir/désaturer
#       jusqu'à fondre dans l'humus). L'abscission « casse au pétiole » = pur fait de
#       rendu (la feuille cesse d'être peinte sur la plante, pas de moignon brun) ;
#       aucun champ neuf requis pour ça. Schéma ÉTENDU (4 → 5 éléments) : un binaire
#       pré-0.5.6 émet 4 éléments → la vue retombe sur age_sem = 0 (litière fraîche,
#       lecture tolérante). Champ optionnel côté vue.
# 0.5.7 (pots/bacs ④, mobilité + snapshot conteneurs) : nouveau bloc `containers`
#       au snapshot — liste des pots/bacs posés par le joueur (index implicite =
#       `target.container`). Par conteneur : id/kind/substrat/volume/mobile/
#       fond_ouvert/rows/cols, position monde x_cm·y_cm (que `deplacer_pot` change),
#       `plants` (forme compacte espèce/position/structure/fruits/symptômes pour la
#       future vue ⑥) et `eco_summary` (scalaires HUD du mini-sol au plot 0,0). Plus
#       3 verbes de la commande `action` : `poser_pot` / `poser_bac_culture` (pose
#       par POSITION monde, coût MODÉRÉ — le bac de CULTURE est distinct du bac à
#       COMPOST `poser_bac` de ⑤), `deplacer_pot` (déplace un pot par index, coût
#       Vigueur JOUEUR seule, refus si immobile/bac, AUCUN choc plante — philo #2) et
#       `planter_conteneur` (place une plante du banc-graines DANS un conteneur). PURE
#       extension de DONNÉES (bloc neuf) + commandes neuves → golden NEUTRE : le smoke
#       ne pose AUCUN conteneur → `containers: []`. Un binaire pré-0.5.7 ignore le
#       bloc et répond « verbe inconnu » aux 3 gestes (tolérance pré-0.5.7). VUE C#
#       différée (tronçon ⑥, Option B) : seul le moteur Python est branché ici.
# 0.5.8 (mycélium ④, faune fongivore + carpophores) : nouveau bloc `carpophores`
#       au snapshot — liste CREUSE par tuile des champignons VISIBLES `[[r, c,
#       x_frac, y_frac, densite], …]`, échantillonnés du champ `mycelium` par
#       `sample_carpophores` (PERCEPTION pure, aucun état moteur, comme les sprites
#       macro). Apparaissent en automne, sol humide, réseau dense → liste VIDE hors
#       saison / mycélium nul. PUR ajout lecture-seule → golden NEUTRE (les
#       carpophores ne touchent AUCUN champ). En PARALLÈLE, côté moteur (hors pont) :
#       le champ `mycelium` gonfle une fraction du détritivore du sol (`lombric`,
#       collemboles fongivores) via `signal_fn=_mycelium_signal` (knob FONGIVORE_GAIN)
#       — interconnexion champignon ↔ faune (§1.1), terme ADDITIF, mycelium=0 ⇒
#       neutre. Re-figeage MAÎTRISÉ du golden de POPULATION (faune touchée), pas du
#       smoke écologique (la faune n'entre pas dans son hash). VUE C# différée (⑥).
# 0.5.9 (mycélium ⑥, vue : tas colonisé) : chaque structure du bloc `structures`
#       gagne `colonisation` ∈ [0,1] (degré d'habitation fongique du tas, 0 pour la
#       ruche), à côté de `compost_mur`/`contenu`/`essaim`/`miel`. La vue ⑥ en tire le
#       VOILE FONGIQUE (filaments blancs) sur le bac/pile (§3.3). État DÉJÀ tické par
#       `tick_structures` (⑤) → simple TRANSPORT lecture-seule, golden NEUTRE (le smoke
#       ne pose aucune structure → bloc inchangé). Champ optionnel côté vue (tolérance
#       pré-0.5.9 → 0 = pas de voile). `epandre` 2 clics (UX source→cible) N'EST PAS un
#       incrément de protocole : le verbe accepte DÉJÀ {tile, structure, r, c} (0.3.5),
#       seule la VUE change (2 temps de désignation). Aucun autre champ ne bouge.
# 0.5.10 (météo→champs ⑤, interconnexions + voix + pont) : nouveau bloc
#       `condensation` au snapshot — liste CREUSE par tuile `[[r, c, rosee, givre],
#       …]` des plots ayant porté de la rosée LIQUIDE ce matin (`eco.rosee_last`) ou
#       du GIVRE accumulé (`eco.givre`, gelée blanche). La vue Godot en tire les
#       gouttes scintillantes / le givre blanc (rendu C# = dette D24). Plots secs OMIS
#       (liste creuse comme `litiere`/`alarme`). PUR ajout lecture-seule → golden
#       NEUTRE pour le pont (le pont ne réinjecte rien). En PARALLÈLE, côté moteur
#       (hors pont, golden léger ANNONCÉ) : la rosée RELIE le vivant — la faune du
#       matin (limace/cloporte) est ABREUVÉE (bump d'habitat ∝ rosée, `population.py`)
#       et une canopée CAPTE la rosée → allège le stress hydrique foliaire
#       (`croissance.py::_update_physiology`). Voix : encyclopédie (concepts `rosee`/
#       `gelee_blanche`), carnet (CONCEPT_DE → météo), pages secrètes (P21/P22). Champ
#       optionnel côté vue (tolérance pré-0.5.10).
# 0.5.11 (UI voix narratives ①, chaîne de maîtrise + 4 voix au pont) : QUATRE
#       commandes READ-ONLY neuves (`carnet`/`encyclopedie`/`pages`/`magazine`) qui
#       relaient VERBATIM le corpus des voix (invariant « Godot bête ») — `carnet`
#       ({filtre} optionnel), `encyclopedie` ({espece}→fiche N1/N2/N3 sinon index),
#       `pages` (ids trouvées + texte, ordre du corpus), `magazine` ({espece}→fiche
#       produit sinon offres). PLUS le verbe `acheter_magazine` de la commande
#       `action` (params.espece, chemin Vigueur unique : gate offre → débit
#       COUT_MAGAZINE → graine en banque ; `result.achete` bool + `bilan`
#       rafraîchi). Enfin la CHAÎNE DE MAÎTRISE qui alimente les voix, 3 hooks HORS
#       tick dans le pont (golden intact) : A `observer` après tick (espèces
#       vivantes + concepts eau/lumière/météo/pollinisation du log), B `detecter`
#       (crédit de palier), C `noter_geste` dans `cmd_action` (imputation du geste à
#       son plot). Palier 3 atteint → révélation d'une page « récompense ». PUR
#       ajout de commandes/verbe + hooks opt-in joueur → golden NEUTRE (le moteur
#       tourne sans serveur). Un binaire pré-0.5.11 répond « commande inconnue » aux
#       4 lectures et « verbe inconnu » à l'achat (tolérance côté vue).
# 0.5.12 (UI voix, retours F5 Nico) : l'OBSERVATION d'une espèce passe du balayage
#       automatique post-tick (toute plante vivante) au SURVOL souris — une plante
#       n'est apprise que si on passe la souris dessus (posture naturaliste). Hook A
#       espèces retiré de `observer_apres_tick` ; NOUVELLE commande `observer`
#       ({species}=nom de classe du snapshot → clé catalogue résolue côté Python,
#       découverte idempotente). Les CONCEPTS (eau/lumière/météo/pollinisation)
#       restent découverts par le vécu (log). PLUS commande `debug` ({op}) pour le
#       F5 : `palier3` (force palier 3 partout → magazine+pages+interprétatif),
#       `observer_tout` (découvre les espèces présentes), `reset` (maîtrise+pages à
#       zéro). Ajout de commandes opt-in joueur → golden NEUTRE. Un binaire
#       pré-0.5.12 répond « commande inconnue » à `observer`/`debug` (tolérance vue).
# 0.5.13 (UI voix, retour F5) : filtre CARNET par espèce (`carnet` accepte
#       `filtre.espece`, clé catalogue) + commande `aide` ({espece} → remèdes des
#       problèmes récents de l'espèce, chacun avec `concept` + `debloque` = concept
#       maîtrisé ≥ seuil ; corpus `sim/aide.py`, « debug d'abord » structuré pour un
#       gating de jeu futur). Ajouts read-only opt-in joueur → golden NEUTRE. Un
#       binaire pré-0.5.13 ignore `filtre.espece` et répond « commande inconnue » à
#       `aide` (tolérance côté vue).
# 0.5.14 (épaisseur de sol ①a, D57) : nouveau champ STOCKÉ `epaisseur_sol` par plot
#       (cm de sol foisonnant au-dessus de la roche-mère) + tick `tick_epaisseur`
#       (relaxation vers une cible bulk-density dérivée des `om_*`, foisonnement de la
#       litière fraîche ∝ 1/(1+K·age_sem), inertie asymétrique monte-vite/descend-lent,
#       érosion). C'est l'expression PHYSIQUE du cycle MO (la matière qui tombe épaissit
#       le sol, tassement/décompo la rognent, humus l'exhausse). Initialisé AU REPOS
#       (`init_eco` : cible sur l'om_stable de fond D56). AUCUN effet en retour ce
#       tronçon (eau/NPK = ①b, relief extrudé = ②) → lu par PERSONNE → golden NEUTRE.
#       Champ exposé au registre `get_field` (overlay debug F6 `fields`) ; pas de
#       nouvelle sérialisation snapshot (l'exposition au pont = tronçon ②). Le save
#       disque du champ suivra le sprint save global (aucun save disque n'existe encore).
# 0.5.15 (épaisseur de sol ①b, D57) : le champ `epaisseur_sol` (①a) AGIT enfin sur
#       l'écologie via DEUX flux du sol (jamais un bonus direct sur la plante, philo #2).
#       (1) RÉTENTION D'EAU (`tick_hydrology`, terme miroir de la rétention soil_memory) :
#       un sol profond garde l'eau, MODULÉ par la composition (`cec_norm_at`) — l'humus
#       compte plus sur sable pauvre que sur argile déjà rétentrice ; asphyxie D39 NON
#       bridée. (2) ACCÈS NPK (`plant_uptake`) : un sol profond met une plus grande part
#       du stock N/P/K à disposition (amplificateur BORNÉ du besoin, patron MYCO_P_BONUS ;
#       à epaisseur=0 → ×1.0 ⇒ jamais pire que le baseline → D41 famine PRÉSERVÉE, Liebig
#       plafonne toujours par le stock réel). Les deux lisent l'épaisseur du tick PRÉCÉDENT
#       (hydro/uptake AVANT `tick_epaisseur` 13b-bis — décalage 1 tick uniforme). Golden
#       RE-FIGÉ ANNONCÉ (deux flux neufs) ; dérive localisée aux plots épais, bornée
#       (test 500 ans anti-emballement : convergence vérifiée). Pas de sérialisation
#       snapshot neuve (l'exposition au pont = tronçon ②, relief extrudé).
# 0.5.16 (épaisseur de sol ②, D57) : le champ `epaisseur_sol` (①a) est enfin EXPOSÉ
#       au snapshot — nouveau bloc `epaisseur` par tuile = grille 2D dense rows×cols
#       en cm (patron `temperature.t_sol`). La vue en extrude un RELIEF iso (le dessus
#       de chaque plot remonte de `epaisseur_cm × PxPerCmZ`) → on VOIT le sol monter
#       (humus qui s'accumule) et descendre (décompo/tassement/érosion), et les objets
#       posés (plantes/litière/macro/structures) sont recalés d'autant. PURE lecture
#       (champ déjà tické par 13b-bis) → golden NEUTRE. Champ optionnel côté vue
#       (tolérance pré-0.5.16 → relief plat). VUE C# = parties B/C de ce tronçon.
# 0.5.17 (hydrologie & marécages ①, altitude) : nouveau champ STOCKÉ `altitude` par
#       plot (cm de micro-relief TOPOGRAPHIQUE du terrain, ≠ `epaisseur_sol` = humus)
#       + son EXPOSITION au snapshot — nouveau bloc `altitude` par tuile = grille 2D
#       dense rows×cols en cm (patron `epaisseur`). Socle géométrique FIXE (aucun tick
#       ne l'écrit ; seuls les gestes creuser/drainer de ⑦ le modifieront), initialisé
#       HÉTÉROGÈNE par `init_eco` sur un canal de hash DÉCORRÉLÉ de l'humus (relief et
#       fertilité ne coïncident pas, philo #3/#7). Support de l'ÉCOULEMENT de l'eau (②,
#       du haut vers le bas) et du relief du terrain (⑧). Lu par PERSONNE ce tronçon
#       (aucun tick, aucun effet) → golden NEUTRE. Champ exposé au registre `get_field`
#       (overlay debug F6) + au snapshot. Champ optionnel côté vue (tolérance
#       pré-0.5.17 → terrain plat). VUE C# (relief altitude) = tronçon ⑧.
# 0.5.18 (grimpantes ⑥, D49 volet A — supports + accroche au pont) : DEUX ajouts
#       lecture-seule. (1) nouveau bloc `supports` par tuile = liste des supports de
#       grimpe POSABLES `[{type ("tuteur"/"treillis"/"pergola"), x_cm, y_cm,
#       height_cm, finesse}, …]` (repère tuile-local, `tile.supports` rempli par les
#       gestes poser_* ④) → la vue en dessine le placeholder procédural (pieu/grille/
#       portique). (2) chaque plante grimpante ACCROCHÉE gagne `support` =
#       `{type, height_cm}` (type ∈ tuteur/treillis/pergola/mur/hote) → la vue en tire
#       l'indice d'accroche + les vrilles (rendu différé RENDU_FEUILLAGE §7/E6, débloqué
#       par la mécanique ①→④). La grimpe elle-même est GRATUITE côté vue : les segments
#       montent/s'affalent déjà dans le snapshot (décision A géométrique) → PlantRenderer
#       les dessine sans code neuf. PURE extension de DONNÉES (blocs/champs neufs) →
#       golden NEUTRE : le smoke ne pose aucun support et n'accroche aucune grimpante
#       → `supports: {tuile: []}` et aucune clé `support` par plante. Un binaire
#       pré-0.5.18 ignore le bloc/champ (tolérance côté vue, comme les bumps précédents).
# 0.5.19 (luxuriance par stratification ⑥, D65 — vue Godot au pont) : TROIS ajouts
#       lecture-seule pour rendre la LUXURIANCE visible. (1) chaque plante gagne
#       `strate` (sol/basse/moyenne/haute/grimpante, strate du stade COURANT),
#       `silhouette` (tapis/rosette/touffe/étalée/dressée/buisson, silhouette_base ③)
#       et `clonal_mode` (none/stolon/rhizome/drageon) — pilotent l'ordre de dessin
#       par strate (couvre-sol SOUS potagère SOUS grimpante), la FORME de la silhouette
#       et l'indice de colonie clonale. (2) nouveau bloc `couverture` par tuile = liste
#       CREUSE `[[r, c, cov], …]` du champ `couverture_sol` (①) au-dessus de
#       COUVERTURE_RENDU_SEUIL → la vue en tire le TAPIS au sol (densité ∝ cov, indice
#       diégétique philo #5). Tous DÉRIVÉS d'un état déjà calculé (strate du stade,
#       descripteur data, champ tické), HORS _PLANT_ATTRS du golden → golden INTACT
#       (le pont ne réinjecte rien). Un binaire pré-0.5.19 n'émet ni ces clés plante ni
#       le bloc `couverture` → la vue retombe sur l'ordre Y-sort seul, silhouette par
#       défaut, pas de tapis (lecture TOLÉRANTE, comme tous les bumps précédents).
# 0.5.20 (équilibre invasion ⑧, D69 — vue Godot du paillage) : DEUX ajouts. (1) le
#       snapshot expose `paillage` par tuile = liste CREUSE `[[r, c, profondeur,
#       nature], …]` des plots mulchés (profondeur > 0 ; nature ∈ paille/brf/aiguilles).
#       La vue en tire le TAPIS de mulch au sol (teinte/texture par matériau, opacité ∝
#       profondeur, MulchLayer). PURE lecture (`eco.paillage`/`eco.paillage_nature` déjà
#       tickés par `tick_paillage`) → golden NEUTRE : le smoke ne paille jamais →
#       paillage=0 partout → liste vide. (2) DEUX verbes neufs au routeur `action` :
#       `pailler` (target plot {tile, r, c}, `params.nature` — dépose du mulch, consomme
#       le stock de la nature, refus en amont si stock vide) et `broyer` (target par
#       POSITION continue {tile, x_cm, y_cm} sur un SQUELETTE — fragmente son bois en
#       BRF au stock). Ces gestes ÉTAIENT déjà dans le moteur (③/④) ; ⑧ les BRANCHE au
#       pont. Un binaire pré-0.5.20 ignore le bloc `paillage` et répond « verbe inconnu »
#       aux 2 gestes (tolérance côté vue, comme tous les bumps précédents).
# 0.5.21 (perf LOD des émetteurs d'ombre ③, D67 — vue Godot au pont) : chaque plante
#       VIVANTE du snapshot gagne `emitteur` ∈ {true, false} = DÉRIVÉ du pouvoir
#       ombrageant (hauteur × rayon canopée × densité foliaire ≥ SHADING_POWER_MIN),
#       miroir EXACT de la métrique de `fields/light.py:compute`. false = semis
#       sous-seuil que le LOD écarte des deux boucles géométriques (reçoit toujours la
#       lumière, n'ÉMET plus d'ombre). La vue teinte ces NON-émettrices sous un toggle
#       debug (F7) → on VOIT qui le LOD retire. PURE lecture d'un dérivé (aucun état
#       moteur neuf, la densité est déjà calculée pour `foliage_density`) → golden
#       NEUTRE. Un binaire pré-0.5.21 n'émet pas la clé → la vue retombe sur `true`
#       (défaut = émettrice, aucune plante teintée ; tolérance comme tous les bumps).
# 0.5.22 (diversité fondatrice ③ — banc d'observation au pont) : chaque plante VIVANTE
#       du snapshot gagne `genes` = dict clé→valeur (arrondi 3 déc.) de son patrimoine
#       génétique (tiré au founder ①/hérité). Sert le SURVOL GÈNES debug (WorldView.
#       Genes.cs, touche G) : la vue relit les gènes de rythme (`vigueur`,
#       `germination_thermique`, `phenologie_florale`) de la plante pointée. PURE
#       lecture d'un état déjà porté par l'instance (`p.genes`) → golden NEUTRE (le
#       snapshot n'est pas figé par test_golden). Nouveau banc montable `init
#       config="diversite_fondatrice"` (64 tournesols à patrimoine propre sur sol
#       catena) — jamais monté pour smoke/full. Un binaire pré-0.5.22 ignore la clé
#       `genes` (dict vide → survol muet ; tolérance comme tous les bumps).
# 0.5.23 (palette de gestes ① — déblocage au pont) : le bloc `player` du snapshot
#       gagne DEUX clés. `gestes_debloques` = liste TRIÉE des verbes OUVERTS pour
#       l'avatar (set de BASE ∪ ce que la maîtrise/les actions ont débloqué, table
#       `sim/actions/deblocage.GESTE_UNLOCK`) → la palette Godot (tronçon ④, colonne
#       gauche D11) n'affiche QUE l'ouvert. `debloques_recents` = verbes ouverts au
#       DERNIER tick par la voie savoir (franchissement de palier), consommé à la
#       lecture → notification diégétique unique. La commande `action` gagne un champ
#       `debloques` (verbes ouverts par un geste DÉCLENCHEUR réussi : poser_bac ouvre
#       composter…). Nouveau geste BRUT `couper` (ancêtre de `tailler`, D12) au
#       catalogue de coûts + sa fiche encyclopédie. PURE lecture/écriture d'un état
#       JOUEUR opt-in (hors tick) → golden NEUTRE (le golden tourne sans serveur, ces
#       clés ne naissent jamais). Un binaire pré-0.5.23 n'émet pas ces clés → la vue
#       retombe sur « tout dispo » (tronçon ④, tolérance comme tous les bumps).
# 0.5.24 (palette de gestes ② — bouture au pont) : nouveau verbe `bouturer` à la
#       commande `action` — geste à 2 TEMPS côté VUE (mémoire des 2 clics dans Godot,
#       serveur STATELESS comme `epandre`/`deplacer_pot`). Un seul appel porte la MÈRE
#       par position continue (`target.x_cm`/`y_cm`, comme tailler) ET le plot cible
#       par `params.r`/`params.c` (2e clic). La façade `sim.actions.bouturer` fait foi :
#       gate d'espèce (`plant_class.bouturable`, flag NEUF défaut False), maturité +
#       vigueur de la mère, coût MODÉRÉ, pose d'un CLONE génétique (patron `clonal.py`,
#       gènes copiés + priming hérité), bouffée de `stress_memory` sur la mère (philo
#       #1/#2). Une bouture réussie pose le marqueur écologique `bouture_spontanee`
#       (voie expérimentale émergente D12 → ouvre `bouturer` par `("evenement", …)`).
#       Nouveau geste `bouturer` au catalogue de coûts + technique `bouture` + fiches
#       encyclopédie (geste + technique) + concept carnet `bouture`→reproduction.
#       PURE extension (geste event-driven hors tick, flag NEUTRE par défaut) → golden
#       NEUTRE (le smoke n'invoque aucun geste, aucune espèce bouturable n'est semée
#       par lui). Un binaire pré-0.5.24 répond « verbe inconnu » à `bouturer`
#       (tolérance comme tous les bumps).
# 0.5.25 (palette de gestes ③ — greffe au pont) : nouveau verbe `greffer` à la
#       commande `action` — geste à 2 TEMPS côté VUE (mémoire des 2 clics dans Godot,
#       serveur STATELESS comme `bouturer`). Un seul appel porte le PORTE-GREFFE par
#       position continue (`target.x_cm`/`y_cm`, cible primaire — il RESTE) ET le
#       GREFFON par `params.scion_x_cm`/`scion_y_cm` (1er clic, MÊME tuile). La façade
#       `sim.actions.greffer` fait foi : gate `peut_greffer` (les deux VIVANTS +
#       `plant_class.greffable` — flag NEUF défaut False, ligneuses fruitières — +
#       même FAMILLE botanique via `species_compatible`), coût ÉLEVÉ, RECOMPOSITION
#       aérien/racinaire (D8 : le porte-greffe adopte la `plant_class` du greffon + ses
#       gènes AÉRIENS, garde ses gènes RACINAIRES + son établissement âge/stade/racines
#       → précocité), greffon CONSOMMÉ (santé 0 + `morte`). DÉTERMINISTE (philo #3 : la
#       reprise est ACQUISE si le gate passe, zéro RNG). Nouveau geste `greffer` au
#       catalogue de coûts (`ELEVE`, objets `greffe`/`greffoir`) + technique `greffe`
#       (dans TECHNIQUES) + fiches encyclopédie (geste `greffer` + technique `greffe`)
#       + concept carnet `greffe`→reproduction (gabarit dédié). Câblé à la voie savoir
#       `("maitrise", "greffe", 1)` de ① (clé posée en ①). PURE extension (geste
#       event-driven hors tick, flag NEUTRE par défaut) → golden NEUTRE (le smoke
#       n'invoque aucun geste, aucune espèce greffable n'est greffée par lui). Un binaire
#       pré-0.5.25 répond « verbe inconnu » à `greffer` (tolérance comme tous les bumps).
# 0.5.26 (palette de gestes ⑤ — macros + persistance du layout) : le bloc `player`
#       du snapshot porte désormais `palette` = {slots, macros} de l'avatar courant
#       (LAYOUT curé + MACROS D1/D5/D10, lecture pure d'un état joueur opt-in). NOUVELLE
#       commande `palette` (write, bornée à l'état joueur comme `observer`/`debug`) :
#       PERSISTE un changement de layout envoyé par la VUE — `msg.slots` (liste de
#       verbes curés, remplace) et/ou `msg.macros` (liste de {nom, sequence}, remplace).
#       La façade `sim.actions.definir_palette` fait foi : chaque macro est VALIDÉE en
#       cohérence de cible (tous les sous-gestes partagent la MÊME famille de cible via
#       `FAMILLE_CIBLE` — un clic unique doit tous les alimenter) AVANT écriture (refus
#       en bloc, transaction). Le MOTEUR ne « connaît » pas les macros : la vue REJOUE
#       la séquence comme N gestes `action` normaux sur la même cible (chacun paie sa
#       Vigueur, philo #1). PURE extension (état joueur opt-in, hors tick, aucun RNG) →
#       golden NEUTRE (le golden tourne hors serveur, aucune clé `palette` créée). Un
#       binaire pré-0.5.26 répond « commande inconnue » à `palette` (tolérance côté vue).
# 0.5.27 (hydrologie & marécages ③, marécage) : nouveau champ STOCKÉ `marais_memory`
#       par plot ∈ [0,1] (intégration lente d'une flaque qui dure, hystérèse d'état
#       `est_marais`) — EFFETS moteur : décompo anaérobie ralentie (→ tourbe émergente)
#       + acidification du pH vers PH_TOURBE. EXPOSITION au snapshot : nouveau bloc
#       `marais` par tuile = liste CREUSE `[[r, c, marais, etat], …]` des plots où la
#       mémoire dépasse MARAIS_OFF (la vue « noircit » le sol ∝ intensité, philo #5).
#       `marais_memory` exposé AUSSI au registre `get_field` (overlay F6). Effets NULS
#       au repos (aucune flaque durable ⇒ marais_memory=0 ⇒ facteurs ×1.0/+0.0) →
#       golden NEUTRE hors banc. Un binaire pré-0.5.27 ignore le bloc `marais` (tolérance
#       côté vue, comme les bumps précédents). VUE C# (sol de marais) = tronçon ⑧.
# 0.5.28 (santé & résilience ④, vitalité continue au pont + vue) : chaque plante
#       VIVANTE (en pleine terre ET en conteneur) gagne DEUX clés lecture-seule au
#       snapshot — `vitalite` ∈ [0,1] (float arrondi 3 déc., 1.0 = sain neuf) et
#       `etat` (str discrétisé : "sain"/"affaibli"/"malade"/"mort", seuils de ①).
#       C'est le DESCRIPTEUR GLOBAL de l'usure de la plante (érosion des stresseurs
#       via `erode()` divisée par la constitution `resilience_base`, convalescence
#       modulée par la vigueur) qui COMPLÈTE les `leaf_symptoms` localisés : la vue
#       C# module la teinte/saturation du feuillage ∝ vitalité (sain = vert plein →
#       affaibli = terne/désaturé → malade = jauni) dans la palette pixel-art
#       (Palette16), en composant avec les symptômes (fond global + marques). PURE
#       lecture d'un état déjà porté par l'instance (`p.vitalite`/`p.etat`, ①) —
#       hors _PLANT_ATTRS du golden → golden INTACT. Un binaire pré-0.5.28 n'émet
#       pas ces clés → la vue retombe sur le mapping par `leaf_symptoms` seul
#       (tolérance côté vue, comme tous les bumps précédents).
# 0.5.29 (allélopathie ⑥, vue : champ au snapshot + indice diégétique) : nouveau
#       bloc `allelopathie` au snapshot — liste CREUSE par tuile `[[r, c,
#       concentration], …]` des plots chargés en allélochimiques (au-dessus du
#       plancher ALLELO_FLOOR de snap-à-0 ; la plupart des plots sont propres →
#       liste courte, patron `alarme`/`couverture`). Lecture DIRECTE de
#       `eco.allelopathie` (champ AMBIANT tous émetteurs confondus, tické par
#       `tick_allelopathie` ①) : la vue en tire l'indice DIÉGÉTIQUE de sol PELÉ
#       sous un émetteur fort (halo sans levée autour du noyer/armoise, philo #5,
#       pas de chiffre). Les champs `allelopathie` ET `autotox` (GridField déclarés
#       aux ① et ④) sont DÉJÀ exposés au registre `get_field` (overlay debug F6
#       `fields`) par l'introspection — aucun ajout de commande. PURE lecture d'un
#       état déjà tické → golden INTACT (le pont ne réinjecte rien ; le golden
#       tourne hors serveur). Un binaire pré-0.5.29 ignore le bloc `allelopathie`
#       (tolérance côté vue, comme tous les bumps précédents).
# 0.5.30 (jardinier automate ⑥, vue Godot) : nouvelle commande `automate`
#       (op ∈ {on, off, objectif, status}) qui MONTE/DÉMONTE le jardinier automate
#       déterministe (paquet `tools.jardinier_auto`) en OPTION F5 et lui pousse des
#       objectifs (geste+quantité+cible) en planification. Quand un automate est
#       actif, il joue ENTRE deux ticks dans `cmd_step_week` (APRÈS tick_semaine,
#       invariant H2 — jamais dans le tick) via les MÊMES façades `sim.actions` que
#       le joueur (philo #2), et le snapshot gagne un bloc OPT-IN `automate` =
#       {actif, profil, trace (N dernières entrées : gestes/impasses/conséquences),
#       objectifs (id/geste/quantité/cible/progression/accompli)}. La vue en tire le
#       journal/impasses + l'onglet objectifs (filtre trace par `objectif_id`).
#       Opt-in STRICT : sans `automate on`, `self._automate` est None → aucun bloc
#       émis, snapshot inchangé, aucun geste joué → golden INTACT (le golden tourne
#       hors serveur ; ce chemin n'existe jamais pour lui). Un binaire pré-0.5.30
#       ignore la commande (erreur pont non fatale) et n'émet pas le bloc → la vue
#       retombe sur « pas d'automate » (tolérance, comme tous les bumps précédents).
# 0.5.31 (acquisition des moyens d'agir ①, gestes manuels) : DEUX verbes neufs à la
#       commande `action`, gestes structurels de BASE à mains nues (gradient
#       `pincer < arracher < couper/tailler`, spec §A) — désignés par POSITION
#       continue comme `tailler` (`target.x_cm`/`y_cm` + `params.cible`
#       apex/branche + `target.segment` optionnel du clic). `pincer` (coût FAIBLE) :
#       régime DOUX du seam (auxine ↓, AUCUN retrait) → débourrement ÉMERGENT au tick
#       (philo #2), rien déposé au sol. `arracher` (coût ELEVE) : régime NET à la main
#       (écime + litière `bois`, MÊME calcul que `tailler`) MAIS appelle `plant.erode`
#       (la déchirure manuelle stresse la plante — DIFFÉRENCIATEUR main/outil, philo
#       #1/#6) et NE rend AUCUNE Vigueur (on jette). Les façades `A.pincer`/`A.arracher`
#       font foi. PURE extension (gestes event-driven, opt-in joueur, hors tick) →
#       golden INTACT (le smoke est une succession sans joueur, ces verbes ne sont
#       jamais appelés). Un binaire pré-0.5.31 répond « verbe inconnu » aux 2 gestes
#       (tolérance côté vue, comme tous les bumps précédents).
# 0.5.32 (acquisition des moyens d'agir ②, sécateur à l'Atelier — CŒUR D82) :
#       verbe neuf `acheter_outil` à la commande `action`, chemin Vigueur UNIQUE
#       sans tuile (`params.outil`, jumeau d'`acheter_magazine`). La façade
#       `sim.outils.acquerir_outil` fait foi : gate l'offre du registre `OUTILS`
#       data-driven + idempotence (outil déjà possédé → pas de re-débit) + débite
#       le `cout_vigueur` + POSE le marqueur `posseder_secateur` (via
#       `marquer_action`) + rouvre la chaîne taille `couper`→`tailler` (via
#       `evaluer_deblocages`) — lève D82 (rien ne posait ce marqueur, toute la
#       famille taille était morte). `result.achete` bool + `bilan` rafraîchi ;
#       les verbes fraîchement ouverts apparaissent dans `player.gestes_debloques`
#       du snapshot (0.5.23). PURE extension (verbe event-driven, opt-in joueur,
#       hors tick) → golden INTACT (le smoke tourne sans joueur, ce verbe n'est
#       jamais appelé). Un binaire pré-0.5.32 répond « verbe inconnu » à
#       `acheter_outil` (tolérance côté vue, comme tous les bumps précédents).
# 0.5.33 (acquisition des moyens d'agir ③, ravitaillement mulch — 2 verbes) : DEUX
#       verbes neufs à la commande `action`, sourçant le mulch qui manquait (lève
#       l'impasse `RAVITAILLEMENT_MANQUANT`). `glaner` (canal 1, target plot
#       {tile, r, c}, patron `becher`) : ramasse la litière de SURFACE tendre du plot
#       (feuille/fleur/herbace/fruit) → crédite le stock nature NEUVE `feuilles`
#       (ajout à `NATURES_MULCH`, profil paille-tendre distinct du BRF) ; refus en
#       amont si sol propre. Coût FAIBLE, geste BASE sans outil. `acheter_materiau`
#       (canal 3, chemin Vigueur UNIQUE sans tuile, `params.materiau`, jumeau
#       d'`acheter_outil`) : gate l'offre du registre `MATERIAUX` data-driven
#       (`botte_paille`) + débite le `cout_vigueur` + crédite le stock de mulch de la
#       nature (import EXTERNE parallèle au magazine, PAS idempotent = consommable).
#       En PARALLÈLE, canal 2 = DONNÉES seules : `ble`/`chanvre` ajoutés à
#       `BANQUE_DEPART` (config `full`) → cultivables tôt → `recolter_paille` alimente
#       le stock. PURE extension (verbes event-driven, opt-in joueur, hors tick ;
#       nature `feuilles` lue seulement par un paillage `feuilles`, jamais au smoke)
#       → golden INTACT. Un binaire pré-0.5.33 répond « verbe inconnu » à `glaner`/
#       `acheter_materiau` (tolérance côté vue, comme tous les bumps précédents).
# 0.5.34 (acquisition des moyens d'agir ④, vue Godot — vitrine Atelier au pont) :
#       NOUVELLE commande READ-ONLY `atelier` → `{outils: [{cle, cout_vigueur,
#       possede}], materiaux: [{cle, nature, dose, cout_vigueur}]}`, la vitrine de
#       l'Atelier de la maison (offre d'OUTILS + MATÉRIAUX à acquérir contre Vigueur).
#       Miroir lecture-seule des verbes d'ACHAT déjà en place (`acheter_outil` 0.5.32,
#       `acheter_materiau` 0.5.33) : la commande relaie les registres `OUTILS`/
#       `MATERIAUX` (offre bornée à la Vigueur) + la possession de l'outil, DÉRIVÉE de
#       `est_debloque(couper)` (⇔ marqueur `posseder_secateur` posé) — aucun état neuf,
#       « Godot bête » : la vue LIT et met en page (AtelierPanel, jumeau du Magazine).
#       PUR ajout de commande lecture-seule (aucun tick, aucune écriture) → golden
#       INTACT (le golden tourne sans serveur, cette commande n'est jamais appelée).
#       Un binaire pré-0.5.34 répond « commande inconnue » → l'Atelier s'affiche vide
#       côté vue (tolérance comme tous les bumps précédents). Côté MOTEUR, les 3 gestes
#       manuels/glanage (`pincer`/`arracher`/`glaner`) sont ajoutés à `GESTES_BASE`
#       (sim/actions/deblocage.py) — ils étaient absents de la table de déblocage, ce
#       qui les GRISAIT à jamais dans la palette Godot ; la spec §A/§C les déclare de
#       BASE (mains nues, amorçables sans outil). No-op golden (set jamais matérialisé
#       hors joueur). AUCUN verbe neuf : les 5 verbes de la vue (`acheter_outil`/
#       `acheter_materiau`/`pincer`/`arracher`/`glaner`) existaient déjà (01-03).
# 0.5.35 (hydrologie & marécages ⑦, gestes de terrassement) : DEUX verbes neufs à la
#       commande `action`, gestes sur le MILIEU au PLOT {tile, r, c} (patron
#       `grelinette`), coûteux en Vigueur et EVENT-DRIVEN (hors tick → golden neutre).
#       `creuser` (coût ÉLEVÉ, technique `terrassement`+`bêche`) : `altitude ← max(0,
#       altitude − CREUSER_DELTA)` (le JOUEUR façonne une CUVETTE → au ruissellement ②
#       l'eau y converge, mare émergente) + `microbiome −= BECHAGE_MICROBIOME_MALUS`
#       (retourner la terre perturbe le sol, comme `becher`). `drainer` (coût MODÉRÉ) :
#       `eau_surface ← 0` (vide la flaque) + `marais_memory *= 1 − DRAINER_ASSECHE`
#       (assèchement forcé — répété, la mémoire repasse sous MARAIS_OFF et l'état marais
#       se lève au `tick_marais` ③). Les façades `A.creuser`/`A.drainer` font foi (coût,
#       bornes des GridField altitude≥0/microbiome≥0/eau_surface≥0/marais_memory≥0).
#       `altitude` cesse d'être purement déterministe : creuser la modifie (hors tick).
#       Les 2 gestes rejoignent `GESTES_BASE` (rustiques à la bêche, dès le 1ᵉ avatar) →
#       palette Godot les propose. PURE extension (gestes event-driven, opt-in joueur,
#       hors tick) → golden INTACT (le smoke est une succession sans joueur, ces verbes
#       ne sont jamais appelés). Un binaire pré-0.5.35 répond « verbe inconnu » à
#       `creuser`/`drainer` (tolérance côté vue, comme tous les bumps précédents). VUE C#
#       (relief creusé, flaque/marais drainés) = tronçon ⑧.
# 0.5.36 (fenêtrage UI T1, sélecteur défilable + filtrable) : la commande
#       `list_bancs` renvoie désormais `{bancs: [{nom, categorie}, …]}` (au lieu
#       d'une liste de noms nus) — la CATÉGORIE = le module thématique d'où vient
#       la fabrique du banc (`bancs.climatique` → "climatique"), DÉRIVÉE par
#       `banc_categorie` (aucune table à resynchroniser). Trié par nom (affichage
#       déterministe). Sert le FILTRE par catégorie du nouveau sélecteur Godot
#       (panneau haut-gauche défilable). Lecture du registre (aucun moteur) →
#       golden NEUTRE (le golden tourne hors serveur ; smoke/full ne sont pas des
#       bancs). Un binaire pré-0.5.36 renvoie des noms nus → SimBridge.ListBancs()
#       les mappe en catégorie "divers" (tolérance, compat binaire gelé).
# 0.5.37 (fenêtrage UI T2, options d'init au montage) : `cmd_init` accepte DEUX
#       champs OPTIONNELS du panneau Paramètres du launcher. `carnet_anticipe: bool`
#       → pose `game_state["options"][player]["carnet_anticipe"]`, lu DÉJÀ par
#       `sim/carnet._reglage_anticipe` (SEUIL_ANTICIPE=1 : le carnet bascule en
#       interprétatif dès palier 1). `encyclo_demarrage: "vierge"|"amorcee"|"fournie"`
#       → amorce des DÉCOUVERTES (palier 1, fiche encyclo niveau 1 seule, PAS le
#       carnet) via le mécanisme EXISTANT `maitrise.decouvrir` : "amorcee" = cultivées
#       de départ (BANQUE_DEPART), "fournie" = tout le catalogue, "vierge"/absent =
#       rien. Champs ABSENTS → aucun effet (smoke/full ne les passent jamais) → golden
#       INTACT. Un binaire pré-0.5.37 ignore silencieusement ces deux champs de
#       `cmd_init` (tolérance : options sans effet, le monde monte quand même).
# 0.5.38 (retours UI/HUD T3, dossier de plante DEBUG) : chaque plante VIVANTE du
#       snapshot gagne TROIS clés lecture-seule pour l'outil de test « dossier de
#       plante » (clic en mode inspection F2 → panneau debug read-only, du rang des
#       overlays F6/F7). `memoires` = dict des 8 intégrateurs lents de stress vécu
#       (shade/drought/asphyxie/cold/infection/wind/root_herbivory/stress ∈ [0,1],
#       l'« histoire compressée » de la plante — il n'existe PAS de chronologie par
#       instance côté moteur, ces scalaires en tiennent lieu) ; `expression` = dict
#       FILTRÉ des facteurs de plasticité ≠ 1.0 (durcissement acquis ; plante non
#       acclimatée → dict vide) ; `age_weeks`/`age_years` (âge dans le stade / total).
#       PURE lecture d'un état DÉJÀ porté par `plants/base/instance.py` (hors
#       _PLANT_ATTRS du golden) → golden INTACT (le golden tourne hors serveur). Un
#       binaire pré-0.5.38 n'émet pas ces clés → le panneau retombe sur les champs
#       absents (lecture tolérante ContainsKey, comme tous les bumps précédents).
# 0.5.39 (mémoire d'inoculum ④, vue Godot) : nouveau bloc `inoculum` par tuile au
#       snapshot = liste CREUSE `[[r, c, famille_dominante, charge_totale], …]` des
#       SEULS plots viciés (dict `eco.inoculum.load` SPARSE → un plot sain n'a aucune
#       entrée, liste courte, patron `marais`/`eau_surface`). Par plot chargé : la
#       famille dont le bucket est le plus lourd (la maladie qui hiverne le plus) +
#       la charge totale toutes familles (`inoculum.total`, sert la niche molène ③
#       et la heatmap F6 « charge pathogène »). PURE lecture d'un champ déjà tické
#       par `tick_decay` (④g) → golden NEUTRE : le smoke ne vicie aucun plot →
#       dict vide → liste vide. Un binaire pré-0.5.39 ignore le bloc (la heatmap
#       `inoculum` retombe sur 0 = sol sain ; tolérance comme tous les bumps).
# 0.5.40 (système de quêtes D79 ⑤, vue Godot du courrier) : nouvelle commande
#       READ-ONLY `courrier` → `lettres` = liste (triée par id) des quêtes du joueur,
#       chacune {id, donneur, texte_lettre, avancement (phrase DIÉGÉTIQUE, jamais un
#       chiffre), accomplie (coche), atteignable (rêve hors catalogue = kiwi, F3)}. Le
#       CHIFFRE exact (progression/condition) n'est joint QUE si `msg.debug` (V2/#5).
#       Ouvrir le panneau ÉVALUE les quêtes d'état sur le snapshot (hors tick, point
#       d'évaluation légitime) mais NE VERSE aucune récompense. En parallèle, le DRIVER
#       des quêtes (arrivée des lettres mûres + clôture d'état + versement idempotent)
#       est câblé dans `step_week` HORS tick (opt-in : le golden tourne hors serveur →
#       jamais appelé → golden intact ; snapshot inchangé, aucun bloc `quetes` sérialisé).
#       Un binaire pré-0.5.40 répond « commande inconnue » à `courrier` (l'onglet
#       Courrier s'affiche vide, inoffensif — tolérance comme tous les bumps).
# 0.5.41 (périphérie D73 ⑦, vue Godot — DERNIER tronçon du sprint) : nouveau bloc
#       OPT-IN `ceinture` au snapshot = les 4 secteurs cardinaux de la périphérie
#       (`cote`, `type`, `essence`, `hauteur_canopee`, `densite_ligneuse`,
#       `souche_memory`, `ligne_eau`, `altitude_relative`, `entaille_cm`, `ouvrage`).
#       C'est la fin de la dette D58·T4 : `DecorLayer.BuildProfile(seed)` CESSE
#       d'être la source du décor et devient un REPLI — la vue consomme désormais la
#       vérité Python, ce qui referme **D92 par le haut** (le hash C# mal brassé
#       donnait 96 % de terrains aux 4 côtés identiques et zéro falaise ; le tirage
#       Python du ① donne 2,7 % / 52 %). Le bloc est ABSENT d'un monde sans ceinture
#       (smoke, bancs thématiques) → snapshot inchangé, repli local côté vue. PLUS
#       **SIX verbes neufs** à la commande `action`, tous ciblant un SECTEUR
#       (`target.cote` ∈ 0..3, granularité D-1) : `abattre`/`receper`/`eteter` (④,
#       gatés par hache/serpe via `GESTE_UNLOCK`) et `endiguer`/`deriver`/
#       `entailler` (⑤). `creuser` N'EST PAS dupliqué : il est routé vers la MARE de
#       bordure quand sa cible porte un `cote` (clic hors jardin), au plot sinon —
#       routage sur la FORME du target, comme `ecraser` (0.3.2). Enfin la ceinture
#       est POSÉE à l'init (`generer_ceinture(seed)`) pour les mondes de JEU (`full`,
#       `propre`) et par le banc `peripherie` (§D) ; `smoke` et les autres bancs
#       restent SANS périphérie (fixtures inchangées). PURE extension (bloc
#       lecture-seule + gestes event-driven hors tick) → golden INTACT : le golden
#       tourne hors serveur et n'a aucune clé `ceinture`. Un binaire pré-0.5.41
#       n'émet pas le bloc (→ `DecorLayer` garde son profil local) et répond « verbe
#       inconnu » aux 6 gestes (tolérance comme tous les bumps précédents).
# 0.5.42 (humectation foliaire ③, geste arroser pied/feuillage) : le verbe `arroser`
#       gagne un champ OPTIONNEL `params.feuillage` (bool, défaut False). False = arrosage
#       AU PIED (comportement STRICTEMENT inchangé, écrit `eco.humidite` seul — le bon
#       geste permacole) ; True = ASPERSION du feuillage (écrit `humidite` COMME au pied
#       **et** pose la carte transiente `eco.aspersion_last`, lue au tick suivant par
#       l'humectation foliaire → mildiou ↑ / oïdium ↓). Coût IDENTIQUE dans les deux modes
#       (§2.5 : le choix est écologique, pas économique — le mauvais geste produit sa
#       CONSÉQUENCE, pas un surcoût). La carte `aspersion_last` est remise à plat CHAQUE
#       tick (`tick_semaine`, APRÈS `_update_physiology`). PURE extension (champ optionnel,
#       geste event-driven hors tick ; carte nulle au repos) → golden INTACT (le smoke ne
#       joue aucun `arroser`). Un binaire pré-0.5.42 ignore `params.feuillage` → arrose
#       toujours au pied (tolérance côté vue, comme tous les bumps précédents).
# 0.5.43 (effondrement météo ④, encart « état du ciel » + couvertures posées au
#       pont) : TROIS blocs lecture-seule neufs au snapshot, tous PURS.
#       (1) `ciel` = agrégat du « ciel de la semaine » (sim/ciel.py, tronçon ②) :
#       {evenement_courant, nebulosite, convergence, signes ([{kind, in_weeks,
#       signs, signed}]), signe_compose ([libellés] perceptifs si un composé
#       catastrophe approche, () sinon), nom_compose (nom du composé « l'hiver de
#       tous les dangers », joint UNIQUEMENT si le palier maîtrise météo ≥ seuil —
#       masque de nommage §4.2 appliqué CÔTÉ MOTEUR)}. L'encart Godot en tire une
#       fenêtre DIÉGÉTIQUE sur le ciel (couleur/nuages/halo/brume qui s'assombrit
#       ∝ convergence, philo #5 : pas de chiffre ni d'icône calendrier). Évalué au
#       front courant (dernière semaine simulée) → les signes portent sur les
#       semaines À VENIR (préavis). (2)+(3) `couvert_pose` et `ombre_pose` = deux
#       listes CREUSES par tuile `[[r, c, dose], …]` des plots abrités par une
#       couverture POSÉE (voile/cloche → couvert_pose ; ombrière → ombre_pose,
#       tronçon ③). La vue en tire les placeholders procéduraux (voile translucide
#       / filet d'ombre, CoverLayer). PURE lecture d'états déjà portés/tickés
#       (fonctions météo pures + champs de milieu alloués paresseusement) → golden
#       NEUTRE : le smoke ne pose rien et le golden tourne hors serveur. Un binaire
#       pré-0.5.43 n'émet pas ces blocs → l'encart s'affiche neutre et aucun
#       placeholder n'est dessiné (tolérance côté vue, comme tous les bumps).
# 0.5.44 (jardin vivant T3, vent en onde) : DEUX ajouts lecture-seule. (1) Sous-bloc
#       `weather.wind = {force, direction, gusts}` — masse d'air de la dernière semaine
#       simulée (`sim.wind.wind_at` + `gust_profile`, PURES) ; `direction` (rad) = D'OÙ
#       vient le vent ; à l'init = calme (force 0). (2) Clé OPTIONNELLE par plante
#       vivante `abri` = facteur d'abri local au plot-foyer (1 = exposé, < 1 abrité,
#       > 1 venturi), lu dans le cache géométrique de `fields/abri.py` ; OMISE tant que
#       le champ d'abri n'a jamais été calculé (jamais forcé, D99). La vue en tire
#       l'onde de flexion des plantes + l'inclinaison de la pluie. PURE lecture →
#       golden NEUTRE. Un binaire pré-0.5.44 n'émet ni l'un ni l'autre → la vue reste
#       immobile (vent nul) et prend abri = 1.0 (tolérance comme tous les bumps).
# 0.5.45 (PERF VUE ②, vie macro) : le bloc `sprites` garde sa FORME
#       (`{tuile: {espèce: [[r, c, x_frac, y_frac, activite], …]}}`, toutes les
#       espèces en clé) mais change de PEINTRE : `peindre_presence` remplace
#       `sample_sprites` + `cap_sprites_global` — 1 individu par espèce présente et
#       par tuile, jusqu'à 3 points chauds de plus, grappes (≤ 6) pour puceron /
#       moustique / cloporte ; lombric et pollinisateurs : listes VIDES. Plus de cap
#       « 4 par plot » (une grappe en compte jusqu'à 6). PURE lecture → golden NEUTRE.
# 0.5.46 (PLANTE ASSEMBLÉE ⑥, légende des signes) : DEUX ajouts rétro-compatibles.
#       (1) `observer` accepte un champ OPTIONNEL `signe` (+ `tile`, `x_cm`/`y_cm`) :
#       la plante survolée porte ce signe visible → note au ledger `kind="signe"`
#       (dédup par espèce, signe, saison), hors tick ; réponse + `signe_note`.
#       (2) `player.appris = {signes: [...], faune: [...]}` au snapshot — signes dont
#       le palier du concept atteint le seuil du carnet interprétatif, bêtes dont le
#       palier atteint ce même seuil (`sim/signes.appris`, LECTURE PURE → golden
#       NEUTRE). Encyclopédie : 8ᵉ type `signe` (fiche ouverte quand appris). Debug
#       `palier3` crédite aussi les concepts des signes et la faune nommée. Un
#       binaire pré-0.5.46 n'émet pas `appris` → la vue reste descriptive. (3) Commande
#       `legende` (lecture seule, statique) : `vu` de chaque signe et de chaque bête.
# 0.5.47 (INFO-BULLE DU VIVANT ①, D110 a·b·g) : ajouts rétro-compatibles.
#       (1) `carpophores` : 6ᵉ champ = rôle local `b`/`r`/`h` (bois frais / racines
#       vivantes / humus, `sim/champignon_role`). (2) `foragers` : 8ᵉ champ =
#       nourriture (`activite` du champ pollinisateur au plot, 2 déc.). (3)
#       `observer` d'une bête ou de `champignon` crédite +1 palier par SAISON neuve
#       d'observation (plafond 3, `sim/signes.crediter_saison`, mémoire
#       `maitrise[joueur]["_saisons_vues"]`) ; jamais une plante. (4)
#       `player.appris.faune` inclut `champignon`. (5) `legende` + `faune_role`,
#       `champignon`, `voix_saine`, `abondance`, `nourriture` (bornes mesurées),
#       `reseau`. Tout hors tick → golden NEUTRE. Un client pré-0.5.47 ignore les
#       champs en plus (tableaux lus par index).
# 0.5.48 (INFO-BULLE DU VIVANT ③) : ajout rétro-compatible. `observer` d'une bête
#       ou de `champignon` renvoie aussi `appris` (forme de `player.appris`, lecture
#       pure) → la vue nomme la bête dès le survol qui franchit le palier. Hors
#       tick → golden NEUTRE.
# 0.5.49 (réglage de test « Vigueur infinie », demande Nico 2026-10-22) : `cmd_init`
#       accepte le champ OPTIONNEL `vigueur_infinie: bool` → pose
#       `game_state["options"][player]["vigueur_infinie"]`, lu par `sim/vigueur.spend`
#       (aucun débit, ratio 1.0). Défaut ON côté panneau Paramètres tant que dure la
#       phase de test. Absent → aucun effet → golden INTACT. Un binaire pré-0.5.49
#       ignore le champ (les gestes coûtent leur prix normal).
# 0.5.50 (LE SOL QUI RESPIRE ①, D111 bilan hydrique) : schéma du snapshot INCHANGÉ,
#       mais le CLIMAT du moteur change (épisodes de pluie toutes saisons → le bloc
#       `weather` porte bien plus souvent « Pluie prolongée »/« Orage » ; rosée sur
#       l'humidité de l'air ; transpiration foliaire saisonnière). Ajout : banc de
#       TEST `pluie_continue` (`init config="pluie_continue"`, pluie forcée chaque
#       semaine via `game_state["pluie_forcee"]`, lue aussi par le bloc `weather`).
#       Golden RE-FIGÉ (annoncé par le kickoff).
# 0.5.51 (LE SOL QUI RESPIRE ②, D111 bois mort) : ajout rétro-compatible. Chaque
#       entrée du bloc `litiere` gagne 2 éléments en fin de tableau : `[r, c,
#       tissu_dominant, masse, age_sem, bois_masse, bois_age_sem]` — masse et âge de
#       la parcelle `bois` du plot (0.0 si aucune), exposés même quand un autre tissu
#       domine, pour que la vue (⑧) dessine la branche tombée et son stade de
#       décomposition. Moteur : les branches élaguées d'un LIGNEUX (`_elaguer`)
#       tombent désormais en litière `bois` (∝ longueur × épaisseur²). Un client
#       pré-0.5.51 lit par index et ignore les 2 éléments. Golden INTACT.
# 0.5.52 (LE SOL QUI RESPIRE ③, D111 règne fongique) : ajout rétro-compatible.
#       Chaque entrée du bloc `carpophores` gagne un 7ᵉ élément : la CLÉ D'ESPÈCE
#       (`fields/fongique.REGISTRE_FONGIQUE`, 13 espèces : pleurote, hypholome,
#       collybie, coprin, rose_des_pres, clitocybe, psilocybe, morille, cepe,
#       amanite_phalloide, amanite_tue_mouches, armillaire, polypore_bouleau),
#       déduite de la NICHE du plot (bois / humus / racines d'hôte). Les carpophores
#       sortent la semaine qui SUIT une semaine de pluie, dans la fenêtre de leur
#       espèce (plus seulement l'automne). Un client pré-0.5.52 lit par index et
#       ignore l'élément. Perception pure → golden INTACT.
# 0.5.53 (LE SOL QUI RESPIRE ⑤, D111 voix des champignons) : ajouts rétro-compatibles.
#       La clé générique `champignon` DISPARAÎT au profit des 13 clés d'espèce
#       (`REGISTRE_FONGIQUE`). (1) `observer` accepte une clé d'espèce fongique (7ᵉ
#       champ du carpophore) : crédit saisonnier par espèce, concept du carnet
#       (saprophytie/mycorhize/parasitisme/sosies), note `fructification` au ledger
#       (lieu optionnel `tile`/`x_cm`/`y_cm`). `observer("champignon")` → no-op.
#       (2) `player.appris.faune` liste les espèces fongiques nommées ; nouvelle clé
#       `player.appris.champignons {clé: {nom, comestibilite}}` (nommées seulement).
#       (3) `legende.champignons {clé: vu}`. (4) encyclopédie : type `champignon` = 13
#       fiches 3 niveaux. (5) `magazine` (offres) + `articles` [{cle, titre, texte}].
#       Pages P43-P47. Hors tick → golden NEUTRE.
# 0.5.54 (LE SOL QUI RESPIRE ⑥, manger un champignon & la vision) : ajouts rétro-compatibles.
#       (1) `action manger` accepte `target.carpophore: [r, c, slot]` (+ `tile`) : effet
#       selon la comestibilité (Vigueur / perte sans mort / vision) ; réponse + `vision`
#       ∈ {null, "vision", "overdose"} et `espece_nommee` (clé si nommée, sinon null) ;
#       le carpophore mangé disparaît du snapshot pour la semaine. (2) Nouvelle commande
#       `parler` {tile, x_cm, y_cm} | {espece, tile, r, c} → `{vision, phrases}` (vide
#       hors vision). (3) `player.vision {active, overdose, fin, reste}`. (4) OVERDOSE :
#       clé `voix {tuile: {plantes, betes, champignons}}` au snapshot. (5) Pendant la
#       vision, `player.appris` / carnet / encyclopédie se lisent au palier transcendant.
#       Hors tick → golden NEUTRE.
# 0.5.55 (LE SOL QUI RESPIRE ⑦bis, bois continu & parasite qui tue) : ajouts rétro-
#       compatibles. (1) entrée `litiere` : + `bois_diam_cm` (index 7, diamètre moyen
#       pondéré par la masse de la parcelle `bois`, 0.0 sans bois). (2) debug
#       `memoires` : + `pourriture_memory` (pourridié du collet). Le moteur change
#       (bois de lisière, décompo par grosseur, pourridié) mais pas la forme du reste.
# 0.5.56 (LE SOL QUI RESPIRE ⑧, vue Godot) : ajout rétro-compatible. Chaque entrée du
#       bloc `carpophores` gagne un 8ᵉ élément : le SLOT du carpophore dans son plot
#       (`[r, c, x_frac, y_frac, densite, rôle, espèce, slot]`) — la vue en tire
#       `target.carpophore [r, c, slot]` pour `manger` (le rang dans la liste ne vaut
#       plus le slot dès qu'un carpophore du plot a été mangé). Perception pure →
#       golden INTACT.
# 0.5.57 (FLUIDITÉ AN 2 ③, pont allégé) : chaque segment du snapshot (plantes du
#       sol ET des conteneurs) PERD `auxin` et `has_bud` (jamais lus par la vue ni
#       par un test du pont) et ses flottants sont ARRONDIS à la précision
#       perceptible : `base`/`length_cm`/`thickness_cm` à 0,01 cm, `dir` à 1e-3
#       (cf. `segments_pont.py`). Plante : `height_cm` à 0,1 cm, `foliage_density`
#       à 1e-3. `x_cm`/`y_cm` de la plante restent PLEINS (clé de diff côté vue +
#       cible des gestes). `structure_to_dict()` (save/tests) inchangé. Réponse
#       an 2 −37 % [n=3 runs]. Perception pure → golden INTACT.
# 0.5.58 (FLUIDITÉ PC ①, instruments) : ajout rétro-compatible. La réponse `init`
#       gagne `python {version, implementation, executable}` (perf.interpreteur) :
#       le rapport de banc de la vue dit quel interpréteur tourne au PC. Hors tick →
#       golden INTACT.
# 0.6.0 (FLUIDITÉ PC LEVIERS ④, pont en delta) : OPT-IN. Une requête `step_week` /
#       `snapshot` / `action` qui porte `"delta": true` (ou `"complet"` = resynchro)
#       reçoit, pour chaque plante du SOL, `pid` + `segd` (opérations recopie / saut /
#       segment littéral avec sa SEMAINE DE NAISSANCE) au lieu de `segments`, `genes`
#       au premier envoi seulement, et au snapshot `delta {complet, disparues}` (cf.
#       `pont_delta.py`). Sans la clé : snapshot complet INCHANGÉ (tests, outils).
#       Conteneurs : format complet. Mineure bumpée = nouveau mode de protocole.
#       Hors tick → golden INTACT.
# 0.6.1 (CASSÉ À L'ÉCRAN ②, D112) : ajouts rétro-compatibles. (d) `fields` sert
#       TOUJOURS `vent`/`lisiere`/`turbulence` au registre ; un champ paresseux
#       encore None répond une grille NEUTRE (0.0 / 0.0 / 1.0) sans être créé (D99).
#       (h) `debug` gagne l'op `carpophore` {tile, r, c, espece=psilocybe} : un
#       champignon pousse au plot pour la semaine affichée (mémoire de perception
#       `carpophores_debug`, même liste que le snapshot et la cueillette) ; réponse
#       = bloc `carpophores` complet. Hors tick, pont opt-in → golden INTACT.
# 0.6.2 (MARE VIVANTE ①, D121) : ajout rétro-compatible. Chaque entrée du bloc
#       `marais` passe de 4 à 6 champs `[r, c, marais, etat, lame, glace]` : `lame` =
#       `eau_surface` brute du plot (3 déc., MÊME sous SEUIL_FLAQUE — le marnage se lit
#       progressivement), `glace` ∈ [0,1] (nouvel état `eco.glace`, prend par nuits de
#       gel, fond au dégel). Un binaire 0.6.1 n'émet que 4 champs → la vue prend lame =
#       ABSENTE (repli : rendu d'avant) et glace = 0. Bloc `eau_surface` inchangé.
#       `glace` n'a aucun effet en retour → golden INTACT.
# 0.6.3 (AUTOMNE VISIBLE ③, D123) : ajouts rétro-compatibles. Chaque entrée du bloc
#       `litiere` gagne un 9ᵉ champ = masse de la parcelle `feuille` du plot, MÊME si un
#       autre tissu domine (0.0 sans feuilles ; les plots vides restent omis). Chaque
#       plante vivante gagne `feuillage` ∈ [0,1] : part de la couronne encore en place
#       (1 avant `semaine_abscission`, baisse linéaire sur CHUTE_SEMAINES, 0 jusqu'au
#       débourrement ; persistants : 1). Le moteur change, lui : le largage s'étale sur
#       la couronne et 4 semaines → golden re-figé.
# 0.6.4 (LISIÈRE NUE ①, D124) : chaque secteur du bloc `ceinture` gagne `floraison`
#       {blanc, jaune} ∈ [0,1] de la semaine, et `colonies` : liste de {u, depth, ru,
#       rd (cm, repère `DecorLayer.EdgePoint`), couleur, graine, butineurs (0..10)}.
#       Lecture pure, géométrie stable, seuls `floraison` et `butineurs` varient.
# 0.6.5 (trèfle dominant ③, D126) : hint `plant.quatre_feuilles` = true, clé présente
#       seulement sur un trèfle adulte à quatre feuilles pas encore cueilli
#       (`sim/quatre_feuilles.py`). Lecture pure.
# 0.6.6 (rapport perf) : `perf_report` gagne `annees` (bilan par an) ; chaque dump gagne
#       `saison`, `meteo`, `temperature` et `sonde` (temps CPU, ramasse-miettes, défauts
#       de page, phases du tick). Lecture pure, clés neuves ignorées par un ancien client.
# 0.6.7 (formes des plantes ②) : une plante d'espèce non migrée gagne `rabattu` (retour à 0 en
#       8 semaines) et `pince` (12 semaines), clés absentes si nulles : la vue montre la coupe
#       sur le port dessiné. Plus `target.segment` pour ces plantes côté vue (repli serveur
#       `params.cible`). Lecture pure, golden neutre.
# 0.6.8 (formes des plantes ⑥) : `support` gagne `dx_cm`, `dy_cm` (appui par rapport au pied,
#       absents pour le mur) : la vue dessine le haricot autour de son tuteur. Lecture pure,
#       clés neuves ignorées par un ancien client, golden neutre.
# 0.6.9 (VERGER VIVANT ③) : chaque fruit gagne `nombre`, les fruits de la cohorte (un site,
#       un âge ; 1 pour les herbacées). `masse` reste celle d'UN fruit ; `fruit_index` vise
#       toujours une cohorte, `manger` en retire un fruit. Clé neuve ignorée par un ancien client.
# 0.6.10 (chronique des espèces ②, D127) : `perf_report` gagne `chronique` = {texte, brut} :
#       vivants/morts par cause/levées de TOUTES les espèces par an + registre non borné des
#       disparitions et retours. `texte` est composé en Python, la vue l'affiche tel quel.
#       Clé neuve ignorée par un ancien client, golden neutre.
# 0.6.11 (zoochorie ④, D42) : verbe `action` neuf `poser_perchoir`, cible {tile, x_cm, y_cm}
#       (tuile-locale). Le bloc `supports` peut porter `type: "perchoir"` (200 cm, fin) ; un
#       ancien client le dessine comme un tuteur (repli). Golden neutre.
# 0.6.12 (ACCÈS AUX GESTES ③, D133) : le bloc `player` gagne `gestes_pressentis` =
#       [{verbe, phrase}] (gestes FERMÉS dont le joueur a entrevu l'existence, calculés à
#       chaque snapshot, jamais stockés — `sim/pressentis.py`) et `familles` = {ordre: [8
#       familles], gestes: {famille: [verbes dans l'ordre d'affichage]}} (statique, `sim/actions/familles.py`). Verbes
#       `action` neufs : `poser_tuteur`, `poser_treillis`, `poser_pergola` (cible {tile,
#       x_cm, y_cm}, comme `poser_perchoir`), `palisser` (plante par position {tile, x_cm,
#       y_cm}), `poser_voile`, `poser_cloche`, `poser_ombriere` (plot {tile, r, c}) —
#       routés par `supports_route.py`, où `poser_perchoir` a déménagé (contrat inchangé).
#       Hérité des tronçons ①② sans bump (à connaître côté vue) : `cmd_atelier.possede`
#       est vrai pour TOUT outil acquis (plus seulement le sécateur) et l'Atelier liste
#       cinq outils de plus (broyeur, pots, tuteurs, greffoir, voile) ; une lettre comblée
#       peut enseigner une technique (récompense `technique`), les gestes ainsi ouverts
#       arrivent dans `debloques_recents`. Limite connue : l'achat d'un outil ne remonte
#       pas `result.debloques` (la façade consomme la liste) — lire `gestes_debloques`.
#       Clés neuves ignorées par un ancien client, golden neutre.
# 0.6.13 (PALETTE & TIROIR ②) : le bloc `player` gagne `paillis_dispo` = [natures de mulch
#       dont le stock couvre au moins un geste `pailler`] (noms triés, AUCUNE quantité).
#       La vue estompe les autres dans la rangée de réglages. Lecture pure de
#       `game_state["mulch_stock"]` (jamais créé par la lecture). Clé neuve ignorée par un
#       ancien client ; absente (ancien serveur) → la vue n'estompe rien. Golden neutre.
#       Et `graines_espece` = {clé de graine: nom d'espèce} pour les lots de `seeds` (la
#       vue teinte la pastille de graine comme l'espèce ; absente → teinte par défaut).
# 0.6.14 (GESTES LISIBLES ①) : trois clés neuves au snapshot, toutes optionnelles côté vue —
#       `traces_sol` = {tuile: [[r, c, x_cm, y_cm, sorte, age], …]} (traces de gestes PAYÉS au
#       point cliqué, tuile-local ; sorte ∈ becher/grelinette/pas/epandre/arroser/creuser ; age
#       en semaines, la vue estompe ; seules les tuiles marquées ; registre moteur
#       `sim/traces_sol.py`, purgé à l'écriture et à l'export, jamais au tick) ;
#       `sol_sec` = {tuile: [[r, c, humidite], …]} (plots sous 0.5, seuil du stress hydrique
#       moteur ; toutes les tuiles, listes vides comprises) ; `volants` = [clés d'espèce de
#       faune qui volent] (la vue ne les propose pas à `ecraser`). Règles : `ecraser` sur un
#       volant est refusé sans dépense ; `deraciner` couche le cadavre (`stade_mort` =
#       "couchee" d'emblée) ; `poser_pot`/`poser_bac_culture`/`deplacer_pot` hors du jardin
#       `[0, 2000]²` sont refusés sans dépense. Les PHRASES de geste ne portent plus de
#       chiffre (quantités en mots, `mots.py`) — `cost`/`gain` restent numériques. Glaner
#       ×2 (stock), miel ×100 à la ruche et ×2 en Vigueur (à l'excès, pour le test).
#       Golden neutre.
# 0.6.15 (GESTES LISIBLES ④) : clé neuve `habitats_auxiliaires` = {tuile: [[slot_id, n], …]}
#       (tiges portant des rondelles `auxiliaire`, n ∈ 1..3 ; toutes les tuiles, listes vides
#       comprises) — la vue dessine l'habitat posé par `favoriser_auxiliaire`. Lecture pure,
#       golden neutre.
# 0.6.16 (GESTES LISIBLES ⑤) : commande neuve `plan_test` {banc} → `plan` = [{verbe, geste,
#       maj, cible, clics}] (plan de test du banc, résolu en points MONDE, lecture pure ; la
#       vue le joue par `action`). Les lignes `geste` du journal de l'automate (bloc
#       `automate.trace`) gagnent `point` = [x_cm, y_cm] TUILE-LOCAL visé, ou null ; les gestes
#       de l'automate laissent leur trace au sol (`traces_sol`) comme ceux du joueur. Clés
#       neuves ignorées par un ancien client, golden neutre.
# 0.6.17 (GÉNÉTIQUE INFINITÉSIMALE ④, D139) : chaque plante NEUVE gagne `F` (consanguinité,
#       0..1, 3 déc.) à côté de `genes` (même règle d'envoi : 1er envoi seulement en delta).
#       Clé neuve de snapshot `caracteres` = {unites: {nom: {unite, libelle, sens}}, ordre: [noms],
#       lignee: {fixee, melangee}} (table constante, `genes_pont.py`) : le survol G écrit
#       chaque gène dans son unité et classe la lignée. Lecture pure, golden neutre
#       (snapshot comparé avant/après : seules `caracteres` et `F` s'ajoutent).
# 0.6.18 (NICHE THERMIQUE ④, D139) : chaque plante vivante (pleine terre et conteneur)
#       gagne `posture_thermique` ∈ [−1, 1] (3 déc. ; < 0 froid, > 0 chaud, 0 confort) et
#       `palier_thermique` ∈ {pendant, violace, froid, gel, effondre, replie, fletri_midi,
#       bords_jaunis, brulure} ou null (feuilles étalées) — `sim/engine/posture_thermique.py`.
#       `leaf_symptoms` peut porter les marques neuves `froid` et `brulure`. La légende
#       (`legende`) et `observer` connaissent les 8 signes thermiques neufs. Clés neuves,
#       golden neutre (snapshot comparé avant/après).
# 0.6.19 (NICHE THERMIQUE ⑤, D139) : chaque plante vivante (pleine terre et conteneur)
#       gagne `plage_thermique` = {gel, froid, chaud, brulure, nuit, feuille} en °C (1 déc. ;
#       `froid` null si l'espèce ne craint pas le froid sans gel, nuit/feuille null avant
#       le 1er tick) — limites EFFECTIVES `PlantInstance.lim_*`, lues par le survol G
#       (debug). Banc neuf `niche_thermique` ; la réponse d'`init` d'un banc de `BANC_WARMUP`
#       porte `warmup` (semaines simulées par la vue avant le 1er dessin). Clés neuves,
#       golden neutre.
# 0.6.20 (CARACTÈRES VIVANTS ⑤, D139) : signes visibles DÉRIVÉS des caractères, jamais
#       les gènes bruts (`sim/signes_caracteres.py`). Plante NEUVE (même règle que
#       `genes`) : `signes_car` = {matite_feuille ∈ [0,1], port ∈ [−1,1] (buisson → flèche),
#       + si fleur colorée : teinte_fleur [°, sat], echelle_fleur (√ taille), contraste_guides
#       ∈ [0,1] ; + si fruitier : echelle_fruit (∛ taille)}. Chaque plante vivante (sol et
#       conteneur) : `rejets` ∈ [0,1] (colonie mûre), `sans_graines` (bool, fécondation
#       < 0,35 de la fanaison à la récolte, `sim/fanaison.py`), `fecondation` = {fec, donne,
#       auto} (survol G, debug). Table `caracteres` : libellés des 20 caractères vivants +
#       `groupes` = [[titre, [noms]]…] (survol G groupé). Log : ligne « 🥀 Fané sans
#       graines » (une par espèce et par an, hors tick) → carnet (concept pollinisation).
#       Concept « comestibilité » à l'encyclopédie (découvert/crédité par les bouchées
#       amères). Clés neuves, golden neutre (snapshot comparé avant/après).
# 0.6.21 (PLANTE VIVANTE ⑥, D140 G) : chaque plante vivante (sol et conteneur) gagne
#       `feuillage_bilan` (part des feuilles portées, bilan carbone ; ≠ `feuillage`
#       phénologique 0.6.3) et `reserves` ∈ [0,1] (part de la capacité). Légende :
#       `voix_bilan` {clairseme, epuise, refait} (info-bulle 1ᵉʳ niveau). Banc neuf
#       `plante_vivante`. Clés neuves, golden neutre (snapshot comparé avant/après).
# 0.6.22 (LISIBILITÉ DU BILAN ②, D141) : aucune clé neuve. Le nom AFFICHÉ d'une
#       plante est `name` (= `cls.name`, français accentué) ; `species` reste le nom de
#       classe, IDENTIFIANT seul. Valeurs changées : clés de `perf.par_espece` et noms
#       de `perf_report.annees[].top` passent au nom affiché (« Consoude », plus
#       « Comfrey ») ; le TEXTE de la chronique aussi (son `brut` garde les clés du
#       catalogue). Golden neutre (snapshot comparé avant/après).
# 0.6.23 (LISIBILITÉ DU BILAN ③) : chaque entrée de `litiere` gagne 2 éléments en fin de
#       tableau : `herbace_masse, herbace_age_sem` (index 9-10, 0.0 sans tiges) — la
#       parcelle `herbace` du plot MÊME sous un autre tissu dominant. La vue
#       (`StrawLitterLayer`) couche des tiges paille qui brunissent vers l'humus. Lecture
#       pure, golden neutre (snapshot comparé avant/après, seuls les 2 champs ajoutés).
# 0.6.24 (STRESS AU BILAN ⑤, D140 G) : chaque plante vivante (sol et conteneur) gagne
#       `cause_bilan` ∈ {dessechee, gelee, racines, age} ou null (`sim/causes_bilan.voix_cause`
#       : ce qui la mine) ; `memoires` gagne `embolie` et `oidium` (dossier debug). Légende :
#       `voix_cause` (textes) et signe NEUF `oidium` (feutrage blanc, `leaf_symptoms`) ;
#       le signe `secheresse` lit aussi l'embolie (reste flétri après la pluie). Carnet et
#       chronique : une mort de famine prend sa cause amont (gel, grêle, maladie, ombre…),
#       le log du moteur est inchangé. Clés neuves, golden neutre (snapshot comparé).
# 0.6.25 (DÉPART DU JARDIN ④, D140 C.4-C.5) : geste NEUF `repiquer` (famille `semis`,
#       cible `conteneur`) — target `{container: idx, tile, r, c}` : la plante vivante du
#       pot descend en pleine terre au centre du plot, avec sa motte (même plante) ; refus
#       sans coût si tuile/plot invalides ou pot vide. Chaque conteneur gagne `interieur`
#       (pot dans l'emprise de la maison : lumière × 0,3, pièce à 17,5 °C) ; `memoires`
#       gagne `racines_coupees` (chevelu perdu au repiquage, refait sur le bilan). Monde
#       `full`/`propre` : 3 godets (tomate, basilic, poivron) dans la maison à
#       l'ouverture → `containers` n'est plus vide à l'init. Golden neutre.
# 0.6.26 (DÉPART DU JARDIN ⑤, D140 C.5) : aucune clé neuve. Monde `full`/`propre` : les
#       godets de la fabrique franchissent la porte `poser_pot` (« posséder vaut avoir
#       posé ») → `gestes_debloques` contient `repiquer`, `planter_conteneur`,
#       `deplacer_pot` dès l'init (et `gestes_pressentis` les perd). Le jardinier
#       automate repique les plants en pot quand les nuits passent la limite de froid
#       de l'espèce, hors fenêtre des gelées tardives (journal : geste `repiquer`,
#       facteur `nuits_douces`). Un plant repiqué est CULTIVÉ (zone `replante`).
# 0.6.27 (RAPPORT PERF ①, D147) : `perf_report` gagne `fenetre` (52 derniers ticks :
#       `toutes`/`propres` = {n, mediane_ms, p95_ms}, `contamines` = nombre, `taille`),
#       `propres` et `contamines` (K=3 chacun, même dump qu'avant). Tick CONTAMINÉ =
#       attente > 25 % de la durée OU charge machine ≥ 85 % (`perf_fenetre.contamine`).
#       `worst` = `propres` (gardé pour la vue d'avant ②). Chaque dump (et `current`)
#       perd `par_espece` au profit de `dominantes` ([[nom, n]] ×3) + `n_especes`.
#       Seuls les records PROPRES s'écrivent dans `perf_dumps/`. Snapshot inchangé.
# 0.6.28 (FENÊTRE MÉTÉO ③, D146 q/x, D54 a) : `player` gagne `fenetre_meteo`,
#       `girouette`, `anemometre` (booléens, lecture des marqueurs). Commande NEUVE
#       `lettre_action {id}` → `{fait, fenetre_meteo, girouette, anemometre}` : le lien
#       d'une lettre sans désir pose son marqueur et clôt la lettre aussitôt. `courrier` :
#       une lettre sans désir encore ouverte porte `action {id, libelle}`. Deux lettres de
#       Gaston (`lettre_ciel_gaston` au palier 1 `météo`, `lettre_anemometre_gaston` au
#       palier 2). `atelier` : la `girouette` n'est offerte qu'une fois `fenetre_meteo`
#       posé. `observer` (survol de plante, `signe` optionnel) peut faire découvrir le
#       concept `météo` (pluie observée, `sim/observation_pluie.py`). `debug` gagne l'op
#       `instruments_meteo` (pose les trois marqueurs). Golden neutre.
# 0.6.29 (ENCART MUET ①, D151) : `ciel` gagne `lisible` (bool, palier météo ≥ 3 —
#       `sim.ciel.LECTURE_PALIER`) ; sous ce palier l'encart n'écrit aucun texte.
#       Ajout rétro-compatible. Golden neutre.
# 0.6.30 (OUTILS INCARNÉS ①, D149) : l'outil devient un OBJET. `player` gagne `outils`
#       (liste {id, lieu ∈ jardin|atelier|main|boite, x_cm, y_cm MONDE, provenance,
#       gestes}) et `gestes_outil` ({verbe: outil tenu exigé}). Commandes NEUVES
#       `saisir_outil {outil}`, `reposer_outil`, `ranger_outil` → `{result: {applied,
#       message, vigueur, vigueur_max, en_main}, snapshot}`. `action` : un geste à outil
#       sans l'outil en main est refusé SANS dépense (`result.refus = "outil_absent"`,
#       `result.outil_requis`). Mondes `full`/`propre` : arrosoir, sécateur, bêche posés
#       au jardin (hash du seed) ; `arroser`/`becher`/`grelinette`/`creuser`/`drainer`
#       restent su d'emblée mais quittent les gestes à mains nues. Smoke et bancs : pas
#       d'outils-objets, aucune exigence. `debug palier3` donne les outils d'office.
#       Golden neutre.
# 0.6.31 (OUTILS INCARNÉS ②, D149) : usure PAR PIÈCE. Chaque entrée de `player.outils`
#       gagne `etat` (liste de mots ⊂ neuf|emousse|rouille|manche_use|manche_casse|
#       sans_manche — ce que la vue lit) et `pieces` ({lame|manche|metal: [0,1]}, DEBUG
#       seulement, jamais en HUD). Toute lame porte aussi `metal`. `action` : manche cassé
#       → refus SANS dépense (`result.refus = "outil_casse"`, `outil_requis`) ; le coût
#       d'un geste à outil monte avec la lame émoussée et la densité du manche ; un
#       arrosoir rouillé livre moins d'eau. Commande NEUVE `affuter {outil}` (outil rangé
#       à l'Atelier) → même réponse que `saisir_outil`. Golden neutre.
# 0.6.32 (OUTILS INCARNÉS ③, D149) : APPENTIS et ATELIER QUI CONSTRUIT. `player` gagne
#       `appentis` (None hors mondes de jeu) = {fagots: [{id, texte, quantite, recettes}],
#       bois_mele, osier (bool : de quoi tresser un panier), feuilles, paniers} — tout en
#       MOTS. `params.garder_bois` (bool, défaut faux = litière comme avant) sur `tailler`,
#       `couper`, `abattre`, `receper`, `eteter` : le bois part en fagot à l'appentis.
#       `glaner` ramasse aussi une brassée de bois mort (bois mêlé) dans les mondes de jeu.
#       Commande NEUVE `construire {recette ∈ manche|panier|tuteurs, lot?, outil?}` → même
#       réponse que `saisir_outil`. Lettre `lettre_vannerie_gaston` (osier à l'appentis),
#       technique `vannerie`. Golden neutre.
# 0.6.33 (OUTILS INCARNÉS ④, D149) : CATALOGUE, COLIS, BOÎTE AUX LETTRES. L'Atelier ne
#       vend plus : `action` `acheter_outil`/`acheter_materiau` → refus sans dépense,
#       `result.refus = "atelier_ne_vend_plus"` ; `atelier` → `{outils: [], materiaux: []}`.
#       `magazine` (sans `espece`) gagne `objets: [{objet, type ∈ outil|materiau,
#       cout_vigueur, rachat}]`. Commandes NEUVES `commander_objet {objet}` et
#       `prendre_colis` (réponse de `saisir_outil`, + `result.pris`). `player.boite` =
#       {drapeau, colis: [{objet, type}]} (None hors mondes de jeu) ; `world` (init) gagne
#       `boite_aux_lettres` = {x_cm, y_cm, cote, chemin: [[x, y], [x, y]]} MONDE (chemin
#       en terre NON simulé ; None hors jeu). `player.outils[*].lieu` peut valoir `boite`.
#       `courrier` marque les lettres lues (drapeau). Golden neutre.
# 0.6.34 (RAPPORT DES GELS ①, D154) : coût d'ÉMISSION de la réponse `step_week`. Le
#       bloc `perf` du snapshot gagne `ms_snapshot_step_prec` (construction du
#       snapshot), `ms_json_step_prec` (mise en JSON) et `octets_step_prec` (longueur
#       de la ligne émise, ASCII, hors « \n ») — valeurs du STEP PRÉCÉDENT (une mesure
#       ne figure pas dans le message qu'elle chronomètre ; None au 1er step).
#       `perf_report` gagne `emission` = {ms_snapshot, ms_json, octets} du dernier
#       step émis. Ajouts rétro-compatibles, golden neutre.
# 0.6.35 (RIVIÈRE & CHEMIN EN SPLATS ①, D155) : MÉMOIRE DE RUPTURE des ouvrages d'eau.
#       Chaque secteur du bloc `ceinture` gagne `ouvrage_rompu` ("endiguer"/"deriver",
#       None = aucun reste) et `annees_depuis_rupture` (années, 0.0 sans reste) : un
#       ouvrage rompu laisse des restes qui s'effacent à 3 ans (placeholder F5) ;
#       reposer un ouvrage les efface. Artefact visuel seul. Ajout rétro-compatible,
#       golden neutre.
# 0.6.36 (INVENTAIRE DES OUTILS ①, D153) : un outil ramassé RESTE SUR SOI.
#       `player.outils[*].lieu` peut valoir `porte` (sur soi, pas l'actif ; `main` =
#       l'actif, au plus un). `player.capacite_outils` (entier : 2, +1 avec un panier)
#       = nombre de cases d'inventaire. `saisir_outil` ne repose plus rien (l'ancien
#       actif passe `porte`) et refuse « les mains pleines » sans Vigueur. Commande
#       NEUVE `poser_outil {outil, x_cm, y_cm}` (point MONDE, 0 Vigueur, même réponse
#       que `saisir_outil`). `ranger_outil` gagne `outil` optionnel (défaut l'actif).
#       `reposer_outil` OBSOLÈTE (gardé). Un geste dont l'outil est porté l'arme
#       (devient actif) ; refus `outil_absent` = outil ni en main ni porté. Le porté
#       ne rouille plus. Golden neutre.
# 0.6.37 (APPENTIS VISIBLE ①, D153 §3) : le lieu rangé des outils `atelier` devient
#       `appentis` (`player.outils[*].lieu`). Monde statique (init) : `world.appentis`
#       = {x0_cm, y0_cm, x1_cm, y1_cm, cote ∈ est|ouest, hauteur_cm} en repère MONDE,
#       pris sur l'emprise de la maison (None hors full/propre). `player.appentis.tas`
#       ∈ vide|maigre|moyen|gros (charge du tas de bois, en mots). `construire` en
#       monde de jeu → refus « il te faudrait un atelier » (Atelier bâti au sprint ③) ;
#       `affuter` à l'appentis. Golden neutre.
# 0.6.38 (FINITIONS INVENTAIRE ①, D163 g) : `init` accepte le champ OPTIONNEL
#       `panier_offert: bool` (réglage de TEST) → en monde à appentis (full/propre),
#       `appentis.paniers ≥ 1` dès l'init → `player.capacite_outils` = 3. Absent ou
#       faux → aucun effet. Golden neutre.
# 0.6.39 (LAMES BORNÉES ②, D165) : `couper` = LE geste de lame du joueur. Accepte
#       `target.segment` (entier, dans la structure, collet protégé ; absent → apex)
#       et `params.garder_bois` ; borné/facturé/nommé par le moteur. Réponse : +
#       `refus` (None | "borne" [0 Vigueur] | "vigueur"), `outil` (lame qui sert ou
#       refuse), `nom` ("tailler" | "couper", ce qui a été fait), `segment` ; `cost`
#       = coût réel (∝ diamètre). `player.gestes_outils` = {verbe: [outils…]} et
#       `player.bornes_outils` = {outil: {diam_max_cm, [diam_ref_cm]}} (statiques) ;
#       `gestes_outil` gardé (verbe → 1ᵉʳ outil). `tailler` retiré de
#       `gestes_debloques`/`debloques_recents`/`gestes_pressentis`/`familles` (route
#       gardée, interne). La maîtrise d'un `couper` crédite la lame réelle. Golden neutre.
# 0.6.40 (GESTES DE MAIN ②, D165 sprint B) : verbe `tirer` (plante par position,
#       `target.segment` optionnel : absent/collet = la PLANTE, sinon la BRANCHE ;
#       `params.force` ∈ [0, 1] numérique, bornée par le moteur). Réponse : + `nom`
#       (indemne|plie|arrache|deracine|casse_collet), `refus` (None | "cible" |
#       "borne" [0 Vigueur] | "vigueur"), `cible` (plante|branche), `force`,
#       `resistance` (fraction de la force max), `segment`, `sonde` ; `cost` = coût
#       réel ∝ F. `params.sonder: true` = lecture PURE (résistance + refus `borne`,
#       aucune dépense, ni maîtrise ni imputation). `pincer` AIMANTÉ : la plante
#       suffit (`params.cible` ignoré), `target.segment` = point d'aimant (collet
#       admis) ; réponse + `nom`, `refus` ("borne" sans dépense | "vigueur"),
#       `segment` = apex réellement pincé. `arracher`/`deraciner` restent routés mais
#       quittent `gestes_debloques`/`debloques_recents`/`gestes_pressentis`/
#       `familles` (`tirer` les remplace ; `pincer`+`tirer` rangés en famille `main`).
#       `player.bornes_main` = {force_max, lignif_tendre, rayon_aimant_cm} (statique).
#       Maîtrise/imputation d'un `tirer` sous le verbe consigné (arracher|deraciner),
#       rien si rien n'a cédé. Golden neutre.
# 0.6.41 (ATELIER BÂTI ①, D153 §4) : commandes `poser_atelier {tile, x_cm, y_cm,
#       orientation}` (point TUILE-local = centre de l'emprise 6×4 plots, orientation
#       0-3 = sud|est|nord|ouest) et `demonter_atelier` ; réponse = celle de
#       `saisir_outil`. `player.atelier` = {permis, perches} + si posé {tile,
#       orientation, face, etat (chantier|bati), rect MONDE}. Lieu d'outil `atelier`
#       (rangé, à l'abri) RÉEL : `ranger_outil` y va si l'Atelier est bâti ; la
#       migration `atelier → appentis` est retirée. Lettre `lettre_atelier_gaston`.
#       Golden neutre.
# 0.6.42 (ATELIER BÂTI ③, vue) : `player.atelier.semaines` (chantier : semaines
#       depuis la pose, la vue choisit sa pose cuite) ; commande `sonder_atelier
#       {tile, x_cm, y_cm, orientation}` → {possible, message, rect?} (verdict de
#       pose LECTURE PURE, pose fantôme) ; `debug_atelier` (debug, Maj+F10 : la
#       lettre de Gaston, puis les perches + le permis). Golden neutre.
# 0.6.43 (INTÉRIEUR APPENTIS ①, D166) : `ranger_outil {outil?, lieu?}` — `lieu`
#       optionnel (`appentis` | `atelier` bâti ; refus en mots sinon, sans Vigueur) ;
#       `player.materiel_possede` = [noms] possédés sans objet incarné (tuteurs,
#       girouette). Golden neutre.
# 0.6.44 (ABRI DE JARDIN ①, D185 §1) : `world.abri` = {x0_cm, y0_cm, x1_cm, y1_cm,
#       cote, hauteur_cm} au pignon OPPOSÉ à `world.appentis` (None hors jeu). Lieu
#       d'outil `abri` : défaut de `ranger_outil` et des livraisons hors colis dans un
#       monde de jeu ; `ranger_outil {lieu: "abri"}` accepté ; `lieu: "appentis"` réservé
#       à la hache (refus en mots sinon). `player.outils` gagne `pierre` (provenance
#       `depart`, lieu `abri`, sans pièces) ; `affuter` exige la pierre au même lieu que
#       l'outil (abri ou atelier) — « il te faudrait une pierre ». Golden neutre.
# 0.6.45 (INTÉRIEUR ATELIER ①, D185 §4-§5) : `affuter {outil, avec?: pierre|meule, q?}`,
#       `construire {…, q?}`, NEUVES `derouiller {outil, q?}` et `huiler {outil, q?}`
#       (`q` ∈ [0, 1], défaut 1 ; réponse de `saisir_outil`). `player.etabli` = {objets:
#       {id: lieu}, angles_deg: {outil: degrés}, emploi: {outil: fin|gros}} ;
#       `player.outils[*].huile` = mot ou None ; `player.appentis` gagne `paniers_qualite`
#       [mots] et `tuteurs_qualite` (mot|None). Au catalogue une fois l'Atelier bâti :
#       meule, etau, brosse, huile_lin, enclumette, lime (→ lieu `atelier`). Emmancher
#       exige l'étau à l'Atelier. Golden neutre.
# 0.6.46 (MINI-JEUX DE L'ATELIER ①, D185 §5) : `player.mains` = {action: {tolerance,
#       sur_possible}} pour affuter_pierre, affuter_meule, emmancher, derouiller, huiler,
#       panier, tuteurs (tolérance 1 → 2,5 : donnée de mini-jeu, jamais affichée).
#       `affuter`, `construire`, `derouiller`, `huiler` acceptent `sur?` (booléen : geste
#       sûr, q = 1 ; refus en mots sans dépense si `sur_possible` est faux). Technique
#       NEUVE `entretien-des-outils`. Golden neutre.
# 0.6.47 (BROUETTE ①, D153 §5) : `construire {recette: "brouette", lot?}` ; `player.outils`
#       gagne `brouette` (lieu NEUF `suit` : elle accompagne le joueur, x_cm/y_cm = son
#       dernier geste, null avant le premier ; pièce `manche` = brancards, provenance
#       `atelier`) et, sur chaque outil, `places` (broyeur 2, sinon 1) ; `capacite_outils`
#       +3 tant qu'elle suit, brancards entiers. `saisir_outil` / `poser_outil` /
#       `ranger_outil` l'acceptent (laisser une brouette chargée : refus en mots). Broyeur
#       saisissable avec elle seule ; sans elle `broyer` marche à 4 m de la machine, sinon
#       `result.refus = "outil_trop_lourd"` + `outil_requis`, sans dépense.
#       `player.appentis.bois_brouette` (booléen) ; `fagots[*].recettes` peut contenir
#       `brouette`. Golden neutre.
# 0.6.48 (EAU DE L'ARROSOIR ①, D153 §6) : `world.puits` = {x_cm, y_cm, rayon_cm} MONDE,
#       centre de la margelle, sur une allée (None hors jeu). `player.outils[*].eau` = mot
#       (`vide` | `bas` | `à moitié` | `plein`), null hors arrosoir. Commande NEUVE
#       `remplir {source: puits|riviere|tonne}` (réponse de `saisir_outil` ; refus en mots
#       sans dépense). `action arroser` consomme une dose ; à vide `result.refus =
#       "arrosoir_vide"`, sans dépense. `poser_atelier` / `sonder_atelier` refusent
#       l'emprise du puits. Golden neutre.
# 0.6.49 (TONNE À EAU ①, D153 §7) : `player.tonnes` = {a_poser, posees, murs} (None hors
#       jeu, détail dans `tonne_pont.py`). Commandes NEUVES `poser_tonne {batiment, facade}`
#       et `vider_tonne {tonne?}` ; `remplir {source: "tonne", tonne?}` marche (coût 1,
#       remplissage partiel possible) ; `construire` prend `couvercle` et `cerclage` avec
#       `tonne?` ; `player.appentis.bois_couvercle` / `bois_cerclage` (booléens). Catalogue :
#       objet `tonne`, type NEUF `a_poser` (aussi dans `player.boite.colis`). Golden neutre.
# 0.6.50 (ÉCONOMIE DE LA VIGUEUR ④, D192 §4) : `player.corps` = {faim, forme, repos}, trois
#       MOTS choisis ici (`corps_pont.py`), aucun nombre ; None si le joueur n'a pas de
#       corps. faim `rassasié` | `un creux` | `affamé` ; forme `rouillé` | `en forme` |
#       `endurci` ; repos `reposé` | `au travail` | `fourbu`. Golden neutre.
# 0.6.51 (SOUS-SOL COMMUN ⑤) : `plants[].nourriture` = {n, p, k}, part de chaque minéral
#       que la plante ressent sous ses racines, 0 à 1, arrondie à 3 décimales ; null avant
#       son premier tick ou si elle ne demande rien. Pleine terre et pots (un pot est lu sur
#       sa terre du moment, donc dès l'ouverture). Option d'init NEUVE `sous_sol: true` :
#       ajoute `plants[].parcelles` = [[ligne, colonne], …], cellules de 50 cm du MONDE où
#       la plante puise, hors tuile comprises (pleine terre seulement), et la clé
#       `sous_sol` = [[ligne, colonne, type], …], les cellules hors tuile où va une racine
#       (`allee` | `foret` | `riviere` | `falaise` | `prairie` | `friche`). Sans l'option,
#       ces deux clés sont ABSENTES. Bancs neufs `allee` et `pied_arbre`. Golden neutre.
# 0.6.52 (TROIS PROFONDEURS ⑤) : l'eau du sol en PART DE LA RÉSERVE (0 = vide, 1 = pleine,
#       au-delà = gorgée). Champs `eau_haut`, `eau_milieu`, `eau_fond` de `fields` (au
#       registre, calculés à la demande, 4 décimales) ; clé neuve `eau_haut` du snapshot =
#       {tuile: grille dense rows×cols}, 2 décimales. `sol_sec` CHANGE D'UNITÉ : [r, c, part]
#       des plots sous 0,5 de `eau_haut` (c'était l'humidité brute, 0 à 3).
#       `world.tiles[].profil` = [surface, milieu, fond], natures de sol. `plants[].eau_recue`
#       = part de sa demande d'eau reçue dans la semaine, 0 à 1, 3 décimales, null avant le
#       premier service et en pot ; `plants[].bilan` = sucres gagnés dans la semaine, en
#       semaines d'entretien (négatif : elle vit sur ses réserves), 4 décimales, pots
#       compris ; `plants[].soif_fond` = true si elle a soif (`eau_recue` < 0,6) alors que le
#       dernier étage de terre sous ses racines offre moins de la moitié, ABSENT sinon.
#       `legende.voix_soif_fond` = la phrase à montrer alors. Banc neuf `deux_terres`.
#       Option d'init NEUVE `temps_impose` = {"12": "sec", "25": "pluie", "3": "gel"} : le
#       temps de certaines semaines de l'année, tous les ans ; les autres gardent la météo du
#       jeu. QUELLE SEMAINE : la clé est le `week_in_year` du snapshot qui MONTRE ce temps
#       dans son bloc `weather`, donc le temps de la semaine que le moteur vient de simuler
#       ("12" s'applique à sa semaine 11, "1" à sa semaine 52). `sec` = « Sécheresse », pas
#       une goutte ; `pluie` = « Pluie prolongée » ; `gel` = « Gelée tardive ». Tout le pont
#       suit : `weather`, vent, `signs`, `ciel`. Mal écrite → `ok: false`. Golden neutre.
# 0.6.53 (TROIS PROFONDEURS, correction 1) : option d'init NEUVE `sans_riviere` = true | false :
#       le même jardin, dont les rivières ne prennent ni ne donnent d'eau à leurs bords (ni
#       nappe, ni berge plus humide). Le reste est identique, bloc `ceinture` compris.
#       Absente, null ou false : rien ne change. Tout autre non-booléen → `ok: false`.
#       Le signe `secheresse` d'une plante de pleine terre lit l'eau qui ARRIVE AUX FEUILLES,
#       `eau_recue` × (1 − embolie) : naît sous 0,6, plein à 0,3. Quelques vaisseaux rompus ne
#       le montrent plus une fois la terre mouillée. En pot : inchangé. Golden neutre.
# 0.6.54 (L'AIR QUI SÈCHE ③) : trois genres de plus à `temps_impose` : `beau` = « Beau temps »
#       (rien ne tombe, la petite pluie de fond reste), `canicule` = « Canicule » (7 °C de
#       plus), `vent` = « Tempête ». Une canicule, comme un gel, compte parmi les coups durs :
#       deux semaines de suite et `ciel.signe_compose` s'allume. Option d'init NEUVE
#       `sans_abri` = true | false : pour SÉCHER, terre et plantes, le vent vaut partout celui
#       de la masse d'air (`weather.wind`), comme si rien ne l'arrêtait. Tout le reste est
#       identique, champ `vent` de `fields` et autres effets du vent compris. Absente, null ou
#       false : rien ne change. Tout autre non-booléen → `ok: false`.
#       `drainer` vide aussi l'eau au-dessus de la réserve, en haut et au milieu (`eau_haut` et
#       `eau_milieu` à 1 au plus) ; son message dit ce qu'il a trouvé : une flaque, de l'eau en
#       trop, ou rien. `deriver` sur une eau déjà sous le terrain (`ligne_eau` < 0) passe et
#       coûte toujours, et son message dit que la terre ne sèchera pas davantage. Golden neutre.
# 0.6.55 (NOURRITURE ET RACINES ④) : la terre nourrit sur trois étages, et le pont le dit.
#       Champs `n_milieu`, `n_fond`, `p_milieu`, `p_fond`, `k_milieu`, `k_fond` de `fields`
#       (au registre, 4 décimales), dans l'unité de `n`, `p`, `k`, qui restent ceux du haut.
#       `plants[].racines_etages` = [haut, milieu, fond], la part de ses racines à chaque
#       étage cette semaine, somme 1, 4 décimales, dès l'ouverture ; ABSENTE en pot.
#       `plants[].cause_pourpre` = `froid` | `pauvre`, ABSENTE si la plante n'a pas le signe
#       `pourpre` dans `leaf_symptoms` ; `legende.voix_pourpre` = {froid, pauvre}, la phrase
#       de chacune. Arrivés avec le moteur, sans changer le format : le signe `pourpre` et sa
#       fiche, le gène `profondeur_racines` (1 = l'espèce) dans `plants[].genes`, et son
#       libellé « profondeur des racines », groupe « sol », que le survol G affiche déjà.
#       Bancs neufs `lignees_racines`, `phosphore`, `arrosages`. Golden neutre.
# 0.6.56 (RÉSEAUX FONGIQUES ④) : quatre réseaux de champignons vivent sous terre, le pont les
#       montre. Champs `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite` de
#       `fields` (au registre, 0 à 1, 4 décimales) ; `reseau_bois` est l'ancien `mycelium`,
#       qui reste. `carpophores` : un 9ᵉ champ, la clé du réseau dont sort le champignon
#       (`racines` | `bois` | `humus` | `parasite`), les huit premiers inchangés. Réponse de
#       `becher` : `reseau_coupe` ∈ [0,1], la part de fils blancs que la bêche vient de
#       trancher (le parasite n'y compte pas), 0 sur un refus. Bancs neufs `moutarde_ble`,
#       `moutarde_ble_couvert`, `souches`, `souches_arbres`. Golden neutre.
#       Ajouté au ⑤, sans changer de numéro : `legende.champignon.reseaux` = {racines, bois,
#       humus, parasite}, la phrase qui dit de quoi vit chaque réseau (clé = le 9ᵉ champ).
# 0.6.57 (RAPPORTS COURTS ①) : le rapport dit d'où il vient et tient en une page.
#       `lancement` = {commit, date}, NEUF dans la réponse d'`init` et dans `perf_report` :
#       les 8 premiers caractères du commit chargé en mémoire, « inconnu » hors dépôt, et
#       l'heure locale où le serveur a démarré, « 2026-12-30 11:05 ».
#       `perf_report.chronique` gagne `resume`, le texte d'une page (5 Ko au plus pour 160
#       ans) ; `texte` reste le détail entier. Son `brut` gagne `en_cours` (le bilan de
#       l'année entamée, plus sa `semaine` ; null juste après une clôture) et, dans chaque
#       bilan, `morts_jeunes` (même forme que `morts`, les plantes de moins d'un an).
#       CHANGÉ : la cause de mort `hors_tick` n'existe plus, elle se partage entre `joueur`
#       et `automate`. `perf_report.memoire` = {pic_mo, actuelle_mo, listes : {automate_journal,
#       journal, player_seed_bank}} ; `rss_mo`, partout ailleurs, reste le pic. Golden neutre.
# 0.6.58 (RAPPORTS COURTS ②) : ce que l'epic Sous-sol promet, mesuré pendant la partie.
#       `perf_report.sous_sol` = {texte, brut}, NEUF. `texte` : une page, 4 Ko au plus pour 160
#       ans, en-tête compris. `brut` = {conditions, colonnes, releves}, un relevé par saison
#       (`tools/simserver/sous_sol_mesures.py`). Un fichier de partie, celui que lit
#       `tools/comparer_parties.py`, est {"chronique": chronique.brut, "sous_sol":
#       sous_sol.brut}, les deux tels quels. Golden neutre.
# 0.6.59 (RAPPORTS COURTS ③) : `perf_report` accepte `sans_chronique` (booléen). Vrai : la
#       réponse n'a ni `chronique` ni `sous_sol`, qui pèsent jusqu'à ~3 Mo pour 160 ans
#       [extrapolé de 25 ans] ; les touches C et Z ne les lisent pas. Absent : réponse
#       inchangée. Golden neutre.
# 0.6.60 (RELÈVE DES VIVACES ⑤) : `plants[].cycle` = `vivace` | `annuelle` | `bisannuelle`,
#       toujours, plantes mortes comprises (pas dans `containers`). Un arbre est une vivace.
#       Bancs neufs `touffes_allee` et `menu_ravageurs`. Golden neutre.
# 0.6.61 (D149, les outils du départ à l'abri) : dans `full` et `propre`, l'arrosoir, le
#       sécateur et la bêche s'ouvrent au lieu `abri` (`x_cm`, `y_cm` null), plus au
#       `jardin` ; leur `provenance` passe de `jardin` à `depart`, et la valeur `jardin`
#       n'existe plus. `saisir_outil` les prend dès l'ouverture, comme avant. Le puits, qui
#       évitait les outils posés dehors, peut changer de place dans de rares jardins. Golden neutre.
# 0.6.62 (LIRE SOUS TERRE ①) : trois notes neuves dans la réponse de `carnet`, une fois chacune
#       par joueur : première soif (concept `eau`), premier pourpre (`phosphore`, concept
#       NEUF, avec sa fiche dans `encyclopedie`), premier réseau cassé à la bêche
#       (`mycorhize`). Elles ne sortent jamais du carnet. CHANGÉ : `legende.signes.pourpre.
#       concept` vaut `phosphore`, plus `sol`. Aucune clé neuve. Golden neutre.
# 0.6.63 (LIRE SOUS TERRE ②) : `encyclopedie` gagne quatre fiches à l'onglet `champignon`
#       (`reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite`) et le concept
#       `profondeurs`. Une fiche porte son nom affiché, `titre`, et celui de l'index n'est plus
#       toujours la clé. `debug palier3` ouvre toutes les fiches de concept et de champignon,
#       celles-ci comprises. Golden neutre.
# 0.6.64 (LIRE SOUS TERRE ③) : commande `coupe {tile, r, c}` → `{coupe}`, ce que laissent voir les
#       parois d'un trou : trois étages (`terre`, `eau`, `gorge`, `racines`) et quatre `reseaux`
#       (format : `trou_pont.py`). Parcelle jamais creusée : `coupe` null, `refus:
#       "terre_fermee"`. `creuser` réussi dans une tuile joint la même `coupe` à son `result`.
#       Snapshot : clé `trous` = {tuile: [[r, c], …]}, absente tant que rien n'est creusé.
#       Golden neutre.
# 0.6.65 (LIRE SOUS TERRE, retours de recette) : banc neuf `moutarde_puis_plantain`. Son `init` joue
#       58 semaines, donc répond en ~4 s [VM] ; le premier snapshot est à la semaine 59. Golden neutre.
# 0.6.66 (PETITS CORRECTIFS ③) : jeunes arbres au catalogue, mondes de jeu seulement. `magazine.
#       objets` gagne treize articles `type: "jeune_arbre"`, `objet` = clé d'espèce (`pommier`…),
#       avec la clé `conseil` (phrase), absente des autres articles ; plusieurs commandes de la
#       même espèce sont permises. Colis dans `player.boite` comme les autres. `prendre_colis`
#       pose un pot par arbre près de la boîte : une entrée de plus dans `containers`, `id`
#       `jeune_<espèce>_…`, 200 L, un arbre de deux ans dedans, que `repiquer` met en terre.
#       Golden neutre.
# 0.6.67 (PETITS CORRECTIFS ④) : `trous` du snapshot = {tuile: [[r, c, profondeur_cm, r_tas, c_tas],
#       …]}. Les deux premiers champs n'ont pas bougé. `profondeur_cm` (au dixième) = ce qui reste
#       ouvert, il baisse les semaines mouillées ; `r_tas`, `c_tas` = la parcelle où la dernière
#       pelletée a été posée. Un trou refermé quitte la liste, une tuile sans trou quitte la clé,
#       et la clé disparaît avec le dernier. `creuser` : la terre monte la parcelle voisine
#       (`altitude`), les plantes de la parcelle ont disparu du snapshot. Trois refus neufs, sans
#       Vigueur, la raison dans `message` : gros tronc, fond atteint, aucune place pour la terre.
#       Golden neutre.
# 0.6.68 (PETITS CORRECTIFS ④ b) : chaque trou de `trous` gagne un sixième champ, `mare` (vrai ou
#       faux) : la mare d'ouverture l'a rempli, il en fait partie et ne se comblera plus. Les cinq
#       premiers n'ont pas bougé, mais `r_tas`, `c_tas` peut être plus loin qu'une voisine.
#       `message` de `creuser` le dit. La terre ne va plus jamais dans l'eau. Golden neutre.
# 0.6.69 (PETITS CORRECTIFS ④ c) : verbe `porter_terre`, `target` {tile, r, c} = un tas, `params`
#       {r, c} = l'arrivée sur la même tuile. Une pelletée de 15 cm au plus ; refus sans Vigueur,
#       la raison dans `message`. Il est ouvert avec `creuser` et demande la bêche.
#       Snapshot : clé `tas_de_terre` = {tuile: [[r, c, cm], …]}, absente sans tas ; c'est elle
#       qui dit où il reste de la terre, `r_tas`, `c_tas` de `trous` ne disent que la dernière
#       pelletée. `creuser` sur un tas enlève d'abord le tas : sans rien de plus à creuser, ni
#       trou, ni `coupe`. Un trou gagné par la mare que l'on remonte au-dessus de l'eau
#       repasse `mare` à faux. Golden neutre.
# 0.6.70 (PETITS CORRECTIFS ④ d) : la terre dans la brouette. `porter_terre` accepte `params`
#       {vers: "brouette"} (une pelletée du tas `target` dans la caisse) ou {depuis: "brouette"}
#       (une pelletée de la caisse sur la parcelle `target`, de n'importe quelle tuile). Refus en
#       clair dans `message`, sans Vigueur. L'objet brouette de `player.outils` gagne `terre` =
#       {sortes: {sable: cm, …}, pelletees, libre, mots}, absente sans terre : `pelletees` = places
#       prises, `libre` = places qui restent dans la caisse, `mots` = le mélange dit en clair.
#       `capacite_outils` : +10 avec la brouette (au lieu de +3), moins une par pelletée.
#       Golden neutre.
# 0.6.71 (RÉCOLTE GARDÉE ④) : `player.reserve` = les contenants de l'étagère, [] sans récolte :
#       {id, espece (nom de classe), organe (fruit|brin|pied|moisson), etat (frais|avance|
#       qui_seche|seche|gate), niveau (peu|moyen|plein), texte, verbes, refus}. Un contenant
#       réunit les lots de même espèce et de même état ; `id` = celui à renvoyer. `verbes` = ce
#       qui est possible, `refus` = {verbe: pourquoi pas, en mots}.
#       Commande `reserve {verbe: manger|secher|graines|compost, lot: id}` → même réponse que
#       `saisir_outil`. `manger` et `graines` prennent une pièce, les deux autres tout le contenant.
#       Plante : `brins_pris` = [places de brin vides], clé absente si aucune ;
#       `player.places_de_brin` = {nom de classe: nombre de places}, constant. `recolter` et
#       `manger` acceptent `target.brin` depuis le ①, `target.fruit` aussi.
#       Journal de l'automate : ligne `geste` avec `nombre` (③). Golden neutre.
# 0.6.72 (OUTILS, LES LIMITES ①) : commande `automate {op: rapport}`, automate en marche ou non →
#       {impasses: [{cause, facteur, tuile, nombre}], objectifs: {id: {gestes, resume,
#       resume_premiere, resume_derniere, resume_autres}}}. `gestes` = lignes `geste` des trois
#       dernières années ; `resume` = {"<geste> <résultat>": nombre} pour les plus vieilles ;
#       les deux s'additionnent. Semaines null sans vieux geste ; `resume_autres` =
#       {catégorie: nombre}. Snapshot inchangé. Golden neutre.
# 0.6.73 (OUTILS, LES LIMITES ②) : les graines gardées vieillissent. Snapshot : clé
#       `player.seeds_faibles` = {clé de graine: nombre}, celles de `seeds` qui ont commencé à
#       faiblir ; absente s'il n'y en a aucune. `seeds` n'a pas bougé, mais une graine trop
#       vieille le quitte. Carnet : une note par espèce quand ses graines commencent à faiblir.
#       Option d'init NEUVE `vieillir_graines` = nombre entier d'années, 0 ou plus : toute la
#       banque du joueur prend cet âge à l'ouverture, et ce qui en meurt n'y est plus. Un outil
#       d'essai. Absente, null ou 0 : rien ne change. Autre chose, `true` compris → `ok: false`.
#       Golden neutre.
# 0.6.74 (OUTILS, LES LIMITES, correction 1, DEC-33) : un gâté que personne ne porte au compost
#       quitte `player.reserve` au bout d'un an. D'ici là, son `texte` dit qu'il pourrit et se
#       change en compost, et `id` désigne le plus vieux du contenant. Aucune clé n'a bougé.
#       Golden neutre.
ENGINE_VERSION = "0.6.74"

# Repli pour une espèce absente de REPRO_BY_SEASON (kickoff t6 : « fleur au
# printemps, fruit mûr en été/automne, rien l'hiver ») — raisonnable pour les
# herbacées du catalogue en attendant le VRAI état reproducteur (D19/D33).
DEFAULT_REPRO = {"printemps": "flower", "ete": "fruit_ripe",
                 "automne": "fruit_ripe", "hiver": None}

# Tolérance du match plante-par-position (kickoff t4 §8) : les positions du
# snapshot reviennent telles quelles dans la cible → l'epsilon n'absorbe que le
# bruit de sérialisation JSON (float64 round-trip, en pratique exact).
PLANT_EPSILON_CM = 0.1
