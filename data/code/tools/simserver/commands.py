"""
SYMBIOSE — tools/simserver/commands.py
Handlers des commandes de protocole hors action : init, step_week, snapshot,
fields. Mixin de `SimServer` (Sprint refactor global, SS⑤) — la classe assemblée
hérite de ce mixin, donc `self.engine` / `self._world_static()` / `self._snapshot()`
sont fournis par les autres mixins. Aucune logique de simulation ici : on appelle
le moteur exactement comme main.py et tests/test_golden.py → golden intact.
"""
from __future__ import annotations
import contextlib
import sys
import time

from world import House
from sim.engine import Engine
from sim import vigueur as V      # état Vigueur joueur (ensure/spend/gain, D11)
from sim import maitrise as M     # amorçage encyclopédie de démarrage (option d'init T2)
from plants.catalogue import PLANT_CATALOGUE, PERENNIAL_CATALOGUE  # clés d'espèces (encyclo fournie)
from sim import journal as J      # ledger d'événements hors tick (voix narratives ②)
from sim.causes_bilan import affiner   # famine → cause amont au carnet (stress au bilan ⑤)
from sim.seeds import PlayerSeedBank, Seed  # banque-joueur (source de planter, remplie à la récolte)
# Type de base des champs écologiques (tranche 6·C) : le registre de la
# commande `fields` se DÉCOUVRE par introspection (tout attribut GridField
# d'EcoFields) — un champ ajouté au moteur apparaît tout seul dans l'overlay.
from fields.grids import GridField
# Ceinture périphérique (PÉRIPHÉRIE ⑦, D73) : génération déterministe des 4 secteurs
# depuis le seed du terrain — posée dans `game_state` pour les mondes de JEU (voir
# `cmd_init`). C'est ce branchement qui fait de la vue une CONSOMMATRICE (D92).
from fields.peripherie import couper_eau_rivieres, generer_ceinture
from sim.bois_initial import poser_bois_initial   # D111 ②bis : bois mort dès la semaine 0
# Ouverture du monde de jeu (D140 C, départ du jardin ③) : 52 espèces mûres, arbres à
# l'âge de leur 1ʳᵉ fructification, graines semées, départ semaine 10.
from sim.monde_complet import ouvrir_monde_complet, pots_interieur, SEMAINE_OUVERTURE
from sim.actions.deblocage import marquer_action, evaluer_deblocages   # godets de la fabrique (départ ⑤)
from sim.outils_objets import init_outils_depart   # outils du départ, à l'abri (D149)
from sim.appentis import etat as appentis_etat     # appentis des bois (outils incarnés ③)
from sim.catalogue import etat as boite_etat       # boîte aux lettres (outils incarnés ④)
from sim.appentis_lieu import poser as poser_appentis   # appentis au pignon (D153 §3)
from sim import abri_lieu   # abri de jardin au pignon opposé + pierre (D185, 0.6.44)
from sim.temps_impose import lire_option as lire_temps_impose   # trois profondeurs ⑤ (0.6.52)
from sim import boite_aux_lettres as BAL, puits   # le puits, à l'écart de la boîte (eau de l'arrosoir ①)
# Registre des bancs d'essai (sprint dédié) : mondes paramétrés montés par
# `init config="<banc>"` pour forcer/observer un signe. Import au niveau module
# (paquet `bancs/` au sommet, peut tout importer) ; jamais monté pour smoke/full.
from bancs import (BANCS, BANC_WEEK_DEPART, BANC_SEED, BANC_POST_INIT, BANC_WARMUP,
                   banc_categorie)

from .version import ENGINE_VERSION
from .eau_pont import CHAMPS_EAU, carte_eau   # l'eau en part de réserve (0.6.52)
from .mineraux_pont import CHAMPS_MINERAUX, carte_mineraux   # N, P, K sous le haut (0.6.55)
from .reseaux_pont import CHAMPS_RESEAUX, carte_reseau   # réseaux de champignons (0.6.56)
from .pont_delta import mode_delta   # segments en delta, opt-in (0.6.0)
from .gc_pont import regler_gc       # ramasse-miettes du serveur (PARTAGE ①)
from .maitrise_pont import (arbres_venus_seuls,    # preuve « succession » (petits correctifs ②)
                            observer_apres_tick)   # chaîne de maîtrise après tick (voix ①)
from sim.vision import clore_si_echue as clore_vision   # fin de vision (sol qui respire ⑥)
from sim import conservation   # les graines gardées vieillissent (DEC-21)
from sim.fanaison import noter_fanaisons   # fleurs fanées sans graines → carnet (D139 caractères ⑤)
from .premieres_pont import premieres_de_la_semaine   # première soif, premier pourpre (EX-41)
from . import perf   # capture des pires ticks + dump diagnostique (demande Nico 2026-07-05)
from .perf_fenetre import SuiviTicks       # ticks propres / contaminés + fenêtre d'un an (D147)
from .perf_tick import SONDE_TICK         # où passe le temps d'un tick
from .perf_annees import HistoriqueAnnees  # bilan du rapport perf, une ligne par an
from .chronique import Chronique           # disparitions et causes de mort par espèce (D127)
from .chronique_resume import resumer      # la même, en une page (rapports courts ①)
from .lancement import LANCEMENT           # commit et date de lancement (rapports courts ①)
from .sous_sol_mesures import MesuresSousSol   # relève, eau, champignons… (rapports courts ②)
from .sous_sol_page import page as page_sous_sol
from tools.jardinier_auto.tutelle import relever_especes_posees   # la relève épargnée (DEC-23)

# Kit de démarrage déposé dans la banque-joueur, UNIQUEMENT en config "full" (le
# monde de jeu réel, celui du F5) : une graine de chaque, pour tester `planter`
# dès le lancement sans attendre une récolte d'automne. La config "smoke"
# (fixture de test déterministe) garde une banque VIDE → le flux empty→récolte
# reste exercé tel quel par tests/simserver/planter.py.
# `ble`/`chanvre` = graines à PAILLE au départ (moyens d'agir ③, canal 2, cycle
# INTERNE cultivé) : les cultiver puis `recolter_paille` alimente le stock de mulch
# `paille` — une source de ravitaillement amorçable tôt, sans passer par l'Atelier.
BANQUE_DEPART = ("tournesol", "tomate", "basilic", "ble", "chanvre")

# Champs PARESSEUX servis TOUJOURS par `cmd_fields` (D112 ②, D99), avec leur valeur
# NEUTRE quand le moteur ne les a pas encore alloués (None) — la valeur que leur
# lecteur moteur suppose déjà : vent 0.0 (aucune force locale, repos de
# `EcoFields`) ; lisiere 0.0 (aucun effet de lisière : `PopulationField.tick` saute
# le terme) ; turbulence 1.0 (multiplicateur de rafale NEUTRE : `_wind_damage` lit
# 1.0 quand le champ est None). L'ordre = l'ordre voulu en tête du cycle F6.
CHAMPS_NEUTRES = {"vent": 0.0, "lisiere": 0.0, "turbulence": 1.0}


def _vider_seedbank_ferale(sb) -> None:
    """Vide la banque de graines FÉRALE d'un `EcoField` (banc « monde propre », ①).
    Met à 0 les densités d'archétypes de chaque plot ET purge le pool espèce/
    génétique (D22) — plus aucune graine spontanée en réserve. On ne touche PAS
    aux `grains_en_attente` de la tuile (graines PLANTÉES, qui doivent lever).
    Hors tick (init) → aucun impact sur le golden (jamais appelé pour smoke/full)."""
    for r in range(sb.rows):
        for c in range(sb.cols):
            for a in sb.data[r][c]:
                sb.data[r][c][a] = 0.0
            sb.species[r][c].clear()


def _amorcer_encyclo(game_state: dict, player: str, mode: str) -> None:
    """Amorce l'encyclopédie de démarrage (option d'init T2, réglage d'aide CLAUDE.md).
    L'encyclopédie DÉRIVE des paliers de maîtrise (une fiche niveau 1 existe SSI
    palier ≥ 1, cf. sim/encyclopedie._decouverte) → « amorcer » = poser des
    DÉCOUVERTES (palier 1) via le mécanisme EXISTANT `maitrise.decouvrir`, jamais un
    état neuf. Palier 1 = fiche niveau 1 SEULE ; le carnet interprétatif (seuil 3)
    ne bascule PAS. Modes :
      - "amorcee" → petit lot curé (les cultivées de départ, `BANQUE_DEPART`) ;
      - "fournie" → toutes les espèces du catalogue (annuelles + pérennes) ;
      - autre / "vierge" → rien (état actuel).
    Hors tick (init) → aucun impact golden (smoke/full ne passent jamais l'option)."""
    if mode == "amorcee":
        cles = BANQUE_DEPART
    elif mode == "fournie":
        cles = tuple(PLANT_CATALOGUE) + tuple(PERENNIAL_CATALOGUE)
    else:
        return
    for cle in cles:
        M.decouvrir(game_state, player, cle)


def _banque_initiale(config: str) -> PlayerSeedBank:
    bank = PlayerSeedBank()
    if config == "full":
        for sp in BANQUE_DEPART:
            bank.add(Seed(species=sp))   # gènes neutres (défaut)
    return bank


class CommandsMixin:
    """Les commandes de protocole hors `action` (cf. ActionsMixin)."""

    # ------------------------------------------------------------------ cmds

    def cmd_init(self, msg: dict) -> dict:
        config = msg.get("config", "smoke")
        # Seed : `msg["seed"]` explicite prioritaire (oracle/tests) ; sinon un banc
        # peut IMPOSER son seed (effondrement météo ④ : le collapse déterministe du
        # seed 12345) via `BANC_SEED` ; sinon le défaut serveur. smoke/full absents
        # du registre → défaut inchangé (golden NEUTRE).
        seed = msg.get("seed", BANC_SEED.get(config, 0x5AB1057E))
        if not isinstance(seed, int):
            return {"ok": False, "error": f"seed doit être un entier (reçu {seed!r})"}
        temps = lire_temps_impose(msg.get("temps_impose"))   # mal écrit → `ok: false`, rien ne bouge
        age_graines = conservation.lire_option(msg.get("vieillir_graines"))   # idem
        sans_riviere = msg.get("sans_riviere")               # idem
        sans_abri = msg.get("sans_abri")                     # idem
        for nom, option in (("sans_riviere", sans_riviere), ("sans_abri", sans_abri)):
            if not (option is None or isinstance(option, bool)):
                return {"ok": False,
                        "error": f"{nom} doit être true ou false (reçu {option!r})"}
        banque = None   # renseignée par une fabrique de banc ; sinon helper plus bas
        # Semaine de départ : `week=1` par défaut (début printemps, smoke). Les mondes
        # de jeu `full`/`propre` ouvrent en SEMAINE_OUVERTURE (10, juste après les
        # saints de glace — D140 C.1). Un banc peut démarrer plus tard via
        # `BANC_WEEK_DEPART` (retour F5 : `grimpantes` observe des frileuses →
        # départ mi-printemps). Override explicite `msg["week"]` prioritaire
        # (oracle/tests). Calculée AVANT la fabrique : l'ouverture pré-croît les
        # structures jusqu'à la veille de ce départ (continuité du calendrier).
        start_week = msg.get("week", BANC_WEEK_DEPART.get(
            config, SEMAINE_OUVERTURE if config in ("full", "propre") else 1))
        if config == "smoke":
            # Réutilise la fabrique du golden smoke test (2 tuiles terre/argile +
            # maison centrée) — même monde, même déterminisme, zéro duplication.
            from tests.test_golden import build_world
            tiles, ecos = build_world()
            house = House()
        elif config == "full":
            # Monde COMPLET 20×20 m (tranche 2) : fabrique de main.py (8 tuiles
            # SECTORS plantées + maison) — import, pas de copie, même principe.
            from main import build_world_full
            tiles, ecos, _aux_tiles, house = build_world_full(graine=seed)
            # Ouverture du jardin (D140 C, départ du jardin ③ ; héritier du
            # pré-vieillissement AUTOMNE VISIBLE ② et D111 ②ter) : une plante MATURE
            # de chaque espèce du catalogue à sa niche, TOUS les arbres à l'âge de leur
            # 1ʳᵉ fructification (structure pré-crue hors tick, le pommier noue dès le
            # 1er été), quelques graines déjà semées. PUR réglage d'init, configs
            # "full"/"propre" SEULEMENT : la démo main.py et le smoke ne le voient pas.
            ouvrir_monde_complet(tiles, seed, start_week)
        elif config == "propre":
            # Banc « monde propre » (sprint équilibre invasion ①, D69) : MÊME monde
            # que "full" (mêmes 8 tuiles + maison + cultivées + pré-vieillissement
            # des arbres), MAIS sans pression férale — pour observer les cultivées
            # SEULES (F5) et isoler la perf à N maîtrisé (mesure onset/plateau ②).
            # Deux coupures, toutes deux HORS TICK (config d'init) :
            #   1. seedbank férale VIDÉE (densités d'archétypes + pool espèce à 0) →
            #      plus aucune graine spontanée en réserve ;
            #   2. flag `feral_off` posé dans game_state → `sim/succession.py` coupe
            #      la germination férale ET l'auto-enrichissement de la banque, tout
            #      en laissant lever les grains PLANTÉS.
            # "full"/"smoke"/bancs n'ont pas le flag (absent → False) → intacts.
            from main import build_world_full
            tiles, ecos, _aux_tiles, house = build_world_full(graine=seed)
            ouvrir_monde_complet(tiles, seed, start_week)
            for _eco in ecos.values():
                _vider_seedbank_ferale(_eco.seed_bank)
        elif config in BANCS:
            # Bancs d'essai (sprint dédié) : mondes paramétrés qui FORCENT une
            # condition observable (sécheresse, chlorose, ombre dense…) pour le tri
            # diagnostique des signes (bug rendu C# vs artefact de carte, D47). La
            # fabrique renvoie le tuple standard (tiles, ecos, house, banque). Branché
            # APRÈS smoke/full → ces deux configs ne montent jamais un banc, golden
            # NEUTRE. Banque vide de la fabrique → repli sur la banque smoke (helper).
            tiles, ecos, house, banque = BANCS[config]()
        else:
            return {"ok": False,
                    "error": f"config inconnue : {config!r} "
                             f"('smoke', 'full', 'propre' ou un banc : {', '.join(sorted(BANCS))})"}
        game_state = {
            "tiles": tiles, "eco": ecos, "scores": {},
            "current_player": "joueur_1", "week": start_week, "log": [],
            "house": house, "seed": seed,
            # Banque-joueur (sprint planter·arroser) : source des graines de
            # `planter`. Le tick de récolte (engine.py, gardé par
            # `if player_seed_bank is not None`) y dépose les graines sélectionnées
            # (D17) au fil des automnes. Le golden écolo n'init jamais via ce
            # serveur → intact. Sérialisable JSON (futur save par profil).
            # Kit de démarrage en config "full" seulement (retour F5 Nico) : 1
            # graine de chaque espèce potagère emblématique pour tester `planter`
            # sans attendre un automne. "smoke" reste à banque vide (cf. helper).
            # Un banc peut fournir SA banque (fabrique) ; sinon repli sur le helper.
            "player_seed_bank": banque if banque is not None else _banque_initiale(config),
        }
        # Banc « monde propre » (①) : coupe la germination férale spontanée et
        # l'auto-enrichissement de la banque au tick (lu par sim/succession.py).
        # Clé posée UNIQUEMENT en config "propre" → absente ailleurs → False →
        # comportement inchangé pour smoke/full/bancs (golden intact).
        if config == "propre":
            game_state["feral_off"] = True
        # Ceinture périphérique (PÉRIPHÉRIE ⑦, D73) : les mondes de JEU portent une
        # périphérie tirée du SEED — c'est ici que « le jardin n'est pas une île »
        # devient vrai, et que **D92 se referme** (le tirage vient de Python, plus du
        # hash mal brassé de `DecorLayer`). Réservé à `full`/`propre` :
        #   · `smoke` est la FIXTURE du golden au pont (2 tuiles, mêmes valeurs que
        #     `tests/test_golden.py`) — lui poser une ceinture le ferait dériver de son
        #     jumeau hors serveur, ce qui n'est pas un tronçon de vue ;
        #   · un BANC force UNE condition et rien d'autre : une ceinture non demandée
        #     y ajouterait de l'ombre, de l'eau et des graines dans le dos de l'oracle.
        #     Le banc `peripherie` pose la sienne (contrastée) dans son `post_init`.
        # Absente ⇒ tous les couplages de ceinture sont des no-op strictes (⇒ golden
        # et bancs existants inchangés au bit près).
        if config in ("full", "propre"):
            game_state["ceinture"] = generer_ceinture(seed)
            # D111 ②bis : bois mort dès la semaine 0 (sous les ligneux + souches et
            # branches isolées, âges variés). Mêmes configs que la ceinture → smoke
            # (golden) et bancs intacts.
            poser_bois_initial(tiles, ecos, seed)
            # Départ du jardin ④ (D140 C.4) : trois godets de tendres semés au chaud
            # en mars attendent DANS la maison d'être repiqués (`repiquer`).
            game_state["containers"] = pots_interieur(house, seed, start_week)
        # Option d'init « carnet interprétatif anticipé » (T2, réglage d'aide
        # CLAUDE.md, défaut NON). Champ OPTIONNEL du message : absent → aucune clé
        # `options` → `sim/carnet._reglage_anticipe` renvoie False → seuil normal
        # (comportement actuel, golden intact). Présent → pose le flag lu au tick.
        carnet_anticipe = msg.get("carnet_anticipe")
        if carnet_anticipe is not None:
            player = game_state["current_player"]
            game_state.setdefault("options", {}).setdefault(player, {})[
                "carnet_anticipe"] = bool(carnet_anticipe)
        # Option d'init « Vigueur infinie » (réglage de TEST, 0.5.49) : même patron.
        # Absent → aucun effet ; présent → `sim/vigueur.spend` ne débite plus rien.
        vigueur_infinie = msg.get("vigueur_infinie")
        if vigueur_infinie is not None:
            player = game_state["current_player"]
            game_state.setdefault("options", {}).setdefault(player, {})[
                "vigueur_infinie"] = bool(vigueur_infinie)
        # Option d'init « temps_impose » (trois profondeurs ⑤, 0.6.52) : le temps qu'il fait
        # certaines semaines de l'année (`sim/temps_impose.py`). Absente → aucune clé.
        if temps:
            game_state["temps_impose"] = temps
        # Option d'init « sous_sol » (sous-sol commun ⑤, 0.6.51) : même patron. Le
        # snapshot porte alors les parcelles des racines, trop lourdes pour tous les jours.
        if msg.get("sous_sol"):
            player = game_state["current_player"]
            game_state.setdefault("options", {}).setdefault(player, {})["sous_sol"] = True
        self.engine = Engine(game_state)
        # Un nouvel `init` repart d'un monde neuf : tout automate actif d'une
        # session précédente pointait l'ancien engine → on le démonte (opt-in :
        # la vue le ré-arme via `automate on` si elle le veut). Golden intact.
        self._automate = None
        # Pont en delta (0.6.0) : nouveau monde → l'état « dernier envoyé » de
        # l'ancien n'a plus de sens ; le premier snapshot delta sera complet.
        self._delta.oublier()
        # Traqueur des pires ticks (demande Nico) : K pires PROPRES et K pires
        # CONTAMINÉS séparés + fenêtre des 52 derniers (D147). Neuf à chaque init.
        self._ticks = SuiviTicks()
        self._annees = HistoriqueAnnees()
        self._chronique = Chronique()
        self._fanaisons = {}   # espèce → année déjà notée (« fané sans graines », ⑤)
        # Brancher la Vigueur joueur (tranche 4) : l'OPT-IN se fait ICI, pas
        # dans le moteur. Dès que la clé `vigueur` existe, le tick existant
        # (engine.py, gardé par `if "vigueur" in game_state`) fait seul la
        # régen hebdo + le plein au passage de saison — rien d'autre à câbler.
        # Le golden écolo reste intact : il n'init jamais via ce serveur.
        V.ensure_player(game_state, game_state["current_player"])
        V.ensure_corps(game_state, game_state["current_player"])   # D192 : forme, repos, faim
        # OUTILS INCARNÉS ① (D149) : dans les mondes de JEU, aucun outil en main au départ —
        # arrosoir, sécateur et bêche sont RANGÉS à l'abri de jardin (Nico, 2026-12-30).
        # Même périmètre que la ceinture : smoke (golden) et bancs n'ont pas
        # d'outils-objets → aucune exigence d'outil en main, comportement d'avant.
        if config in ("full", "propre"):
            appentis_etat(game_state, game_state["current_player"])   # ③ : l'appentis, vide
            boite_etat(game_state, game_state["current_player"])      # ④ : la boîte, vide
            poser_appentis(game_state)   # APPENTIS VISIBLE ① : le lieu, contre un pignon
            abri_lieu.poser(game_state)  # ABRI DE JARDIN ① : l'autre pignon, lieu des outils
            init_outils_depart(game_state, game_state["current_player"])  # après l'abri : ils y sont
            abri_lieu.equiper(game_state, game_state["current_player"])   # la pierre, à l'abri
            # EAU DE L'ARROSOIR ① : le puits, posé en dernier pour éviter la boîte et un
            # outil laissé dehors (troncs et mares : `sim/puits.py` les lit lui-même).
            b = BAL.geometrie(game_state)
            puits.poser(game_state, [(b["x_cm"], b["y_cm"])] + [
                (o["x_cm"], o["y_cm"]) for o in
                game_state["outils_objets"][game_state["current_player"]].values()
                if o["lieu"] == "jardin"])
            # Option d'init « Panier offert (test) » (FINITIONS INVENTAIRE ①, D163 g,
            # 0.6.38), patron `vigueur_infinie` : un panier posé à l'appentis → 3ᵉ case
            # d'inventaire (`outils_objets.capacite`) avant l'Atelier bâti. Monde à
            # appentis seulement ; absent → aucun effet (golden et bancs intacts).
            if msg.get("panier_offert"):
                abri = appentis_etat(game_state, game_state["current_player"])
                abri["paniers"] = max(1, abri.get("paniers", 0))
        # Départ du jardin ⑤ : les godets posés par la fabrique sont AU joueur —
        # « posséder vaut avoir posé » (patron du bac offert, sim/quetes.py) → la porte
        # `poser_pot` est franchie, `repiquer` est ouvert dès l'ouverture (joueur et
        # automate). Sans pot (smoke, bancs) → rien ne bouge.
        if game_state.get("containers"):
            marquer_action(game_state, game_state["current_player"], "poser_pot")
            evaluer_deblocages(game_state, game_state["current_player"])
        # Hook POST-INIT du banc (palette de gestes ⑤) : APRÈS l'opt-in Vigueur —
        # premier moment où l'état JOUEUR existe. Le banc « palette » y ouvre d'emblée
        # les gestes savants (bouturer/greffer) en forçant la maîtrise (la fabrique ne
        # renvoie que le monde, pas game_state). Banc sans hook → absent → sauté.
        # smoke/full ne sont pas des bancs → jamais de hook → golden intact.
        post = BANC_POST_INIT.get(config)
        if post is not None:
            post(game_state, game_state["current_player"])
        # Option d'init « sans_riviere » (trois profondeurs, 0.6.53) : le même jardin sans
        # l'eau de ses rivières, pour mesurer ce qu'elles font aux rives. APRÈS le hook :
        # un banc pose sa ceinture là. Absente ou fausse → aucune clé, rien ne change.
        if sans_riviere:
            couper_eau_rivieres(game_state.get("ceinture"))
        # Option d'init « sans_abri » (l'air qui sèche, 0.6.54) : même genre d'instrument, pour
        # mesurer ce que gardent les haies et les murs. Le vent SÈCHE partout comme en terrain
        # découvert, la terre (`passe_milieu`) et les plantes (`prelevement`) ; ses autres
        # effets et la carte `vent` ne changent pas. Absente ou fausse → aucune clé.
        if sans_abri:
            game_state["sans_abri"] = True
        # Option d'init « vieillir_graines » (outils, les limites ②, 0.6.73) : même genre
        # d'instrument, la banque du joueur prend cet âge en années. APRÈS le hook, qui peut
        # la remplir. Absente ou 0 → rien ne change.
        if age_graines:
            conservation.vieillir(game_state["player_seed_bank"], age_graines, start_week)
        # Option d'init « encyclopédie de démarrage » (T2). APRÈS l'opt-in Vigueur
        # et le hook de banc, comme `BANC_POST_INIT` : l'état maîtrise est prêt.
        # Champ OPTIONNEL : absent → pas d'amorçage (encyclo vierge, comportement
        # actuel, golden intact). smoke/full ne le passent jamais.
        encyclo = msg.get("encyclo_demarrage")
        if encyclo:
            _amorcer_encyclo(game_state, game_state["current_player"], encyclo)
        # Le jardin est tel que le joueur le trouve : les mesures retiennent qui est là, et le
        # désherbage de l'automate quelles espèces y sont posées (DEC-23).
        self._mesures = MesuresSousSol(self.engine, config)
        relever_especes_posees(self.engine, game_state["current_player"])
        # Monde monté : on le fige hors du ramasse-miettes (PARTAGE ①, cf. gc_pont).
        regler_gc()
        rep = {"ok": True, "engine_version": ENGINE_VERSION,
               "python": perf.interpreteur(),   # FLUIDITÉ PC ① (0.5.58)
               "lancement": LANCEMENT,          # quel commit tourne (0.6.57)
               "world": self._world_static()}
        if config in BANC_WARMUP:   # warmup F5 propre au banc (0.6.19, niche thermique ⑤)
            rep["warmup"] = BANC_WARMUP[config]
        return rep

    def cmd_list_bancs(self, msg: dict) -> dict:
        """Liste des bancs d'essai montables par `init config="<nom>"` (sprint
        dédié). Source UNIQUE = le registre Python `BANCS` (principe #1 : Python
        source de vérité) — le sélecteur Godot la LIT au lieu de dupliquer les
        noms en C#, qui se périmeraient en silence à l'ajout d'un banc (un menu
        qui ment = le piège même que ce sprint élimine, cf. D47). Lecture du
        registre, pas du moteur → appelable AVANT `init` (pour peupler le menu).

        Chaque entrée porte sa CATÉGORIE (module thématique d'origine, dérivée)
        pour que le sélecteur Godot filtre par thème sans dupliquer une table de
        classement (fenêtrage UI T1). Trié par nom → affichage déterministe."""
        return {"ok": True,
                "bancs": [{"nom": n, "categorie": banc_categorie(n)}
                          for n in sorted(BANCS)]}

    def cmd_step_week(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "step_week avant init"}
        # stdout est RÉSERVÉ au protocole : tick_semaine() ne print pas (vérifié
        # — seul run_years(verbose=True) le fait), mais on blinde contre une
        # évolution future du moteur en déviant tout print vers stderr.
        #
        # Banc d'observation perf (sprint « run éternel » ④) : on chronomètre
        # AUTOUR du tick, jamais DEDANS — le moteur n'est pas instrumenté, on
        # mesure ce que le serveur voit (règle d'or : on ajoute au SNAPSHOT, pas
        # au tick → golden intact par construction). `perf_counter` = horloge
        # monotone haute résolution, immune aux sauts d'heure système. La valeur
        # est simplement STOCKÉE sur self ; `_snapshot()` (serialize.py) la
        # relit pour composer le bloc `perf`. Aucune écriture moteur.
        # Chronique des espèces (D127) : recensement AVANT le tick, hors chrono →
        # les morts survenues depuis le tour précédent sont des gestes du joueur.
        self._chronique.avant_tick(self.engine)
        SONDE_TICK.debut()
        _t0 = time.perf_counter()
        with contextlib.redirect_stdout(sys.stderr):
            self.engine.tick_semaine()
        self._last_ms_tick = (time.perf_counter() - _t0) * 1000.0
        _mesure = SONDE_TICK.fin()
        self._annees.ajouter(self.engine, self._last_ms_tick, _mesure)
        # Capture des pires ticks (demande Nico) : soumet la durée mesurée ; le
        # traqueur ne construit un dump QUE si ce tick entre dans le top-K → coût
        # nul sur les ticks ordinaires. Hors tick moteur → golden intact.
        self._ticks.consider(self._last_ms_tick, self.engine, _mesure)
        # Voix narratives ② : consigner le `log` du tick au ledger AVANT de le
        # vider — hors tick, après la simulation, exactement comme un hook
        # `detecter()`/`tick_player_vigueur()`. L'OPT-IN se fait ici (le serveur
        # a un joueur) ; le golden tourne hors serveur → aucune clé `journal` →
        # no-op strict, golden intact (miroir du câblage Vigueur de cmd_init).
        gs = self.engine.game_state
        # `week` est DÉJÀ incrémenté par tick_semaine() (boucle.py:422) → la
        # semaine qu'on vient de simuler est `week - 1` ; le log consigné lui
        # appartient.
        # Fleurs fanées sans graines (D139 caractères ⑤) : lignes écrites HORS tick,
        # AVANT `consigner` (le carnet et la maîtrise les lisent dans le même log).
        gs["log"].extend(noter_fanaisons(gs, self._fanaisons))
        premieres_de_la_semaine(gs)
        arbres_venus_seuls(gs, gs["current_player"])
        gs["log"].extend(conservation.passer_semaine(   # DEC-21 ; les prévenues suivent le journal
            gs.get("player_seed_bank"), gs["week"],
            J.ensure_player(gs, gs["current_player"]).setdefault("graines_prevenues", {})))
        # Stress au bilan ⑤ : une mort de famine est consignée sous la cause qui a
        # miné la plante (gel, grêle, maladie…) — morts du tick tenues par la chronique.
        morts = self._chronique.morts_du_tick()
        J.consigner(gs, gs["current_player"], gs["log"], gs["week"] - 1,
                    affineur=lambda evs: affiner(evs, morts, gs["eco"]))
        # Chronique (D127) : 3ᵉ lecture du MÊME log (après `consigner` et
        # `observer_apres_tick`) — partager le flux changerait la signature de
        # `sim.journal.consigner` (moteur, hors périmètre) ; coût mesuré au ②.
        self._chronique.apres_tick(self.engine, gs["log"])
        # Page « sous-sol » (rapports courts ②) : relevés de la semaine, sans rien écrire.
        self._mesures.apres_tick(self.engine, automate=self._automate is not None)
        # Chaîne de MAÎTRISE (sprint UI voix ①) : hooks A (observer, découverte) +
        # B (detecter, crédit de palier) + révélation d'une page au palier 3. Lit
        # le MÊME `log` en lecture seule (ordre indifférent vs `consigner`), AVANT
        # de le vider. Opt-in joueur ici (même principe que `consigner`/Vigueur) →
        # golden intact (le moteur tourne sans serveur, ces hooks jamais appelés).
        observer_apres_tick(gs, gs["current_player"], gs["log"])
        # Fin de VISION (sol qui respire ⑥) : si l'effet est échu, ce que le jardinier
        # a longuement survolé lui laisse un palier durable. Hors tick, opt-in (aucune
        # vision → no-op) → golden intact.
        clore_vision(gs, gs["current_player"])
        # DRIVER des quêtes (D79 ⑤) : HORS tick, après la simulation — arrivée des
        # lettres mûres, clôture des quêtes d'état comblées, versement des récompenses.
        # Opt-in strict (aucune lettre mûre → no-op) ; le golden tourne hors serveur →
        # jamais appelé → golden intact. Les quêtes CUMULÉES, elles, se closent au hook
        # geste (plante_route), pas ici. Câblé APRÈS `consigner` (le ledger ✉ des quêtes
        # accomplies sera consigné au tick suivant, comme tout marqueur du log).
        self.avancer_quetes(gs, gs["current_player"])
        gs["log"].clear()   # borne la mémoire (cf. golden)
        # Jardinier automate (sprint jardinier_auto ⑥) : SI actif, il joue ICI, APRÈS
        # le tick, côté APPELANT — invariant H2 (jamais dans tick_semaine). Opt-in
        # strict (`self._automate` None par défaut) → no-op, golden intact. Ses gestes
        # passent par les MÊMES façades `sim.actions` que le joueur (aucune API
        # privilégiée, philo #2) ; leur effet est visible au snapshot ci-dessous.
        if self._automate is not None:
            self._automate.jouer_tick(self.engine)
            self._chronique.apres_automate(self.engine, self._automate.cueillies)   # ses morts à lui
        # Rapport des gels ① (D154) : chrono de CONSTRUCTION du snapshot ; sa mise en
        # JSON + ses octets sont mesurés par la boucle de server.py (là où la ligne naît).
        _t1 = time.perf_counter()
        snap = self._snapshot(mode_delta(self, msg))
        self._emission.snapshot_construit((time.perf_counter() - _t1) * 1000.0)
        return {"ok": True, "snapshot": snap}

    def cmd_snapshot(self, msg: dict) -> dict:
        if self.engine is None:
            return {"ok": False, "error": "snapshot avant init"}
        return {"ok": True, "snapshot": self._snapshot(mode_delta(self, msg))}

    def cmd_perf_report(self, msg: dict) -> dict:
        """Rapport perf enrichi (demande Nico) : les K pires ticks propres et
        contaminés (avec leur dump : répartition par tuile, espèces dominantes,
        segments), la tendance des 52 dernières semaines + l'état
        courant. Lu par le presse-papier Godot (touche C). PURE lecture d'un état
        déjà traqué → golden NEUTRE.

        `sans_chronique` (0.6.59) : ni `chronique` ni `sous_sol`. Ces deux blocs grossissent
        avec la partie, et les touches C et Z ne les lisent pas."""
        if self.engine is None:
            return {"ok": False, "error": "perf_report avant init"}
        # D147 : `propres` / `contamines` séparés + `fenetre` (52 dernières semaines).
        # `worst` = `propres`, gardé pour une vue pas encore migrée (tronçon ②).
        partie = {}
        if not msg.get("sans_chronique"):
            brut, sous_sol = self._chronique.brut(), self._mesures.brut(self.engine)
            partie = {"chronique": {"resume": resumer(brut, LANCEMENT),
                                    "texte": self._chronique.texte(), "brut": brut},
                      "sous_sol": {"texte": page_sous_sol(sous_sol), "brut": sous_sol}}
        return {"ok": True, **partie,
                "lancement": LANCEMENT,
                "memoire": perf.memoire(self.engine.game_state),
                "fenetre": self._ticks.stats_fenetre(),
                "propres": self._ticks.propres.dumps,
                "contamines": self._ticks.contamines.dumps,
                "worst": self._ticks.propres.dumps,
                "annees": self._annees.lignes(),
                # Rapport des gels ① (0.6.34) : coût d'émission du dernier step
                # (construction snapshot / mise en JSON / octets de la ligne).
                "emission": self._emission.valeurs(),
                "current": perf.diagnostic(
                    self.engine, getattr(self, "_last_ms_tick", None) or 0.0)}

    def cmd_fields(self, msg: dict) -> dict:
        """Mode debug champs écologiques (tranche 6·C, kickoff §8). Sans
        `field` : le REGISTRE, découvert par introspection (attributs GridField
        d'EcoFields, triés) + les 4 guildes de population (ordre trophique du
        dict). Avec `field` : les grilles par tuile, row-major. PURE lecture —
        l'overlay est un instrument, jamais une règle."""
        if self.engine is None:
            return {"ok": False, "error": "fields avant init"}
        gs = self.engine.game_state
        eco0 = next(iter(gs["eco"].values()))
        field = msg.get("field")
        if field is None:
            direct = sorted(k for k, v in vars(eco0).items()
                            if isinstance(v, GridField))
            # "vitalite" : synthèse DÉRIVÉE (méthode, pas un GridField) — ajoutée
            # explicitement au registre pour que l'overlay F6 la propose (§7③).
            # "inoculum" : idem (charge pathogène SPARSE par plot indexée par
            # famille, pas un GridField dense) — on matérialise `inoculum.total`
            # à la demande (mémoire d'inoculum ④) pour la heatmap F6.
            # `eau_haut`, `eau_milieu`, `eau_fond` : idem, calculés en part de réserve (0.6.52).
            # `n_milieu`, `n_fond`, et de même `p_`, `k_` : idem, tenus hors GridField (0.6.55).
            # `reseau_racines`, `_bois`, `_humus`, `_parasite` : idem (0.6.56).
            extra = ["vitalite", *CHAMPS_EAU, *CHAMPS_MINERAUX, *CHAMPS_RESEAUX]
            if getattr(eco0, "inoculum", None) is not None:
                extra.append("inoculum")
            # D112 ② (+ D99) : vent/lisière/turbulence TOUJOURS au registre, même
            # tant que le champ paresseux est None (servi neutre ci-dessous).
            direct = sorted(set(direct) | set(CHAMPS_NEUTRES))
            return {"ok": True,
                    "fields": direct + list(eco0.populations.keys()) + extra}
        tiles_out = {}
        for tile in gs["tiles"]:
            eco = gs["eco"][tile.tile_id]
            if field == "vitalite":
                # Cas spécial : materialise la métrique dérivée en grille
                # row-major, à la demande. PURE lecture, aucun état stocké.
                tiles_out[tile.tile_id] = {
                    "rows": eco.rows, "cols": eco.cols,
                    "values": [round(eco.vitalite(r, c), 4)
                               for r in range(eco.rows)
                               for c in range(eco.cols)]}
                continue
            if field in CHAMPS_EAU:
                # Cas spécial (trois profondeurs ⑤) : le moteur tient des mm, le pont rend
                # une part de réserve (`eau_pont.py`). PURE lecture.
                tiles_out[tile.tile_id] = {
                    "rows": eco.rows, "cols": eco.cols,
                    "values": [v for rang in carte_eau(eco, field, 4) for v in rang]}
                continue
            if field in CHAMPS_MINERAUX:
                # Cas spécial (nourriture et racines ④) : l'état du moteur, dans l'unité de
                # `n`, `p`, `k` (`mineraux_pont.py`). PURE lecture.
                tiles_out[tile.tile_id] = {
                    "rows": eco.rows, "cols": eco.cols,
                    "values": [v for rang in carte_mineraux(eco, field, 4) for v in rang]}
                continue
            if field in CHAMPS_RESEAUX:
                # Cas spécial (réseaux fongiques ④) : la densité de 0 à 1 que tient le moteur
                # (`reseaux_pont.py`). PURE lecture.
                tiles_out[tile.tile_id] = {
                    "rows": eco.rows, "cols": eco.cols,
                    "values": [v for rang in carte_reseau(eco, field, 4) for v in rang]}
                continue
            if field == "inoculum":
                # Cas spécial (mémoire d'inoculum ④) : charge pathogène TOTALE
                # par plot (Σ des familles, `inoculum.total`), matérialisée en
                # grille dense row-major à la demande. Le champ moteur est SPARSE
                # (dict par plot) → un plot sain répond 0.0. PURE lecture.
                ino = getattr(eco, "inoculum", None)
                tiles_out[tile.tile_id] = {
                    "rows": eco.rows, "cols": eco.cols,
                    "values": [round(ino.total(r, c) if ino is not None else 0.0, 4)
                               for r in range(eco.rows)
                               for c in range(eco.cols)]}
                continue
            obj = vars(eco).get(field)
            if obj is None and field in CHAMPS_NEUTRES:
                # Champ paresseux jamais calculé (aucune ceinture / aucun tick
                # d'abri) : grille NEUTRE en réponse, SANS créer le champ — le
                # moteur garde son None (son lecteur lit le même neutre) → D99,
                # neutralité golden. PURE lecture.
                tiles_out[tile.tile_id] = {
                    "rows": eco.rows, "cols": eco.cols,
                    "values": [CHAMPS_NEUTRES[field]] * (eco.rows * eco.cols)}
                continue
            if not isinstance(obj, GridField):
                obj = eco.populations.get(field) if isinstance(field, str) else None
            if not isinstance(obj, GridField):
                return {"ok": False, "error": f"champ inconnu : {field!r}"}
            # round(4) : précision d'instrument, et déterministe (cf. sprites).
            tiles_out[tile.tile_id] = {
                "rows": obj.rows, "cols": obj.cols,
                "values": [round(v, 4) for row in obj.data for v in row]}
        return {"ok": True, "field": field, "tiles": tiles_out}
