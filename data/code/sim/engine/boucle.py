"""
SYMBIOSE — sim/engine/boucle.py
La boucle de tick — orchestrateur du moteur.

`Engine` recombine les mixins thématiques (croissance, mortalité, décompo) et
ordonne le pas hebdomadaire `tick_semaine` : météo → lumière → hydrologie →
décompo → diffusion → stades → effets → uptake → physiologie → croissance →
mortalité → floraison/récolte → reproduction → conflits → perturbations →
banque → succession → litière → hiver → squelettes → soil memory.

Tick order (résumé) :
  1. Aléas (début de saison)        6. Uptake racinaire
  2. Lumière directionnelle         7. Floraison / Récolte
  3. Diffusion écologique           8. Conflits spatiaux
  4. Avancement des stades          9. Soil memory (fin de saison)
  5. Effets weekly

L'ORDRE de cette boucle est la clé du déterminisme (golden) — il n'a pas changé
au refactor en paquet. Les implémentations de chaque phase vivent dans les
mixins frères (croissance.py / mortalite.py / decompo.py).

Depuis le sprint SOUS-SOL COMMUN, la partie « par tuile » se fait en deux passes :
`passe_milieu.py` (étapes 2 → 6) puis `passe_vivant.py` (9 → 17). Entre les deux, les
racines de TOUTES les tuiles donnent et prennent ensemble : effets hebdo (7) et exsudats
(8b) dans `apports.py`, prélèvement (8) dans `prelevement.py`, champignons (8c, 8d) dans
`reseaux.py`.
"""

from __future__ import annotations
from dataclasses import dataclass
from fields import _hash_noise, PLUIE_APPORT
from fields.ecofields.autotoxicite import espece_emettrice
from fields.ecofields.sol import signature_microbiome
from fields.ecofields.structure import racine_pivot
from fields.population.resources import appetence_racinaire
from fields.sous_sol import figer, sous_sol_du_monde   # racines de tout le jardin
from fields.sous_sol.mineraux import remplir
from fields.peripherie import tick_repousse, tick_ouvrages  # ceinture : repousse (④) + ouvrages d'eau (⑤)
from sim.soif_air import soif_de_lair
from sim.temps_impose import temps_force, temps_impose
from sim.weather import weather_state, K_PEST, TEMP_DRIVEN, patch_local, humidite_air
from sim.wind import wind_at, gust_profile
from sim.vigueur import tick_player_vigueur, refill_saison
from sim.clonal import sortir_en_face   # les touffes ressortent en face de l'allée
from sim.releve import semer_en_face   # les graines de vivaces tombées chez la voisine
from sim.zoochorie import merle_seme   # le merle sème (zoochorie ④)
from sim.caches import caches_sement   # caches oubliées du geai et de l'écureuil (⑤)
from sim.mulot import mulot_mange   # le mulot mange les grains sauvages, en cache (⑥)
from .calendrier import saison_de, est_debut_saison, est_fin_saison
from .aleas import (appliquer_alea, ALEAS_RAVAGEURS, WEATHER_ALEA, ORAGE_VENT,
                    HAIL_SEVERITY_REF)
from .croissance import CroissanceMixin
from .prelevement import PrelevementMixin   # étape 8, tout le jardin ensemble
from .apports import ApportsMixin   # étapes 7 et 8b, tout le jardin ensemble
from .reseaux import ReseauxMixin   # étape 8c, tout le jardin ensemble
from .mortalite import MortaliteMixin
from .decompo import DecompoMixin
from .floraison import FloraisonMixin
from .reponse_thermique import ReponseThermiqueMixin
from .reponse_grele import grele_tissus   # grêle sur tous les stades (stress au bilan ②bis)
from .butineurs import ButineurMixin
from .anemophilie import AnemophilieMixin
from .carnivore import CarnivoreMixin
from .passe_milieu import PasseMilieuMixin   # étapes 2 → 6, une tuile
from .passe_vivant import PasseVivantMixin   # étapes 9 → 17, une tuile


@dataclass
class Engine(CroissanceMixin, PrelevementMixin, ApportsMixin, ReseauxMixin, MortaliteMixin,
             DecompoMixin, FloraisonMixin,
             ButineurMixin, AnemophilieMixin, CarnivoreMixin, ReponseThermiqueMixin,
             PasseMilieuMixin, PasseVivantMixin):
    game_state: dict

    def __post_init__(self):
        self.game_state.setdefault("week", 1)
        self.game_state.setdefault("scores", {})
        self.game_state.setdefault("current_player", "joueur_1")
        self.game_state.setdefault("log", [])
        self.game_state.setdefault("eco", {})
        self.game_state.setdefault("seed", 0x5AB1057E)  # seed global déterministe
        # Index du sous-sol dès l'ouverture : une bouchée ou une voix d'avant la première
        # semaine suit déjà les racines hors de leur tuile.
        if self.game_state.get("tiles") and self.game_state["eco"]:
            sous_sol_du_monde(self.game_state)

    @property
    def week(self): return self.game_state["week"]
    @property
    def tiles(self): return self.game_state["tiles"]
    def _eco(self, tile): return self.game_state["eco"][tile.tile_id]
    def _log(self, l): self.game_state["log"].append(l)
    def _figer_racines(self, *lectures):
        if self.tiles: figer(self.game_state, *lectures)

    def tick_semaine(self):
        week         = self.week
        week_in_year = ((week - 1) % 52) + 1   # 1-52 cyclique
        saison       = saison_de(week_in_year)
        log          = [f"\n{'='*54}", f"S{week_in_year:02d}/Y{(week-1)//52+1} — {saison.upper()}"]

        # 1. Météo HEBDOMADAIRE (sous-sprint 02) — fonction PURE de (seed, week).
        # Chaque semaine on écrit la TEMPÉRATURE ambiante (normale saisonnière +
        # delta transitoire de l'événement) dans chaque tuile, AVANT la boucle
        # par tuile : l'hydrologie (évaporation) et le gate de croissance la
        # liront. Gel/canicule/redoux agissent désormais PAR la température ; les
        # autres événements gardent leur effet milieu via WEATHER_ALEA
        # (remplacement progressif des mappings approximatifs, sous-sprint 03).
        seed          = self.game_state.get("seed", 42)
        # État météo consolidé (événement + T_air + nébulosité) via le helper PUR
        # partagé avec le snapshot (serialize §A) — un seul calcul, jamais deux qui
        # dérivent. T_air = normale saisonnière + delta transitoire ; nébulosité ④.
        # `pluie_forcee` : banc de TEST `pluie_continue` SEULEMENT (D111 ①e) — clé
        # absente en jeu/golden → False → météo pure inchangée.
        # Même porte pour le temps imposé à une partie (`sim/temps_impose.py`).
        event, temp_now, nebul = weather_state(seed, week, temps_force(self.game_state, week))
        # Vent de MASSE D'AIR de la semaine (sprint VENT & ÉVAPOTRANSPIRATION ①/②/③).
        # Scalaire uniforme sur le monde (comme T_air/nébulosité), fonction PURE O(1).
        # `force` pilote l'évaporation (②) ; `direction` oriente le sillage d'abri (③).
        # Au ③ le champ d'abri `eco.vent` SPATIALISE cette masse d'air par plot (sillage
        # sous le vent des obstacles, venturi) → l'évaporation et le wind chill lisent
        # désormais `eco.vent[r,c]` au lieu du scalaire uniforme.
        wind          = wind_at(seed, week, temps_impose(self.game_state, week))
        vent_force    = wind.force
        vent_dir      = wind.direction
        # Pic de RISÉE intra-journalière (④, §5.2) : la rafale qui CASSE le tissu
        # étiolé (≠ la perte hydrique moyenne du ②). Scalaire uniforme par tick comme
        # le reste de la masse d'air ; multiplie le vent LOCAL dans `_wind_damage`.
        gust_peak     = max(gust_profile(seed, week))
        is_neige      = (event.kind == "Neige")            # ⑦ : pilote l'accumulation du manteau
        # Apport d'eau météo MÉDIÉ (sprint météo→champs ①, §2.2). Uniforme par tuile
        # (dépend du seul `event.kind`), infiltré ∝ structure dans tick_hydrology ci-
        # dessous. Remplace les deltas plats humidité retirés de WEATHER_ALEA. 0 hors
        # pluie/sécheresse → ces semaines-là l'hydrologie est inchangée.
        pluie_event   = PLUIE_APPORT.get(event.kind, 0.0)
        # Sprint « le sol qui respire » ① (D111) : humidité de l'AIR océanique (lue
        # par la rosée à la place de l'humidité du sol). Scalaire uniforme PUR, calculé
        # une fois par tick comme T_air/nébulosité.
        hr_air        = humidite_air(seed, week, event)
        # Soif de l'air (« l'air qui sèche » ①) : ce que la semaine peut boire, en mm, selon
        # sa chaleur et son ciel. La terre (3) et les plantes (8) y ajoutent leur vent.
        soif          = soif_de_lair(seed, week, temp_now, nebul)
        for tile in self.tiles:
            eco = self._eco(tile)
            eco.temperature.fill(temp_now)
            # ⑦ : manteau neigeux AVANT le gel (le gel lit `eco.snow` via t_min_nuit_at).
            # Accumule si Neige, fond sinon (∝ température). Scalaire par tuile.
            eco.tick_snow(temp_now, is_neige)
            # Banc `deux_terres` SEUL (il pose la clé, absente partout ailleurs) : N, P et K
            # remis chaque semaine à leur valeur d'ouverture, aux trois étages, pour ne
            # comparer que l'eau.
            tenue = self.game_state.get("richesse_tenue")
            if tenue:
                for nom, valeur in tenue.items():
                    eco.get_field(nom).fill(valeur)
                remplir(eco.mineraux, **tenue)

        # Nuit la plus froide : GEL et FROID SANS GEL (D139 niche thermique ③,
        # `reponse_thermique.py`). Piloté par le MILIEU (température), pas par le nom
        # de l'événement. LOCALISÉ au plot : T_air est uniforme mais la nuit la plus
        # froide (`t_min_nuit_at`) descend plus bas sur un coin nu sous ciel clair que
        # sous litière, neige ou voile. Chaque plante gèle sous SA limite (`lim_gel` =
        # espèce − rusticité génétique − endurcissement vécu), à TOUS les stades ; les
        # tropicales s'abîment aussi sans gel sous `lim_froid`. Pas de garde `T_air < 0`
        # (①) : chaque plot décide par sa propre nuit.
        for tile in self.tiles:
            log += self._tick_nuit_froide(tile, self._eco(tile), temp_now, nebul)

        if event.kind != "Beau temps":
            log.append(f"  🌤  {event.kind} (T≈{temp_now:.1f}°C, i={event.intensity:.2f})")
            if event.kind == "Grêle":
                # Grêle : impact physique LOCALISÉ sur le feuillage exposé. Médiée
                # par la protection (paillage), pas par le froid (aucun gène) ;
                # sévérité ∝ intensité de l'événement. Remplace la voie `health`.
                # ① : `scope="local"` (§2) est ENFIN honoré — un PATCH déterministe
                # (patch_local, canaux sentinelles) sélectionne le coin frappé ; un
                # plot HORS patch est épargné (sév 0) → variance spatiale de survie
                # (philo #7 : le jardin ne meurt plus d'un bloc). `scope="global"`
                # (grêle importée d'un futur catalogue) frappe toute la tuile.
                hail_sev = event.intensity / HAIL_SEVERITY_REF
                for tile in self.tiles:
                    eco = self._eco(tile)
                    if event.scope == "local":
                        in_patch = patch_local(seed, week, eco.rows, eco.cols)
                        sev_fn = lambda p, s=hail_sev, f=in_patch: (
                            s if f(*p.position) else 0.0)
                        # Stress au bilan ②bis : la grêle frappe TOUS les stades
                        # (`grele_tissus` : semis = ancienne voie, adulte = feuilles
                        # hachées sans mort directe). Appel d'avant (semis seuls) :
                        # log += self._mediated_damage(
                        #     tile, eco, 0.0, "grêle (feuillage)", cause="grele",
                        #     severity_fn=sev_fn, species_base="hail_resistance_base")
                        log += self._mediated_damage(
                            tile, eco, 0.0, "grêle (feuillage)", cause="grele",
                            severity_fn=sev_fn, species_base="hail_resistance_base",
                            seulement_semis=False, reponse=grele_tissus)
                    else:
                        # log += self._mediated_damage(
                        #     tile, eco, hail_sev, "grêle (feuillage)", cause="grele",
                        #     species_base="hail_resistance_base")
                        log += self._mediated_damage(
                            tile, eco, hail_sev, "grêle (feuillage)", cause="grele",
                            species_base="hail_resistance_base",
                            seulement_semis=False, reponse=grele_tissus)
            elif event.kind not in TEMP_DRIVEN:
                meteo = WEATHER_ALEA[event.kind]
                for tile in self.tiles:
                    log += appliquer_alea(meteo, tile, self._eco(tile), self.game_state)
                # ⑦ Orage = composite : la pluie (WEATHER_ALEA ci-dessus) PUIS le
                # vent (paillage dispersé), appliqués en séquence.
                if event.kind == "Orage":
                    for tile in self.tiles:
                        log += appliquer_alea(ORAGE_VENT, tile, self._eco(tile), self.game_state)

        # 1b. Ravageur — début de saison, canal séparé décorrélé de la météo.
        if est_debut_saison(week_in_year):
            pidx     = int(_hash_noise(seed, week, *K_PEST) * len(ALEAS_RAVAGEURS)) % len(ALEAS_RAVAGEURS)
            ravageur = ALEAS_RAVAGEURS[pidx]
            log.append(f"  🐛  {ravageur.nom} : {ravageur.description}")
            for tile in self.tiles:
                log += appliquer_alea(ravageur, tile, self._eco(tile), self.game_state)

        # 1c. Repousse de la CEINTURE (sprint PÉRIPHÉRIE ④, D73, §4.4) — O(4), une
        # fois par monde (la ceinture n'appartient à aucune tuile), AVANT la boucle :
        # lumière (2) et abri (2a) doivent lire la hauteur/densité de CE tick. Fait
        # vieillir les seules coupes en cours : trogne 5 ans, taillis 10, canopée 30.
        # Déterministe, aucun tirage. **No-op strict sans ceinture** (cas du golden)
        # ou sans coupe en cours → aucune écriture → digest intact.
        tick_repousse(self.game_state.get("ceinture"))

        # 1c-bis. Vieillissement des OUVRAGES d'eau (PÉRIPHÉRIE ⑤, D73, §4.4) — même
        # place, même coût O(4), pour la même raison : la ligne d'eau doit être à jour
        # AVANT que `tick_berge` (2e) ne la lise. Un barrage non entretenu rompt vers
        # 8 ans et l'eau reprend son cours (marqueur 🚧 au ledger) — l'artefact demande
        # un entretien perpétuel, cohérent avec le run éternel (#4). Déterministe (un
        # seuil sur une horloge). **No-op strict sans ceinture ni ouvrage** → golden
        # intact.
        log += tick_ouvrages(self.game_state.get("ceinture"))

        # ATELIER BÂTI ② : géométrie des bâtiments du joueur (ombre/albédo, brise-vent),
        # traduite UNE fois par tick de l'état `atelier` ; GARDÉE → () sans Atelier.
        # Import paresseux : `sim.atelier_*` remonte à `sim.actions` (cycle au load).
        batis_lum = batis_vent = ()
        if "atelier" in self.game_state:
            from sim import atelier_milieu
            batis_lum = atelier_milieu.occulteurs(self.game_state)
            batis_vent = atelier_milieu.obstacles_abri(self.game_state)
        # LA BOUCLE EN DEUX TEMPS (sous-sol commun ①) : milieu de toutes les tuiles,
        # PUIS les racines de toutes les tuiles, PUIS le vivant de toutes les tuiles.
        # Les étapes 7 à 8b voient ainsi le monde entier d'un coup. Chaque tuile écrit
        # dans SON tampon ; ils sont recollés tuile après tuile → le journal garde
        # l'ordre d'une boucle unique (le golden hache chaque ligne).
        # Une tuile lit aussi les racines de ses VOISINES (③) : chaque passe les relève
        # une fois, sur l'état de son début → l'ordre des tuiles ne décide rien.
        journaux = [[] for _ in self.tiles]
        self._figer_racines(racine_pivot)
        # Étapes 2 → 6 : lumière, abri, eau, décompo, champs, stades.
        for tile, tampon in zip(self.tiles, journaux):
            self._passe_milieu(tile, tampon, saison=saison, week_in_year=week_in_year,
                               seed=seed, event=event, temp_now=temp_now, nebul=nebul,
                               vent_dir=vent_dir, vent_force=vent_force,
                               pluie_event=pluie_event, hr_air=hr_air,
                               batis_lum=batis_lum, batis_vent=batis_vent, soif=soif)
        # 7. Effets weekly des plantes (azote des fixatrices, allélopathie, rondelles…).
        self._effets_hebdo(journaux)
        # 8. Uptake racinaire (après effets, avant physiologie) : toutes les plantes du
        #    jardin demandent, puis chaque cellule du sous-sol sert une seule fois.
        self._prelever(journaux, saison, week_in_year, soif, vent_force)
        # 8b. Exsudats racinaires — boucle rhizosphère (chantier A)
        self._exsuder(journaux)
        # 8c. Les réseaux de champignons avancent d'une semaine, de proche en proche. Ce que
        #     les racines y ont trouvé cette semaine a été lu en 8, sur leur état d'avant.
        self._avancer_reseaux()
        # 8d. Les champignons qui sortent. Ici, où les racines n'ont plus bougé depuis leur
        #     relevé : chercher les hôtes n'ouvre aucune cellule de terre neuve. Rien au journal.
        self._sortir_champignons(seed, week)
        # Racines vues par le campagnol (13b) et, en fin de saison, par la mémoire du sol
        # (17) et la terre lassée (17a).
        self._figer_racines(appetence_racinaire,
                            *((signature_microbiome, espece_emettrice)
                              if est_fin_saison(week_in_year) else ()))
        # Étapes 9 → 17 : physiologie, croissance, mort, reproduction…
        apports = []
        for tile, tampon in zip(self.tiles, journaux):
            self._passe_vivant(tile, tampon, week=week, week_in_year=week_in_year,
                               saison=saison, seed=seed, nebul=nebul,
                               pluie_event=pluie_event, vent_dir=vent_dir,
                               vent_force=vent_force, gust_peak=gust_peak,
                               is_neige=is_neige, apports=apports)
        self._ecrire_apports(apports, journaux)   # effets des étapes 10 et 11
        # 9e-bis. Les touffes passées sous l'allée ressortent en face (relève des vivaces ①) :
        # ici, toutes les tuiles ont fini, donc leur ordre ne décide rien. Chaque ligne va
        # au journal de la tuile d'arrivée.
        en_face = sortir_en_face(self.game_state)
        for tile, tampon in zip(self.tiles, journaux):
            tampon += en_face.get(tile.tile_id, ())
        # 11b-bis. Les graines de vivaces sorties de leur tuile tombent chez la voisine : même
        # raison, et avant le mulot (17a-quater), qui les trouve comme les autres.
        semer_en_face(self.game_state)
        self._figer_racines()                     # hors du tick, plus rien de figé
        for tampon in journaux:
            log += tampon

        # 17a-bis. Le merle SÈME sous les perchoirs (zoochorie ④) — APRÈS la boucle
        # des tuiles : la grille « perchoir » est calculée une fois sur l'état de fin
        # de tick du MONDE ENTIER, donc l'ordre des tuiles ne décide rien et une graine
        # cueillie sur une tuile peut tomber sur une autre. Tampon vide → no-op.
        log += merle_seme(self.game_state, seed, week)
        # 17a-ter. Caches oubliées du geai (découvert du monde) et de l'écureuil
        # (lisière des couronnes, ≤ 15 m) + glands de la ceinture `foret` portés par
        # le geai l'automne (⑤). Tampon vide et pas de ceinture → no-op (golden).
        log += caches_sement(self.game_state, seed, week)
        # 17a-quater. Le MULOT trouve les grains SAUVAGES au sol (zoochorie ⑥) — APRÈS
        # tous les dépôts du jour (chute 15c, merle 17a-bis, caches/ceinture 17a-ter) :
        # une graine posée cette semaine court le risque cette nuit. Il en mange, en
        # cache une part sous couvert ; satiation Holling II par tuile (la glandée le
        # rassasie). Grains du joueur intacts. Aucun grain sauvage → no-op.
        log += mulot_mange(self.game_state, seed, week)

        # 17a-quinquies. Les trous de bêche s'effondrent (petits correctifs ④) : l'eau de la
        # semaine a coulé, le relief qui change sert la semaine suivante. GARDÉ par la clé
        # `trous` (absente tant que rien n'est creusé) → no-op golden ; import paresseux.
        if "trous" in self.game_state:
            from sim.trous import tick_trous
            log += tick_trous(self.game_state, averse=pluie_event > 0.0)

        # 17b. Conteneurs (sprint pots/bacs ②+③) — pots/bacs posés par le joueur,
        # chacun un mini-sol `EcoFields` qui ticke SA chimie ISOLÉE (drainage du
        # substrat, décompo de la litière pré-chargée, pH/structure/soil_memory,
        # lumière à sa position) PUIS l'uptake + croissance de ses plantes (③ :
        # confinement racinaire hybride = effet nain). APRÈS la boucle des tuiles (la
        # maison du monde et la météo du tick sont prêtes), AVANT la couche Vigueur
        # joueur / snapshot. **No-op STRICT si la liste est vide** (le smoke ne pose
        # AUCUN conteneur) : `for` sur `[]` → zéro écriture → golden NEUTRE.
        # Déterministe : ordre d'insertion de la liste, zéro RNG.
        for ctn in self.game_state.get("containers", []):
            ctn.tick(saison, seed, week,
                     house=self.game_state.get("house"),
                     nebulosite=nebul)

        sc = self.game_state.get("scores", {})
        if any(sum(v.values()) > 0 for v in sc.values()):
            for pid, s in sc.items():
                log.append(f"  📊 {pid} R:{s.get('recolte',0)} "
                           f"L:{s.get('luxuriance',0)} B:{s.get('biodiversite',0)}")

        # Couche Vigueur JOUEUR (D11) — event-driven, AU-DESSUS du tick écolo.
        # GARDÉE : no-op strict si aucune couche joueur (le golden n'a pas de clé
        # `vigueur` → hash intact). Plein au passage de saison, sinon régen passive.
        if "vigueur" in self.game_state:
            if est_debut_saison(week_in_year):
                refill_saison(self.game_state)
            else:
                tick_player_vigueur(self.game_state)
        # OUTILS INCARNÉS ② : les outils laissés dehors pourrissent/rouillent une fois
        # par semaine. GARDÉ par la présence de l'état des outils (mondes de jeu) → no-op
        # golden. Après le tick écolo : l'humidité lue est celle de la semaine écoulée.
        # Import PARESSEUX : `sim.outils` importe `sim.actions` (→ `world`), un import
        # en tête de l'engine ferme un cycle `world → sim → engine → actions → world`.
        if "outils_objets" in self.game_state:
            from sim.outils_usure import tick_usure_outils
            tick_usure_outils(self.game_state)
            # EAU DE L'ARROSOIR ① : percé par cette rouille, l'arrosoir perd son eau.
            from sim.eau_arrosoir import tick_fuite
            tick_fuite(self.game_state)
        # OUTILS INCARNÉS ③ : les fagots sèchent à l'appentis (même pas hebdo joueur,
        # GARDÉ par la présence de l'appentis → no-op golden ; import paresseux idem).
        if "appentis" in self.game_state:
            from sim.appentis import tick_sechage
            tick_sechage(self.game_state)
        # OUTILS INCARNÉS ④ : ce qui a été commandé arrive en colis à la boîte aux
        # lettres (même pas hebdo joueur, GARDÉ par la clé `boite` → no-op golden).
        if "boite" in self.game_state:
            from sim.catalogue import livrer_colis
            livrer_colis(self.game_state)
        # ATELIER BÂTI ① : le chantier posé s'achève au bout de ses semaines (même
        # pas hebdo joueur, GARDÉ par la clé `atelier` → no-op golden ; import paresseux).
        if "atelier" in self.game_state:
            from sim.atelier_batiment import tick_chantier
            tick_chantier(self.game_state)
        # TONNE À EAU ① : la pluie de la semaine descend des toits (même pas hebdo joueur,
        # GARDÉ par la clé `tonnes` → no-op golden ; import paresseux idem).
        if "tonnes" in self.game_state:
            from sim.tonne import tick_tonnes
            tick_tonnes(self.game_state)
        # RÉCOLTE GARDÉE ② : la réserve vieillit, sèche, se gâte (même pas hebdo joueur,
        # GARDÉ par la clé `reserve` → no-op golden ; import paresseux idem).
        if "reserve" in self.game_state:
            from sim.reserve import tick_reserve
            log += tick_reserve(self.game_state)

        self.game_state["week"] += 1
        for line in log: self._log(line)
        return log

    def run_year(self, verbose=True):
        return self.run_years(1, verbose=verbose)

    def run_years(self, n_years: int = 1, verbose: bool = True):
        """Simule n_years années (n_years × 52 semaines)."""
        for year in range(n_years):
            if verbose:
                print(f"\n{'#'*54}")
                print(f"# ANNÉE {year + 1}/{n_years}")
                print(f"{'#'*54}")
            for _ in range(52):
                log = self.tick_semaine()
                if verbose:
                    for line in log: print(line)
        return self.game_state
