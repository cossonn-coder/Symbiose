"""
SYMBIOSE — sim/engine/passe_vivant.py
Seconde passe du tick, tuile par tuile : étapes 9 (physiologie) à 17 (soil memory),
puis la ligne de résumé de la tuile.

Elle commence quand les racines de TOUTES les tuiles ont fini de prendre et de donner
(étapes 8 et 8b, `tick_semaine`) : physiologie, croissance, mort, reproduction et
succession lisent ce que les racines ont réellement obtenu. Le pourquoi de la
coupe en deux passes est dans `passe_milieu.py`.

`PasseVivantMixin` est hérité par l'`Engine` (boucle.py). L'ORDRE des étapes est la
clé du déterminisme (golden) : ne pas le changer.
"""

from __future__ import annotations
from plants import PLANT_CATALOGUE
from fields import ABSCISSION_MIN, ABSCISSION_MAX, CHUTE_SEMAINES
from fields.apiculture import tick_ruches   # ruches : capture essaim + miel (⑥, §H/§I)
from fields.alarme import tick_alarme       # phéromone d'alarme apienne : décroissance (⑦, §J)
from sim.effects import resolve_plant_turn, apply_disturbances
from sim.reproduction import (is_seed_bearing, child_expression, graine_fertile,
                              find_father, heredite)
from sim.seeds import Seed
from sim.succession import succession
from sim.growth import grow_plant
from sim.grimpe import chercher_support, relais_appui
from sim.clonal import TAMPON as TOUFFES, emettre_ramets
from sim.souche import emettre_rejets_souche   # rejets à la mort (frein_rejets_figuier ②)
from sim.zoochorie import merle_prend   # le merle cueille (zoochorie ④)
from sim.caches import caches_prennent   # geai/écureuil cachent (⑤)
from .calendrier import (SEMAINE_HIVER, est_fin_saison, est_phase_floraison,
                         est_phase_recolte)
from .decompo import deposer_bois_tombe
from .branches import mort_des_branches
from .ceinture_bois import bois_de_lisiere

# Transition hivernale (étape 16) : nombre de semaines, à partir de l'entrée en
# hiver (`SEMAINE_HIVER`), où dormantes et persistantes ralentissent (+stress_memory
# par semaine). 4 = la dose de l'ancienne fenêtre 49-52, déplacée à l'hiver réel.
DUREE_ENTREE_HIVER = 4

# Pont récolte → banque-joueur (D17) : classe → clé catalogue (inverse).
_SPECIES_KEY = {cls: key for key, cls in PLANT_CATALOGUE.items()}


class PasseVivantMixin:
    def _passe_vivant(self, tile, log: list, *, week, week_in_year, saison, seed,
                      nebul, pluie_event, vent_dir, vent_force, gust_peak, is_neige,
                      apports: list):
        """Étapes 9 à 17 d'UNE tuile. `log` = le tampon de la tuile (complété sur
        place) ; `apports` = ceux des effets de floraison et de récolte, complétés ici,
        écrits quand toutes les tuiles ont fini (`apports.py`) ; les autres valeurs sont
        celles du tick, communes à toutes les tuiles et calculées une seule fois par
        `tick_semaine`."""
        eco = self._eco(tile)

        # 9. Mise à jour mémoire physiologique. `nebul`/`pluie_event` (météo du
        #    tick, étape 1 de `tick_semaine`) alimentent l'humectation foliaire (①).
        #    + bilan carbone : famine consignée ici (D140 G ②).
        log += self._update_physiology(tile, eco, nebulosite=nebul, pluie_event=pluie_event)

        # 9a. Brûlure (D139 niche thermique ③) : feuille au jour le plus chaud
        #     (`t_feuille`, posée à l'étape 6) au-delà de `lim_brul` → érosion.
        #     APRÈS la physiologie : l'acclimatation (`heat_memory`) du tick compte.
        log += self._tick_brulure(tile, eco)

        # 9b. Remise à plat de l'aspersion foliaire (sprint HUMECTATION FOLIAIRE ③) —
        #     carte transiente `eco.aspersion_last` posée par `arroser(feuillage=True)`.
        #     APRÈS `_update_physiology` (son SEUL lecteur), PAS avant : le geste
        #     s'applique ENTRE deux ticks (hors tick, invariant H2 — cmd_action /
        #     automate après `tick_semaine`), donc l'aspersion est déjà écrite quand ce
        #     tick démarre ; un reset en TÊTE de tick l'effacerait AVANT que l'humectation
        #     la lise (le geste n'aurait jamais d'effet). En la remettant à plat ICI,
        #     l'aspersion vit exactement le tick qui suit le geste, comme une transiente
        #     (patron `rosee_last`, mais reset côté CONSOMMATEUR car le producteur est
        #     hors tick). `fill(0.0)` écrit des 0 dans un champ que personne d'autre ne
        #     lit → aucun effet de bord ; nul au repos (aucun geste) → golden INTACT.
        if getattr(eco, "aspersion_last", None) is not None:
            eco.aspersion_last.fill(0.0)

        # 9c. Croissance de structure (D29 réorienté). Phototropisme branché
        # (sprint maison, tronçon 3) : l'apex se penche vers le gradient de la
        # lumière-sol du tick (eco.lumiere, déjà recalculée à l'étape 2). Pour
        # une espèce procédurale (Tomato, AppleTree) la structure biaisée nourrit
        # l'empreinte → re-figeage maîtrisé du golden ; les autres restent INERTES.
        # 9c-bis. Accroche des grimpantes (D49 volet A, tronçon ②) — JUSTE avant
        # la croissance : une grimpante libre au-dessus de sa hauteur
        # autoportante cherche un support proche (structures de la tuile + mur
        # maison) et s'y accroche (état persistant). No-op sans grimpante libre
        # concernée ni support compatible → golden NEUTRE (le haricot du smoke
        # est `vrille_volubile`, aucun support posé, mur nu refusé).
        house = self.game_state.get("house")
        for plant in tile.plants:
            if plant.is_alive:
                chercher_support(plant, tile, house)
                relais_appui(plant, tile, house, week)   # HOUPPIER ② : no-op sans `rigidite_tige`
                # D111 ② : les branches élaguées d'un LIGNEUX tombent en litière
                # `bois` sous elles (no-op pour les herbacées / rien d'élagué).
                tombes = grow_plant(plant, seed, week, eco.lumiere)
                if deposer_bois_tombe(plant, tombes, eco) > 1e-4:
                    log.append(f"    🪵 Branche morte tombée {plant.name}"
                               f"@{plant.position}")
        # 9c-ter. Les branches MEURENT (D111 ②bis) : ombre (cladoptose), tempête,
        #     neige, bois sec des arbustes → litière `bois` (même relais que 9c).
        log += mort_des_branches(tile, eco, saison, week, week_in_year, seed,
                                 gust_peak, is_neige)
        # 9c-quater. La LISIÈRE boisée lâche du bois mort sur les plots de bord
        #     (D111 ⑦bis) : flux continu, plus fort l'automne-hiver et en tempête.
        #     Sans ceinture (golden/smoke) → no-op strict.
        log += bois_de_lisiere(tile, eco, self.game_state.get("ceinture"), saison,
                               seed, week, vent_force, gust_peak)

        # 9b. Mortalité réaliste — sénescence + santé dynamique (D27)
        log += self._tick_senescence_health(tile, eco)

        # 9b-bis. Dégât MÉCANIQUE du vent (thigmomorphogénèse, vent ④, §5.2) —
        #     APRÈS la croissance (l'étiolement et le port_trapu du tick sont à
        #     jour) et la sénescence. Lit `eco.vent` (champ d'abri ③) × la risée :
        #     un coup de vent casse le semis ÉTIOLÉ de serre, le semis endurci
        #     (port trapu) encaisse. No-op les semaines calmes → golden NEUTRE.
        log += self._wind_damage(tile, eco, gust_peak)

        # 9d. Floraison RÉELLE (phénologie, arc pollinisation ①). Double porte
        # GDD + photopériode → état floral scalaire `floraison`. INERTE : n'écrit
        # que floraison/gdd_accum et n'émet aucun log → golden NEUTRE. B/C/F
        # liront `floraison` aux tronçons suivants (la « phase floraison » proxy
        # ci-dessous, étape 10, reste en place jusqu'à la reconnexion ②/③).
        self._tick_floraison(tile, eco, week_in_year)

        # 9e. Les touffes avancent (relève des vivaces ①) — APRÈS croissance/sénescence
        # (maturité et feuillage du tick à jour) et le recalcul de `couverture_sol`
        # (étape 2d) : une fois l'an, au printemps, à la vraie vitesse de l'espèce.
        # Une pousse qui passe sous l'allée attend dans le tampon du monde et sort
        # après la boucle des tuiles (`boucle.py`).
        log += emettre_ramets(tile, eco, seed, week,
                              self.game_state.setdefault(TOUFFES, []))

        # 9f. Rejets de souche (frein_rejets_figuier ②) : un arbre mort dont la
        # souche est restée vivante fait partir quelques clones au pied, une fois,
        # hors hiver. Inerte tant qu'aucun ligneux à `rejet_souche` ne meurt.
        log += emettre_rejets_souche(tile, seed, week)

        # 10. Floraison
        if est_phase_floraison(week_in_year, saison):
            log.append("  🌸 Floraison :")
            for plant in list(tile.plants):
                if plant.is_alive:
                    donnes, fl = resolve_plant_turn(plant, tile, self.game_state,
                                                    "floraison")
                    apports += donnes
                    log += fl

        # 11. Récolte
        if est_phase_recolte(week_in_year, saison):
            log.append("  🍎 Récolte :")
            player_bank = self.game_state.get("player_seed_bank")
            for plant in list(tile.plants):
                if plant.is_alive:
                    donnes, rl = resolve_plant_turn(plant, tile, self.game_state,
                                                    "recolte")
                    apports += donnes
                    log += rl
                    # Fraction de biomasse retourne au sol (résidus de récolte)
                    biomass = (plant.current_stage + 1.0) * 0.4
                    deposited = eco.add_necromass(*plant.position,
                                                  biomass, harvested=True)
                    # Pont récolte → banque-joueur (D17) : graines sélectionnées
                    # (génétique préservée). Inerte si aucune banque-joueur
                    # n'est attachée au game_state (ex: main.py).
                    # Plasticité ④ : la graine récoltée EST un descendant → elle
                    # emporte le priming maternel (`child_expression`, atténué par
                    # PRIMING_FRAC). Filtré aux entrées non-neutres → graine d'une
                    # mère non acclimatée = neutre (save lisible).
                    # Graine stérile sous ce climat (figuier, relève ③) → rien.
                    # Fleurs non fécondées (D139 ①b, `fecondation == 0`) →
                    # pas de graine à récolter.
                    if (player_bank is not None and is_seed_bearing(plant)
                            and plant.fecondation > 0.0
                            and graine_fertile(plant.plant_class)):
                        key = _SPECIES_KEY.get(plant.plant_class)
                        if key:
                            expr = {g: v for g, v in child_expression(plant).items()
                                    if abs(v - 1.0) > 1e-9}
                            # D139 ② : la graine récoltée est un DESCENDANT (comme
                            # son priming) → gènes et F par `heredite` : une lignée
                            # de tomates ressemée se fixe, une courge reste brassée.
                            graine = self.game_state.get("seed", 42)
                            pere = find_father(plant, tile.plants, tile, eco,
                                               graine, week)
                            genes, F = heredite(plant, pere, graine, week)
                            player_bank.add(Seed(key, genes, expr, F))

        # 11b. Reproduction génétique (D17+D22) — saison des graines (automne).
        # Anémochorie (⑤, §5.3) : `vent_dir`/`vent_force` décalent le dépôt
        # génétique des espèces à graine ailée SOUS LE VENT (graine voyage).
        if saison == "automne" and est_phase_recolte(week_in_year, saison):
            rlog = self._reproduction(tile, eco, week, vent_dir, vent_force)
            if rlog: log += rlog
            # Fécondation consommée (D139 ①b) : APRÈS le dernier lecteur de
            # l'année (récolte 11 puis reproduction 11b, même tick) → une
            # plante qui ne refleurit pas l'an prochain n'a pas de graine.
            for plant in tile.plants:
                plant.fecondation = 0.0

        # 12. Conflits
        clog = self._resoudre_conflits(tile, eco)
        if clog: log += clog

        # 13. Perturbations écologiques de fond
        seed = self.game_state.get("seed", 42)
        year_fraction = (week - 1) / 52.0
        eco.tick_disturbance(seed, week)
        # vent_dir/vent_force (①) : la maladie fongique (⑥, §5.4) module sa
        # pression par le vent LOCAL (assèchement protecteur, eco.vent ③) et
        # disperse l'inoculum SOUS LE VENT depuis les foyers infectés au vent.
        dlog = apply_disturbances(tile, eco, self.game_state,
                                  seed, week, year_fraction, saison,
                                  vent_dir, vent_force)
        if dlog: log += dlog

        # 13b. Vie macroscopique (D31.1) — champs de population (ravageur,
        # auxiliaire, pollinisateur, vers). CALCULÉS après les champs dont ils
        # dépendent (température, perturbation), mais RIEN dans la santé/les
        # services ne les LIT encore (câblage = D31.2). Aucun log produit
        # → golden INTACT.
        eco.tick_populations(tile, tile.plants, week_in_year)

        # 13b-ter. Puits carnivore → `moustique` (hydrologie & marécages ⑥) —
        # APRÈS tick_populations (le champ `moustique` du tick est à jour) : la
        # Drosera prélève une fraction de la nuée sur son empreinte foliaire → la
        # faune de mare se raréfie localement (flux plante→faune, philo #2), et son
        # azote « interne » (proies) la libère de la faim d'azote via `qi_local`
        # (lecture). Premier couplage PLANTE → champ FAUNE. NEUTRE : aucune Drosera
        # au smoke → boucle vide → digest inchangé.
        clog = self._tick_carnivore(tile, eco)
        if clog: log += clog

        # 13b-bis. Épaisseur de sol visible (D57, ①a) — APRÈS tous les
        # consommateurs de MO du tick (décompo 4, structures 4b, mycélium 4e,
        # populations 13b) : la cible bulk-density reflète ainsi la consommation
        # de la SEMAINE ENTIÈRE (l'épaisseur SUIT la MO, ne la consomme pas). Un
        # éventuel lecteur en retour (l'hydrologie ①b) lira l'épaisseur du tick
        # PRÉCÉDENT → décalage d'1 tick uniforme et déterministe, sans boucle
        # instantanée (préparé pour ①b). Lu par PERSONNE ce tronçon → golden
        # NEUTRE (le champ n'entre dans aucune grandeur du digest/summary).
        eco.tick_epaisseur()

        # 13c. Butineurs déterministes (arc pollinisation §F, tronçon ③) —
        # échantillonnés sur les champs pollinisateurs FRAÎCHEMENT mis à jour,
        # ils marchent de fleur en fleur et déposent le pollen conspécifique
        # dans `pollen_recu` (lu par la nouaison §B au tronçon ④). N'écrit que
        # pollen_recu (hors digest) + eco.foragers (transient), aucun log →
        # golden NEUTRE. À 0 pollinisateur (0 agent), pollen_recu reste 0.
        self._tick_butineurs(tile, eco, seed, week_in_year)

        # 13c-bis. Pollinisation ANÉMOPHILE (sprint VENT ⑤, §5.3) — APRÈS les
        # butineurs (voie entomophile), à côté d'eux : le vent dépose du
        # `pollen_recu` sur les fleurs `wind` ∝ vent local × congénères en
        # AMONT (direction du vent). Voie de nouaison PARALLÈLE, sans insecte.
        # Lit `eco.vent` (champ d'abri ③) et `vent_dir` (masse d'air ①). N'écrit
        # que `pollen_recu` (hors digest), aucun log → golden NEUTRE (aucun
        # fruitier anémophile mûr dans le smoke). Calme → no-op strict.
        self._tick_anemophilie(tile, eco, vent_dir, vent_force)

        # 13d. Ponts de cycle de vie (arc pollinisation §D, tronçon ⑤) — APRÈS
        # les guildes (13b) et les butineurs (13c), ordre §K.2. Ponte/maturation/
        # famine/métamorphose des larves (chenille→papillon, syrphe_larve→syrphe).
        # La chenille s'ajoute à l'herbivorie, la syrphe_larve prédate le ravageur
        # (lus au tick SUIVANT → décalage proie-prédateur). Re-figeage MAÎTRISÉ :
        # à larves=0 (aucun adulte/hors fenêtre), comportement inchangé (§D.6).
        eco.tick_lifecycle_bridges(tile, tile.plants, week_in_year)

        # 13e. Ruches (arc pollinisation ⑥, §H/§I — couche joueur) — APRÈS les
        # guildes (13b) : la capture d'essaim lit le champ `abeille` FRAÎCHEMENT
        # mis à jour, le miel l'intègre via le nectar local. No-op STRICT si
        # aucune ruche n'est posée → golden NEUTRE (§H.3 ; le smoke n'en pose pas).
        tick_ruches(eco, tile, tile.plants)

        # 13f. Alarme apienne (arc pollinisation ⑦, §J) — décroissance hebdo de la
        # phéromone posée par une action directe (écraser une abeille / récolter
        # sans équipement). PUR PUITS lu par le snapshot (Godot anime la piqûre
        # temps réel) : ne touche QUE `eco.alarme`, jamais un champ figé → no-op de
        # fait quand aucune alarme n'est posée (le smoke n'en pose pas) → golden NEUTRE.
        tick_alarme(eco)

        # 14. Banque de graines (vieillissement + enrichissement). La PLUIE DE
        # GRAINES de la périphérie (③) s'y ajoute : la matrice ensemence les plots
        # de bord (canal d'acquisition #3, jusqu'ici sans support mécanique).
        # Placée AVANT la succession (15) : une graine tombée cette semaine peut
        # lever cette semaine, comme les enrichissements internes.
        eco.tick_seed_bank(tile.plants, seed=seed, week=week,
                           ceinture=self.game_state.get("ceinture"),
                           tile_origin=(tile.origin_x_cm, tile.origin_y_cm))

        # 15. Succession écologique
        slog = succession(self.game_state, tile, eco, week)
        if slog: log += slog

        # 15b. Abscission d'automne (②C.1 ; DÉSYNC PHÉNOLOGIE ①) — caducs
        # vivants → litière feuille. Fenêtre d'automne complète : chaque plante
        # largue à SA semaine propre (gène-tempo), pas au rendez-vous global, et
        # sur CHUTE_SEMAINES (AUTOMNE VISIBLE ③), d'où la borne haute élargie.
        if saison == "automne" and (ABSCISSION_MIN <= week_in_year
                                    <= ABSCISSION_MAX + CHUTE_SEMAINES - 1):
            alog = self._abscission(tile, eco, week_in_year)
            if alog: log += alog

        # 15c. Organes-fruits (③ + nouaison pollinisée ④) — nouaison EN FIN DE
        # FLORAISON par plante (lit `floraison` + `pollen_recu` + mode) +
        # maturation + chute des sur-mûrs → litière `fruit`. Gate fruitier+âge+
        # floraison à l'intérieur (golden NEUTRE hors maturité/floraison) ;
        # appelé chaque semaine (le front de floraison est détecté par plante).
        flog = self._tick_fruits(tile, eco, week_in_year)
        if flog: log += flog
        # 15c-bis. Le MERLE cueille les fruits mûrs (zoochorie ④, D42) — APRÈS
        # `_tick_fruits` : les cohortes de la semaine sont à jour (les sur-mûrs
        # viennent de tomber). Le fruit pris ne tombera plus ; ses graines vont au
        # tampon monde, semées APRÈS la boucle (17a-bis). Un grain posé ne lève
        # jamais la semaine même (dormance ① : printemps suivant). No-op sans
        # fruit mûr d'une espèce `mange_par` (cas du golden) → digest intact.
        mlog = merle_prend(self.game_state, tile, eco, seed, week)
        if mlog: log += mlog
        # 15c-ter. GEAI puis ÉCUREUIL cueillent les fruits à coque mûrs (zoochorie
        # ⑤) et en oublient une part → tampon monde, semé en 17a-ter. No-op sans
        # gland/faîne/noix/noisette mûrs sur l'arbre (cas du golden).
        clog = caches_prennent(self.game_state, tile, eco, seed, week)
        if clog: log += clog

        # 15d. Transport ÉOLIEN de la litière (sprint VENT ⑦, §5.6) — APRÈS tous
        # les dépôts de litière du tick (décompo 4, abscission 15b, fruits 15c) :
        # le vent CHARRIE la litière légère (feuille/herbace) des plots exposés
        # vers leur voisin plus abrité SOUS LE VENT (`eco.vent` ③ + `vent_dir` ①)
        # → un coin de brise-vent accumule la matière (philo #2 : flux → contrainte
        # → hétérogénéité du sol). PASSE CONDITIONNELLE : sautée les semaines calmes
        # (`vent_force < TRANSPORT_SEUIL`) → coût nul (levier perf §7B). Re-figeage
        # MAÎTRISÉ ANNONCÉ (la litière de surface se redistribue). Émet 🍃 (signe
        # diégétique consommé HORS tick par le ledger des voix).
        tlog = eco.tick_transport(vent_dir, vent_force)
        if tlog: log += tlog

        # 15e. Paillage (sprint équilibre invasion ③, D69) — DÉCROISSANCE du mulch
        #      posé par le geste `pailler`, reversée à l'humus `om_stable`. Placé
        #      APRÈS ses lecteurs de la semaine (évaporation étape 3, vieillissement
        #      de banque étape 14, germination férale étape 15) : ceux-ci voient la
        #      profondeur que le joueur a déposée AVANT ce tick, puis le mulch se
        #      décompose d'un cran. Champ NUL au repos (le smoke ne paille jamais) →
        #      no-op strict (décompo=0, rien reversé) → golden INTACT.
        eco.tick_paillage()

        # 16. Transition hivernale — ENTRÉE EN HIVER réelle (D139 ③ : semaines 40-43,
        #     ≈ fin décembre ; avant : 49-52 = mi-février). Même dose de 4 semaines.
        #     Ne tue plus personne (fin de la mort calendaire).
        if SEMAINE_HIVER <= week_in_year < SEMAINE_HIVER + DUREE_ENTREE_HIVER:
            wlog = self._winter_transition(tile, eco, week)
            if wlog: log += wlog

        # 16b. Squelettes post-mortem (②B) — APRÈS tous les sites de mort du tick
        # (gel pré-boucle, sénescence, conflits, perturbations, hiver). Seul point
        # de retrait des morts ; fragmente le bois (litière décomposée au tick+1).
        sklog = self._tick_skeletons(tile, eco)
        if sklog: log += sklog

        # 17. Soil memory (fin de saison)
        if est_fin_saison(week_in_year):
            eco.tick_soil_memory(tile.plants)
            # 17a. Autotoxicité / fatigue du sol (sprint ALLÉLOPATHIE ④) — cadence
            #      SAISONNIÈRE (le ressort est pluriannuel, pas hebdo) : la même
            #      espèce émettrice qui ré-occupe un plot fait monter `autotox`, la
            #      rotation le fait redescendre (détox ∝ microbiome). Lu par la SEULE
            #      espèce traceée via `allelo_effectif` (②/③). Aucune espèce n'émet
            #      encore (`allelopathie_emission=0` avant le ⑤) → le traceur ne
            #      s'arme jamais → `autotox` reste nul → golden NEUTRE.
            eco.tick_autotoxicite(tile.plants)
            s = eco.summary()
            log.append(f"  🌍 Soil memory updated → {s['soil_memory']:.3f}")

        # Résumé
        alive = [p for p in tile.plants if p.is_alive]
        s = eco.summary()
        stress_avg = sum(p.stress_memory for p in alive) / len(alive) if alive else 0
        log.append(
            f"  → {len(alive)} plante(s) | "
            f"hum={s['humidite']:.2f} npk={s['n']:.2f}/{s['p']:.2f}/{s['k']:.2f} "
            f"micro={s['microbiome']:.3f} "
            f"om(f/a/s)={s['om_fresh']:.2f}/{s['om_active']:.2f}/{s['om_stable']:.2f} "
            f"soil={s['soil_memory']:.3f} vit={s['vitalite']:.3f} "
            f"stress={stress_avg:.3f}"
        )
