"""
SYMBIOSE — tools/simserver/server.py
Assemblage de `SimServer` (les trois mixins) + la boucle stdin/stdout qui
applique le framing du protocole (1 ligne = 1 message JSON). Cœur d'orchestration
du pont — la logique des commandes vit dans commands/actions/serialize.
"""
from __future__ import annotations
import json
import sys
import time

from .commands import CommandsMixin
from .actions import ActionsMixin
from .actions_cibles import CiblesMixin
from .serialize import SerializeMixin
from .voix import VoixMixin
from .courrier import CourrierMixin
from .maitrise_cmds import MaitriseCmdsMixin
from .palette_cmd import PaletteCmdMixin
from .automate_cmd import AutomateCmdMixin
from .vision_cmds import VisionCmdsMixin
from .fenetre_meteo_pont import LettreActionMixin
from .outils_pont import OutilsCmdMixin
from .appentis_pont import AppentisCmdMixin
from .etabli_pont import EtabliCmdMixin
from .atelier_pont import AtelierCmdMixin
from .catalogue_pont import CatalogueCmdMixin
from .tonne_pont import TonneCmdMixin
from .trou_pont import TrouCmdMixin
from .reserve_pont import ReserveCmdMixin
from .segments_pont import SegmentsVue
from .pont_delta import DeltaPont
from .perf import EmissionStep


class SimServer(CommandsMixin, ActionsMixin, CiblesMixin, SerializeMixin, VoixMixin,
                CourrierMixin, MaitriseCmdsMixin, PaletteCmdMixin, AutomateCmdMixin,
                VisionCmdsMixin, LettreActionMixin, OutilsCmdMixin, AppentisCmdMixin,
                CatalogueCmdMixin, AtelierCmdMixin, EtabliCmdMixin,
                TonneCmdMixin, TrouCmdMixin, ReserveCmdMixin):
    """État du serveur : un Engine (ou None avant `init`). Dispatch des commandes."""

    def __init__(self):
        self.engine = None
        # Jardinier automate (sprint jardinier_auto ⑥) : None tant qu'on ne l'a pas
        # activé (`automate on`). Opt-in strict → F5 par défaut inchangé.
        self._automate = None
        # Segments ALLÉGÉS pour la vue (FLUIDITÉ AN 2 ③, 0.5.57) : sans `auxin`,
        # flottants arrondis, vecteurs en cache (cf. segments_pont).
        # `structure_to_dict()` reste le format complet (save/tests).
        self._segments_vue = SegmentsVue()
        # Segments EN DELTA (FLUIDITÉ PC LEVIERS ④, 0.6.0) : « dernier envoyé » à la
        # vue, servi seulement aux requêtes qui portent `delta` (cf. pont_delta).
        self._delta = DeltaPont()
        # Rapport des gels ① (0.6.34) : coût d'émission de la réponse step_week.
        self._emission = EmissionStep()


def main() -> int:
    server = SimServer()
    dispatch = {"init": server.cmd_init,
                "step_week": server.cmd_step_week,
                "snapshot": server.cmd_snapshot,
                # Rapport perf enrichi (demande Nico) : top-K pires ticks + état
                # courant, lu par le presse-papier Godot (touche C). Read-only.
                "perf_report": server.cmd_perf_report,
                "action": server.cmd_action,
                "fields": server.cmd_fields,
                # Lire sous terre ③ (0.6.64) : les parois d'un trou, sur une parcelle creusée.
                "coupe": server.cmd_coupe,
                "list_bancs": server.cmd_list_bancs,
                # Voix narratives (read-only, sprint UI voix ①) : consultation des
                # 4 dispositifs. LECTURE seule — l'achat magazine passe par `action`.
                "carnet": server.cmd_carnet,
                "encyclopedie": server.cmd_encyclopedie,
                "pages": server.cmd_pages,
                "magazine": server.cmd_magazine,
                # Courrier des quêtes (read-only, D79 ⑤) : les lettres actives +
                # accomplies du joueur, avec avancement diégétique. Le DRIVER (arrivée
                # + clôture + récompenses) vit hors tick dans step_week, pas ici.
                "courrier": server.cmd_courrier,
                # Lien d'une lettre sans désir (FENÊTRE MÉTÉO ③, 0.6.28) : l'action a
                # lieu tout de suite (marqueur posé, lettre close) ; écriture joueur.
                "lettre_action": server.cmd_lettre_action,
                # Atelier : vitrine READ-ONLY, VIDE depuis outils incarnés ④ (0.6.33) —
                # l'Atelier ne vend plus, on commande au catalogue (ci-dessous).
                "atelier": server.cmd_atelier,
                # Outils incarnés ① (0.6.30) : l'outil est un OBJET — le saisir (jardin
                # ou atelier), le reposer au point du dernier clic, le ranger à l'abri.
                "saisir_outil": server.cmd_saisir_outil,
                "reposer_outil": server.cmd_reposer_outil,
                "ranger_outil": server.cmd_ranger_outil,
                # Inventaire des outils ① (0.6.36) : poser un outil porté au jardin.
                "poser_outil": server.cmd_poser_outil,
                # Eau de l'arrosoir ① (0.6.48) : le remplir au puits ou à la rivière.
                "remplir": server.cmd_remplir,
                # Tonne à eau ① (0.6.49) : la poser au pied d'un mur, la vider.
                "poser_tonne": server.cmd_poser_tonne,
                "vider_tonne": server.cmd_vider_tonne,
                # Récolte gardée ④ (0.6.71) : manger, sécher, graines, compost sur l'étagère.
                "reserve": server.cmd_reserve,
                # Outils incarnés ② (0.6.31) : affûter la lame d'un outil rangé.
                "affuter": server.cmd_affuter,
                # Intérieur atelier ① (0.6.45) : brosse et huile de lin, à l'Atelier.
                "derouiller": server.cmd_derouiller,
                "huiler": server.cmd_huiler,
                # Outils incarnés ③ (0.6.32) : l'Atelier construit depuis l'appentis.
                "construire": server.cmd_construire,
                # Atelier bâti ① (0.6.41) : poser l'Atelier sur le jardin (après la
                # lettre de Gaston), le démonter.
                "poser_atelier": server.cmd_poser_atelier,
                "demonter_atelier": server.cmd_demonter_atelier,
                # Atelier bâti ③ (0.6.42) : verdict de pose SANS l'appliquer (pose
                # fantôme de la vue) ; DEBUG : forcer la lettre de Gaston (Maj+F10).
                "sonder_atelier": server.cmd_sonder_atelier,
                "debug_atelier": server.cmd_debug_atelier,
                # Outils incarnés ④ (0.6.33) : commander au catalogue (= magazine étendu
                # aux objets) ; le colis arrive S+1 à la boîte aux lettres, on le prend.
                "commander_objet": server.cmd_commander_objet,
                "prendre_colis": server.cmd_prendre_colis,
                # Aide au jardinier (retour F5, debug d'abord) : remèdes des
                # problèmes récents d'une espèce, gatables par la maîtrise.
                "aide": server.cmd_aide,
                # Observation par SURVOL (retour F5 : voir une plante ≠ l'observer)
                # + raccourcis DEBUG (forcer palier / observer tout / reset).
                "observer": server.cmd_observer,
                # Légende des signes (PLANTE ASSEMBLÉE ⑥, 0.5.46) : corpus statique
                # des descriptions VISIBLES (signes + bêtes) pour l'info-bulle ⑦.
                "legende": server.cmd_legende,
                # Les êtres PARLENT sous vision (sol qui respire ⑥, 0.5.54) : phrases
                # au survol ; hors vision → liste vide. Écriture bornée au compteur
                # de survols de la vision (ce qui en reste).
                "parler": server.cmd_parler,
                # Palette de gestes ⑤ (write) : persiste le layout curé + les
                # macros de l'avatar (bornée à l'état joueur, opt-in → golden intact).
                "palette": server.cmd_palette,
                # Jardinier automate (sprint jardinier_auto ⑥) : monte/démonte
                # l'automate en OPTION F5 + pousse des objectifs (planification).
                # La boucle joue dans step_week (hors tick, H2) ; ceci ne fait que
                # le contrôle. Opt-in → golden intact.
                "automate": server.cmd_automate,
                # Mode testeur (gestes lisibles ⑤) : plan de test du banc, en lecture ;
                # la vue le joue ensuite geste par geste par `action` (chemin du clic).
                "plan_test": server.cmd_plan_test,
                "debug": server.cmd_debug}
    # 1 ligne lue = 1 réponse écrite. EOF (Godot mort sans quit) → fin de boucle.
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        quit_after = False
        cmd = None
        try:
            msg = json.loads(line)
            if not isinstance(msg, dict):
                resp = {"ok": False, "error": "message JSON non-objet"}
            else:
                cmd = msg.get("cmd")
                if cmd == "quit":
                    resp, quit_after = {"ok": True}, True
                elif cmd in dispatch:
                    resp = dispatch[cmd](msg)
                else:
                    resp = {"ok": False, "error": f"commande inconnue : {cmd!r}"}
        except Exception as e:                       # le serveur survit à tout
            resp = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        # Compact (1 ligne) + sort_keys (stable entre runs → déterminisme
        # vérifiable byte-à-byte). flush OBLIGATOIRE : sans lui la réponse
        # reste dans le buffer et Godot attend indéfiniment (piège n°1 des pipes).
        # Rapport des gels ① (D154 D5) : la mise en JSON est chronométrée ICI, seul
        # endroit où la ligne naît (une seule sérialisation). `ensure_ascii` (défaut)
        # → ligne 100 % ASCII : len() = octets émis (hors « \n » final).
        _t0 = time.perf_counter()
        ligne = json.dumps(resp, sort_keys=True, separators=(",", ":"))
        if cmd == "step_week" and resp.get("ok"):
            server._emission.emis((time.perf_counter() - _t0) * 1000.0, len(ligne))
        print(ligne, flush=True)
        if quit_after:
            break
    return 0
