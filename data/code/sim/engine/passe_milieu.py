"""
SYMBIOSE — sim/engine/passe_milieu.py
Première passe du tick, tuile par tuile : étapes 2 (lumière) à 6 (stades).

📖 Pédagogie — pourquoi le tick est coupé en deux passes. Les racines ne s'arrêtent
pas au bord d'une tuile : pour partager l'eau et les nutriments entre TOUTES les
plantes qui explorent une même terre, le prélèvement (étape 8) doit voir toutes les
tuiles à la fois, avec un milieu déjà à jour partout. `tick_semaine` (boucle.py)
enchaîne donc : cette passe sur chaque tuile, puis ce que les racines de toutes les
tuiles donnent et prennent (`apports.py`, `prelevement.py`), puis `_passe_vivant`
(passe_vivant.py) sur chaque tuile.

`PasseMilieuMixin` est hérité par l'`Engine` (boucle.py). L'ORDRE des étapes est la
clé du déterminisme (golden) : ne pas le changer.
"""

from __future__ import annotations
from fields import PRECIP_NORM
from fields.clair import relever_clair


class PasseMilieuMixin:
    def _passe_milieu(self, tile, log: list, *, saison, week_in_year, seed, event,
                      temp_now, nebul, vent_dir, vent_force, pluie_event, hr_air,
                      batis_lum, batis_vent, soif=None):
        """Étapes 2 à 6 d'UNE tuile. `log` = le tampon de la tuile (complété sur
        place) ; les autres valeurs sont celles du tick, communes à toutes les tuiles
        et calculées une seule fois par `tick_semaine`."""
        eco = self._eco(tile)
        log.append(f"  [{tile.tile_id}]")

        # 2. Lumière directionnelle (avant tout le reste). La maison (si posée
        # dans le monde) projette son ombre/albédo dans CETTE tuile selon son
        # offset monde (tronçon 2). Absente → lumière historique inchangée.
        # PÉRIPHÉRIE ② : la `ceinture` (4 secteurs, `game_state["ceinture"]`)
        # ajoute ses lisières boisées/rocheuses comme occulteurs GLOBAUX du même
        # type que la maison — ombre partielle, saisonnalité produite par la
        # géométrie solaire seule. Absente (cas du golden) → inchangé.
        lum_log = eco.tick_light(tile.plants, saison,
                                 house=self.game_state.get("house"),
                                 tile_origin=(tile.origin_x_cm, tile.origin_y_cm),
                                 ceinture=self.game_state.get("ceinture"),
                                 batis=batis_lum)
        log += lum_log

        # 2-bis. Ombrières posées (effondrement météo ③) — ATTÉNUENT la lumière-sol
        #     que `tick_light` vient de recalculer, AVANT la thermique/l'hydrologie
        #     (qui la lisent). Un plot sous ombrière chauffe moins et évapore moins
        #     → mitige canicule/sécheresse PAR LE MILIEU (philo #1). No-op STRICT
        #     sans ombrière posée (`ombre_pose is None`) → lumière-sol bit-identique
        #     → golden NEUTRE.
        eco.appliquer_ombrieres()
        # 2-ter. Le clair au sol, moyenne de belle saison (relève des vivaces ①) : lu au
        #     printemps par les touffes (9e). Ne rend rien à la lumière.
        relever_clair(eco, week_in_year)

        # 2a. Champ d'abri spatial (sprint VENT & ÉVAPOTRANSPIRATION ③, §4) —
        #     APRÈS la lumière (les obstacles/hauteurs sont à jour), AVANT la
        #     thermique/l'hydrologie (qui lisent `eco.vent`). Spatialise la masse
        #     d'air uniforme : un obstacle (maison, plante haute) abrite son sillage
        #     sous le vent, un goulet accélère (venturi). CACHE sur (obstacles,
        #     direction discrétisée) → coût ≈ 0 en régime permanent (§7B). À
        #     `vent_force=0` → champ NUL → évaporation/wind chill inchangés.
        #     PÉRIPHÉRIE ② : la ceinture entre comme obstacle POREUX (φ = 1 −
        #     densité) → réduction du vent moyen LINÉAIRE + `eco.turbulence`
        #     (rafale locale) QUADRATIQUE. Absente → `turbulence` reste None.
        eco.tick_abri(tile.plants, vent_dir, vent_force,
                      house=self.game_state.get("house"),
                      tile_origin=(tile.origin_x_cm, tile.origin_y_cm),
                      ceinture=self.game_state.get("ceinture"),
                      batis=batis_vent)

        # 2a-bis. Champ de LISIÈRE (sprint PÉRIPHÉRIE ③, D73, §4.2) — publie
        #     `eco.lisiere` (gradient d'effet de lisière depuis les bords, porté
        #     par le TYPE de secteur). Groupé ici avec les autres couplages de la
        #     ceinture ; l'appel est MÉMOÏSÉ sur les types de secteurs (quasi
        #     statiques) donc quasi gratuit, et il précède de loin son unique
        #     lecteur (`tick_populations`, vie macro). Sans ceinture le champ reste
        #     None → capacité de charge des guildes bit-identique.
        eco.maj_lisiere(self.game_state.get("ceinture"),
                        tile_origin=(tile.origin_x_cm, tile.origin_y_cm))
        # Colonies de fleurs des bords (LISIÈRE NUE ①, D124) : même patron, lu par
        # la ressource des butineurs dans `tick_populations`.
        eco.maj_fleurs_bord(self.game_state.get("ceinture"), seed, week_in_year,
                            tile_origin=(tile.origin_x_cm, tile.origin_y_cm))

        # 2b. Microclimat de surface T_sol (sprint thermique ①) — APRÈS la
        #     lumière (il la lit), AVANT l'hydrologie (qui lit T_sol). Surchauffe
        #     solaire par plot + inertie ; T_air (champ `temperature`) inchangé →
        #     croissance et gel toujours sur T_air jusqu'aux tronçons ⑤/⑥.
        #     ④ : la nébulosité de l'événement du tick bride le gain solaire.
        eco.tick_thermique(saison, nebul)

        # 2c. Rosée & gelée blanche nocturnes (sprint météo→champs ②, §3) —
        #     ENTRE la thermique (2b) et l'hydrologie (3). Relit le thermomètre
        #     nocturne `t_min_nuit_at` + l'humidité du sol pour déposer la rosée
        #     (>0 °C → `humidite +`) ou accumuler/fondre le givre (≤0 °C → carte
        #     `eco.givre`, fonte différée au réchauffement). Le dépôt est ensuite
        #     drainé/diffusé normalement par l'hydrologie. Émet 💧/❄ (signe
        #     diégétique, philo #5). No-op si aucune condensation → golden-safe ;
        #     les nuits claires/froides du smoke (hiver) en produisent → re-figeage
        #     MAÎTRISÉ (humidité matinale en hausse).
        log += eco.tick_rosee(temp_now, nebul, humidite_air=hr_air)

        # 2d. Couverture du sol (sprint LUXURIANCE ①, D65 §2.1) — SCATTER des
        #     empreintes des plantes BASSES (sol+basse) vers le champ scalaire
        #     `couverture_sol`. Placé ICI, AVANT ses deux lecteurs : l'évaporation
        #     (étape 3 — sol couvert perd moins d'eau) et la germination férale
        #     (succession, étape 13 — couvert dense étouffe les adventices). Un
        #     seul balayage des plantes/tick (jamais un sweep de grille). Tuile
        #     sans plante basse → champ nul → lecteurs neutres. La tuile 2 du golden
        #     porte du Clover → couverture > 0 → RE-FIGEAGE MAÎTRISÉ ANNONCÉ.
        eco.tick_couverture(tile.plants, saison)

        # 2e. Nappe de BERGE (sprint PÉRIPHÉRIE ③, D73, §3.4) — JUSTE AVANT
        #     l'hydrologie, pour que l'eau poussée (ou retirée) par un secteur
        #     `riviere` suive TOUT le circuit existant sans une ligne de plus :
        #     capture du surplus > HUM_CAP en lame de surface (étape 3), puis
        #     ruissellement (3b) et mémoire de marais (3c). Le marécage de berge
        #     ÉMERGE donc, il n'est nulle part scripté. Il n'existe AUCUNE grille
        #     hydraulique hors jardin : c'est une condition aux limites, pas une
        #     rivière simulée. Sans ceinture → no-op strict.
        eco.tick_berge(self.game_state.get("ceinture"),
                       tile_origin=(tile.origin_x_cm, tile.origin_y_cm))
        # 2e-ter. SOURCES ponctuelles (SOL NOURRICIER ④) — même patron que la
        #     berge, en un point : la nappe qui affleure au fond d'une mare
        #     alimente les pores puis la lame ; le marais émerge du circuit.
        #     Aucune source (smoke, bancs) → no-op strict → golden intact.
        eco.tick_source()

        # 2e-bis. ÉROSION de bordure (PÉRIPHÉRIE ⑤, D73, §4.5) — un secteur dénudé
        #     (coupe rase) ou une falaise entaillée dépose ses colluvions sur les
        #     3 premiers plots du bord : `structure_sol` déstructurée, `om_stable`
        #     dilué. Groupé ici avec les autres couplages de ceinture et placé
        #     AVANT l'hydrologie (3), qui lit `structure_sol` pour l'infiltration →
        #     la conséquence est immédiate et lisible. Ce n'est pas un malus mais un
        #     flux de matière : tout le reste (infiltration ↓, asphyxie ↑, uptake ↓)
        #     émerge des lecteurs existants (philo #2). L'érosion CESSE d'elle-même
        #     quand la repousse ramène le couvert ; une entaille de falaise, elle,
        #     ne se referme jamais. Émet 🪨 (signe diégétique, une fois par épisode).
        #     Sans ceinture ni secteur dénudé → no-op strict → golden intact.
        log += eco.tick_erosion(self.game_state.get("ceinture"),
                                tile_origin=(tile.origin_x_cm, tile.origin_y_cm))

        # Égout du toit de l'Atelier, s'il est bâti. Import paresseux, comme dans
        # `tick_semaine` : `sim.atelier_*` remonte à `sim.actions` (cycle au load).
        egout = None
        if batis_vent:
            from sim import atelier_milieu
            egout = atelier_milieu.egout(self.game_state, tile, pluie_event)
        # 3. L'eau sur trois étages (trois profondeurs ②) : pluie → air → descente. La
        #    pluie se décide sur le NOM de l'événement, la soif de l'air sur le temps de la
        #    semaine (`sim/soif_air.py`) × le vent de chaque parcelle, calculé en 2a.
        #    `sans_abri` (option d'`init`, instrument de mesure) : pour SÉCHER, et pour cela
        #    seulement, la masse d'air souffle partout ; `eco.vent` reste celui de l'abri.
        eco.tick_hydrology(semaine=week_in_year, evenement=event.kind, soif=soif,
                           vent_partout=(vent_force if self.game_state.get("sans_abri")
                                         else None),
                           plots_secs=tile.plots_couverts,   # sous l'Atelier : pas de pluie
                           apport_plots=egout)   # égout du toit
        # 3b. Ruissellement latéral (sprint hydrologie & marécages ②) : la lame
        #     d'eau de surface capturée à l'étape 3 (surplus de saturation) dévale
        #     la surface hydraulique (altitude + épaisseur) vers les plots plus bas,
        #     s'infiltre, s'évapore. Double buffer → déterministe. No-op strict tant
        #     qu'aucun plot ne déborde (eau_surface nulle). Re-figeage LARGE ANNONCÉ
        #     (l'eau circule enfin → bilan hydrique par plot modifié aux cuvettes).
        eco.tick_ruissellement()
        # 3c. Marécage (sprint hydrologie & marécages ③) : une flaque qui DURE
        #     intègre `marais_memory` vers 1 (hystérèse d'état). APRÈS le
        #     ruissellement (qui pose la lame de surface) et AVANT décompo/pH,
        #     qui LISENT la mémoire du tick (anaérobie → tourbe, acidification).
        #     No-op strict tant qu'aucune flaque ne dure → golden NEUTRE hors banc.
        eco.tick_marais()
        # 3d. Glace sur l'eau libre (MARE VIVANTE ①) : prend par nuits de gel,
        #     fond au dégel, sur la lame du tick (posée en 3/3b). Lue par la vue
        #     SEULE (bloc `marais` du pont) → aucun effet en retour, golden NEUTRE.
        eco.tick_glace(temp_now, nebul)

        # 4. Décomposition biogéochimique (OM → fertilite, pertes C)
        eco.tick_decomposition()
        # 4b. Maturation confinée des structures posées (⑤B, §5.2). No-op
        #     strict si aucune structure n'est posée → golden NEUTRE.
        eco.tick_structures()

        # 4c. Dérive décennale du pH (sprint physico-chimie ①) — APRÈS la
        #     décompo (elle lit la litière `om_fresh_at`). ⑥ : la présence
        #     d'une rondelle d'amendement sur la tuile pousse la cible —
        #     `chaux` (+) remonte le pH, `soufre` (−) l'acidifie. Présence
        #     binaire signée {−1,0,+1} (philo : on pousse une cible, le sol
        #     répond avec inertie). Aucune rondelle chaux/soufre au smoke →
        #     amend_dir=0 → golden NEUTRE.
        net_amend = (tile.get_rondelle_count("chaux")
                     - tile.get_rondelle_count("soufre"))
        amend_dir = (net_amend > 0) - (net_amend < 0)
        eco.tick_ph(amend_dir)

        # 4d. Dérive lente de la structure du sol (sprint physico-chimie ⑧) —
        #     APRÈS la décompo (elle lit la litière `om_fresh_at` pour le couvert
        #     anti-battance). `pluie_norm` = violence d'impact de l'événement météo
        #     du tick (PRECIP_NORM ; 0 hors pluie frappante → aucune battance). Les
        #     gestes becher/grelinette mutent `structure_sol` ailleurs (en direct).
        pluie_norm = PRECIP_NORM.get(event.kind, 0.0)
        eco.tick_structure(tile.plants, pluie_norm)

        # 4e. Réseau fongique (sprint mycélium & interconnexions ①) — APRÈS la
        #     structure (le champ lit une litière `bois_fresh_at`/humidité/T_sol
        #     déjà à jour ce tick), AVANT la diffusion. Croissance sur le bois
        #     humide non travaillé, déclin au sec/substrat épuisé. Au tronçon ①
        #     les rôles §2 (saprophyte/mycorhize/faune) sont DÉBRANCHÉS : personne
        #     ne lit `mycelium` → aucun effet en retour. Mycélium nul au repos +
        #     pas de bois colonisable notable dans le smoke → golden NEUTRE.
        eco.tick_mycelium()

        # 4f. Allélopathie racinaire (sprint ALLÉLOPATHIE ①) — décroissance
        #     LABILE du champ `allelopathie` (perte spontanée + détox ∝ microbiome),
        #     APRÈS le mycélium, AVANT la diffusion. Le champ est ALIMENTÉ par les
        #     émetteurs via `inject_field` (effets weekly, plus bas). Au tronçon ①
        #     les rôles (germination ②, croissance ③) sont DÉBRANCHÉS : personne ne
        #     lit `allelopathie` → aucun effet en retour. Champ nul au repos + aucune
        #     espèce ne l'émet encore (tronçon ⑤) → golden NEUTRE.
        eco.tick_allelopathie()

        # 4g. Mémoire d'inoculum du sol (sprint mémoire d'inoculum ①) —
        #     décroissance passive des buckets d'inoculum (× INOC_DECAY) rabattue
        #     par le microbiome suppressif. Placé près des autres décroissances de
        #     champs ; l'ordre est SANS IMPORTANCE (personne ne lit `inoculum` ce
        #     tronçon — DORMANT). L'alimentation (2 canaux CONSÉQUENCE) se fait dans
        #     la passe maladie (étape 13, apply_disturbances/deposer_mort). Champ VIDE
        #     au repos (aucun plot infecté) → boucle sparse vide → golden INTACT.
        eco.inoculum.tick_decay(eco)

        # 5. Diffusion spatiale (humidité, fertilité, microbiome)
        eco.tick_diffusion()

        # 6. Avancement stades (conditionné lumière + humidité)
        log += self._avancer_stades(tile, eco, nebul)   # + T_feuille du tick (D139 ③)
