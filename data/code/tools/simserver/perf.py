"""
SYMBIOSE — tools/simserver/perf.py
Banc d'observation perf (sprint « stabilisation perf en run éternel », tronçon ④).

Petit assembleur du bloc `perf` du snapshot : trois observables PUR-LECTURE que
l'overlay debug F4 côté Godot affiche pour vérifier, EN JEU, que la stabilisation
③ tient — que `N plantes` PLAFONNE et que `ms/tick` ne DÉRIVE plus d'année en
année (le crash du monde complet venait de N non borné, cf. 00_etat ①/③).

Règle d'or du serveur : ADAPTATEUR, pas moteur. Ce module n'écrit RIEN dans la
simulation — il lit une durée déjà chronométrée AUTOUR du tick (commands.py),
compte les plantes du snapshot et interroge l'OS pour la mémoire du process.
Golden NEUTRE par construction : le golden tourne hors serveur, ce bloc n'existe
jamais pour lui.
"""
from __future__ import annotations

import ctypes
import json
import os
import platform
import sys

from sim.engine import saison_de
from sim.temps_impose import temps_force
from sim.weather import weather_state

# `resource` est POSIX-only. La VM (Debian) et la cible de jeu (le F5 de Nico)
# l'ont ; on blinde tout de même l'import pour ne jamais casser le snapshot si un
# jour le serveur tourne sur une plateforme sans (RSS devient simplement None).
try:
    import resource
except ImportError:            # pragma: no cover — plateforme non-POSIX
    resource = None


class _CompteursMemoireWindows(ctypes.Structure):
    """`PROCESS_MEMORY_COUNTERS` de l'API Windows, dans l'ordre exact de ses champs."""
    _fields_ = [("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t)]


def _memoire_windows() -> _CompteursMemoireWindows | None:
    """Compteurs mémoire sous Windows, où `resource` n'existe pas. Instrument : tout
    échec rend None, jamais une exception qui casserait le snapshot."""
    if sys.platform != "win32":
        return None
    try:
        kernel32 = ctypes.windll.kernel32
        kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        kernel32.K32GetProcessMemoryInfo.argtypes = (
            ctypes.c_void_p, ctypes.POINTER(_CompteursMemoireWindows), ctypes.c_ulong)
        c = _CompteursMemoireWindows()
        c.cb = ctypes.sizeof(c)
        ok = kernel32.K32GetProcessMemoryInfo(
            kernel32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return c if ok else None
    except (AttributeError, OSError):
        return None


def defauts_de_page() -> int | None:
    """Compteur cumulé de défauts de page : défauts majeurs sous POSIX, tous les
    défauts sous Windows. None si la plateforme ne l'expose pas."""
    if resource is not None:
        return resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    c = _memoire_windows()
    return None if c is None else c.PageFaultCount


def rss_mo() -> float | None:
    """Mémoire résidente (RSS) du process serveur, en méga-octets — ou None si
    la plateforme ne l'expose pas.

    `ru_maxrss` est le PIC de RSS depuis le lancement (choix assumé, cf. le
    profileur ① `tools/profile_memoire.py` qui utilise la même source) : sur
    Linux il est en KILO-octets → /1024 pour des Mo. C'est l'observable qui doit
    se STABILISER une fois N borné (③). Elle ne se stabilise PAS : +5,5 Mo par an
    [une partie de 162 ans au PC, automate allumé, pic], à nombre de plantes égal.
    Un pic ne redescend jamais : pour chercher la fuite, lire `memoire()`."""
    if resource is None:
        c = _memoire_windows()   # même sens que `ru_maxrss` : le pic
        return None if c is None else round(c.PeakWorkingSetSize / (1024.0 * 1024.0), 1)
    kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(kb / 1024.0, 1)


def rss_actuel_mo() -> float | None:
    """Mémoire résidente du MOMENT, en méga-octets, là où `rss_mo` rend le pic. None si
    la plateforme ne l'expose pas. Linux : ligne `VmRSS` de `/proc/self/status`, en Ko."""
    c = _memoire_windows()
    if c is not None:
        return round(c.WorkingSetSize / (1024.0 * 1024.0), 1)
    try:
        with open("/proc/self/status", encoding="ascii") as f:
            ko = next(l.split()[1] for l in f if l.startswith("VmRSS:"))
        return round(int(ko) / 1024.0, 1)
    except (OSError, StopIteration, ValueError):
        return None


def memoire(game_state: dict) -> dict:
    """Bloc `memoire` du rapport : pic, mémoire du moment, et nombre d'éléments des listes
    qu'une longue partie remplit. `journal` (le carnet) est borné par joueur
    (`sim.journal.JOURNAL_MAX`) : il sert de témoin, une liste qui ne doit pas monter."""
    banque = game_state.get("player_seed_bank")
    return {
        "actuelle_mo": rss_actuel_mo(), "pic_mo": rss_mo(),
        "listes": {
            "automate_journal": len(game_state.get("automate_journal", ())),
            "journal": sum(len(j["entries"]) for j in game_state.get("journal", {}).values()),
            "player_seed_bank": 0 if banque is None else banque.count(),
        }}


class EmissionStep:
    """Coût d'ÉMISSION de la réponse `step_week` (rapport des gels ①, D154 D5) : durée
    de construction du snapshot (`_snapshot`, commands.py), durée de sa mise en JSON
    (boucle de `server.py`, là où la ligne est réellement produite) et taille de la
    ligne émise en octets. Sert à ventiler le tick vu par le client (moteur /
    sérialisation / transport / parse).

    Une mesure ne peut pas figurer dans le message qu'elle chronomètre : le snapshot
    du step N est construit AVANT sa propre mise en JSON. D'où deux états : `_ms_snap_en_cours`
    (step N, posé après `_snapshot`) et le trio TERMINÉ du step précédent, que le bloc
    `perf` du step N expose (clés suffixées `_step_prec`). `emis()` bascule l'un dans
    l'autre une fois la ligne produite. Pure lecture d'horloge, hors tick → golden NEUTRE."""

    def __init__(self):
        self._ms_snap_en_cours: float | None = None
        self.ms_snapshot: float | None = None   # dernier step ÉMIS
        self.ms_json: float | None = None
        self.octets: int | None = None

    def snapshot_construit(self, ms: float) -> None:
        """Durée de `_snapshot` du step en cours (pas encore émis)."""
        self._ms_snap_en_cours = ms

    def emis(self, ms_json: float, octets: int) -> None:
        """La ligne du step vient d'être produite : le step en cours devient « dernier émis »."""
        self.ms_snapshot, self._ms_snap_en_cours = self._ms_snap_en_cours, None
        self.ms_json, self.octets = ms_json, octets

    def valeurs(self) -> dict:
        """Le trio du dernier step émis (None avant le premier) — pour `perf_report`."""
        r = lambda v: None if v is None else round(v, 1)
        return {"ms_snapshot": r(self.ms_snapshot), "ms_json": r(self.ms_json),
                "octets": self.octets}


def perf_block(ms_tick: float | None, n_plants: int,
               emission: EmissionStep | None = None) -> dict:
    """Assemble le bloc `perf` du snapshot. `ms_tick` = durée du dernier
    tick_semaine() mesurée par commands.py (None tant que rien n'a été simulé —
    ex. le snapshot post-init) ; `n_plants` = plantes VIVANTES du snapshot ;
    `rss_mo` = pic RSS du serveur. Arrondis d'instrument, déterministes en
    valeur (la mesure de temps/mémoire ne l'est pas — c'est un compteur debug,
    hors golden)."""
    return {
        "ms_tick": None if ms_tick is None else round(ms_tick, 1),
        "n_plants": n_plants,
        "rss_mo": rss_mo(),
        # Rapport des gels ① (0.6.34) : coût d'émission du STEP PRÉCÉDENT (cf. EmissionStep).
        **{f"{k}_step_prec": v
           for k, v in (emission or EmissionStep()).valeurs().items()},
    }


def interpreteur() -> dict:
    """Quel Python fait tourner le moteur (FLUIDITÉ PC ①, D116) : version et
    exécutable lancés par le pont. Au PC de Nico, `python` peut être un autre
    interpréteur que celui de la VM (version, build) — le rapport de banc doit le
    dire pour comparer les ticks. Binaire gelé (PyInstaller) : `executable` = le
    binaire lui-même. Lu UNE fois à l'init → coût nul, golden NEUTRE (hors tick)."""
    return {"version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "executable": sys.executable}


# --- Capture des pires ticks (demande Nico 2026-07-05) -----------------------
# « La simu sauvegarde les perfs les plus mauvaises (ticks les plus longs) et
# l'état global à ce moment. » Objectif : investiguer QUELLE configuration coûte
# cher sans rejouer six ans à la main. Deux étages complémentaires :
#   - le PROFILEUR headless (tools/profile_monde.py) dit quelle PHASE coûte ;
#   - ce traqueur dit, EN JEU, quelle CONFIGURATION (compteurs par tuile/espèce/
#     segments) accompagnait le pire tick. Dump diagnostique LÉGER, non
#     rechargeable (choix Nico) — assez pour comprendre, pas pour recharger.
# Purement observationnel côté serveur → golden NEUTRE (le golden tourne hors
# serveur, ce code n'existe jamais pour lui).

# Dossier des dumps sur disque (artefacts runtime, gitignorés). Relatif au cwd du
# serveur (data/code/, cf. lancement du pont).
PERF_DUMP_DIR = "perf_dumps"


def diagnostic(engine, ms_tick: float, mesure: dict | None = None) -> dict:
    """État global CONDENSÉ au tick courant : de quoi comprendre pourquoi il a
    coûté cher (répartition des plantes et des segments — les deux moteurs du
    coût lumière+empreintes, cf. profile_monde). Lit directement `game_state`
    (pas le snapshot sérialisé) : self-suffisant et bon marché. Appelé RAREMENT
    (nouveau record uniquement) → coût négligeable, `len(p.segments)` = O(1).
    `mesure` = sonde du tick (`perf_tick.py`), None pour l'état courant du rapport."""
    gs = engine.game_state
    # Le tick mesuré est la semaine qu'on VIENT de simuler : `week` est déjà
    # incrémenté (boucle.py) → la semaine du tick est `week - 1` (cf. commands.py).
    week = gs["week"] - 1
    par_tuile: dict[str, dict] = {}
    par_espece: dict[str, int] = {}
    n_plants = n_segments = 0
    for tile in gs["tiles"]:
        tp = ts = 0
        for p in tile.plants:
            if not p.is_alive:
                continue
            tp += 1
            ts += len(p.segments)
            nom = p.plant_class.name   # nom affiché, français (D141)
            par_espece[nom] = par_espece.get(nom, 0) + 1
        par_tuile[tile.tile_id] = {"plants": tp, "segments": ts}
        n_plants += tp
        n_segments += ts
    event, temp, _ = weather_state(gs.get("seed", 42), week, temps_force(gs, week))
    return {
        "ms_tick": round(ms_tick, 1),
        "week": week, "year": (week - 1) // 52 + 1,
        "saison": saison_de(((week - 1) % 52) + 1),
        "meteo": event.kind, "temperature": round(temp, 1),
        "sonde": mesure,
        "n_plants": n_plants, "n_segments": n_segments,
        "rss_mo": rss_mo(),
        "par_tuile": par_tuile,
        # Espèces COMPRESSÉES (D147 R4) : la liste complète, presque identique d'un
        # tick à l'autre, faisait la moitié du rapport. Les 3 plus abondantes (le
        # coupable saute aux yeux) + le nombre d'espèces suffisent à la perf ; le
        # bilan par an (`perf_annees`) et la chronique gardent le détail.
        "dominantes": [[nom, n] for nom, n in
                       sorted(par_espece.items(), key=lambda kv: -kv[1])[:3]],
        "n_especes": len(par_espece),
    }


class WorstTicks:
    """Garde en mémoire les K pires ticks (durée décroissante), chacun avec son
    dump diagnostique. Chaque NOUVEAU record absolu est aussi écrit sur disque
    (JSON lisible) pour analyse hors ligne. Mémoire bornée à K → coût run-éternel
    nul. Alimenté après chaque tick par `consider`. `persister=False` : jamais
    d'écriture disque (classement des ticks contaminés, cf. `perf_fenetre.py`)."""

    def __init__(self, k: int = 5, persister: bool = True):
        self.k = k
        self.persister = persister
        self.dumps: list[dict] = []   # triés par ms_tick décroissant

    def consider(self, ms_tick: float | None, engine,
                 mesure: dict | None = None) -> dict | None:
        """Soumet la durée du dernier tick. Ne construit le dump (coûteux) QUE si
        le tick entre dans le top-K — les ticks ordinaires ne paient rien. Écrit
        sur disque seulement pour un nouveau record ABSOLU (rang 0) → peu de
        fichiers, chacun un vrai pire cas. Retourne le dump créé, ou None."""
        if ms_tick is None:
            return None
        # Rejeté d'emblée s'il ne bat même pas la moins pire des K entrées.
        if len(self.dumps) >= self.k and ms_tick <= self.dumps[-1]["ms_tick"]:
            return None
        is_record = not self.dumps or ms_tick > self.dumps[0]["ms_tick"]
        dump = diagnostic(engine, ms_tick, mesure)
        self.dumps.append(dump)
        self.dumps.sort(key=lambda d: -d["ms_tick"])
        del self.dumps[self.k:]
        if is_record and self.persister:
            self._persist(dump)
        return dump

    def _persist(self, dump: dict) -> None:
        """Écrit le dump en JSON lisible. Le disque n'est pas critique (le top-K
        mémoire suffit au rapport) → toute erreur d'I/O est avalée."""
        try:
            os.makedirs(PERF_DUMP_DIR, exist_ok=True)
            path = os.path.join(
                PERF_DUMP_DIR,
                f"pire_s{dump['week']:04d}_{int(dump['ms_tick'])}ms.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(dump, f, ensure_ascii=False, indent=2)
        except OSError:
            pass
