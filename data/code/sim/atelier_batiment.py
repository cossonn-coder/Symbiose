"""
SYMBIOSE — sim/atelier_batiment.py
L'ATELIER BÂTI, objet du monde posé sur des plots (sprint ATELIER BÂTI ①, D153 §4).
Spec : `docs/joueur/outils/conception_atelier_eau.md` §4 (G1-G7).

Le joueur POSE l'Atelier sur son jardin : décision réelle, de la terre cultivable
sacrifiée contre un abri et un lieu où construire. Rien n'est donné :
  - la lettre de Gaston (`lettre_atelier_gaston`, `sim/quetes_corpus.py`) arrive
    après la première casse ; son désir = des PERCHES de charpente à l'appentis ;
    comblé, Gaston « vient aider » (hors écran) → marqueur `atelier_permis` ;
  - `poser_atelier` : emprise 6×4 plots (300×200 cm), orientation 0-3, DANS une seule
    tuile. Refus SANS dépense sur un ligneux, une structure, une mare, un second
    Atelier, sans permis ou sans les perches. Payé en entier (perches + Vigueur) ou
    rien. Les herbacées sous l'emprise sont arrachées par le chemin d'arrachage
    existant (`appliquer_deracinage`) : elles gisent en litière, aucune mort scriptée ;
  - CHANTIER `SEMAINES_CHANTIER` semaines (hook hebdo de la boucle, gardé) → `bati` ;
  - `demonter_atelier` : la moitié du bois revient en bois mêlé, le sol se libère
    mais reste TASSÉ (`structure_sol` dégradée — la mémoire du sol, philo #4).

Sous l'emprise, dès la pose : `Tile.plots_couverts` — rien n'y lève ni ne s'y plante
(`Tile.add_plant` refuse), la pluie n'y tombe pas (`tick_hydrology(plots_secs=…)`).
Le masque est posé et retiré ICI, hors tick : aucun reset de tick ne le touche.

Les EFFETS de milieu du bâtiment (ombre, mur chaud, vent, égout, nichoirs) sont le
tronçon ② ; la vue, le ③. Ici : l'état, la pose, le chantier, le démontage.

État : `game_state["atelier"][player] = {tile, r0, c0, orientation, etat
(chantier|bati), semaine_pose, masse_bois}`. OPT-IN : la clé n'existe qu'après une
pose → golden intact. Zéro RNG. COUCHES : niveau `sim` au-dessus des actions
(importe `sim.actions.gestes` pour l'arrachage, `sim.appentis`, `sim.vigueur`).
"""
from __future__ import annotations

from constants import PLOT_CM
from sim import appentis as AP
from sim import puits, vigueur
from sim.actions.deblocage import _a_evenement
from sim.actions.gestes import appliquer_deracinage
from sim.outils_usure import ATELIER, lieu_abri

CLE = "atelier"
MARQUEUR_PERMIS = "atelier_permis"

# --- Placeholders de calibrage F5 ------------------------------------------------
N_PERCHES = 6               # le désir de Gaston (même valeur que la lettre du corpus)
PERCHE_DIAM_MIN = 4.0       # charpente : au moins gros comme le poignet d'un enfant (cm)
PERCHE_SEC_MIN = 1.0        # « qui ont séché un été » : fagot entièrement sec
# Une PERCHE se compte en MASSE, pas en fagots : les brins coupés la même semaine
# FUSIONNENT en un seul fagot (`appentis.garder_fagot`). ~1 m de brin au barème
# `BOIS_PAR_CM` (0,03 / cm).
MASSE_PERCHE = 3.0
COUT_ATELIER = 40.0         # Vigueur de la pose (Gaston aide, le gros œuvre reste à toi)
COUT_DEMONTER = 15.0        # modéré
SEMAINES_CHANTIER = 3
PART_BOIS_RECUP = 0.5       # au démontage, la moitié du bois revient (bois mêlé)
TASSEMENT = 0.3             # `structure_sol` × (1 − TASSEMENT) sous l'ancienne emprise
LONG_PLOTS, LARG_PLOTS = 6, 4
# Orientation k = la façade LONGUE (porte + avant-toit) regarde ORIENTATIONS[k].
# k pair → bâtiment allongé est-ouest (6 colonnes × 4 lignes), impair → nord-sud.
ORIENTATIONS = ("sud", "est", "nord", "ouest")
MARAIS_MIN = 0.5            # un plot de marais installé est une mare : on n'y bâtit pas
_STRUCTURES = "une structure"


# --- Lecture ------------------------------------------------------------------
def lire(game_state: dict, player: str) -> dict | None:
    """L'Atelier de l'avatar, ou None. Lecture pure."""
    return (game_state.get(CLE) or {}).get(player)


def est_permis(game_state: dict, player: str) -> bool:
    """Gaston est-il venu (désir comblé) ? Le geste de pose n'existe qu'après."""
    return _a_evenement(game_state, player, MARQUEUR_PERMIS)


def dimensions(orientation: int) -> tuple[int, int]:
    """(lignes, colonnes) de l'emprise selon l'orientation."""
    return (LARG_PLOTS, LONG_PLOTS) if orientation % 2 == 0 else (LONG_PLOTS, LARG_PLOTS)


def emprise(tile, x_cm: float, y_cm: float, orientation: int):
    """(r0, c0, lignes, colonnes) de l'emprise CENTRÉE sur le point tuile-local
    (x_cm, y_cm), ou None si elle déborde de la tuile (une seule tuile, plus simple :
    un bâtiment à cheval sur un chemin de pierre n'a pas de sens au plot)."""
    rows, cols = dimensions(orientation)
    r0 = round(y_cm / PLOT_CM - rows / 2.0)
    c0 = round(x_cm / PLOT_CM - cols / 2.0)
    if r0 < 0 or c0 < 0 or r0 + rows > tile.grid_rows or c0 + cols > tile.grid_cols:
        return None
    return r0, c0, rows, cols


def plots_de(r0: int, c0: int, rows: int, cols: int) -> frozenset:
    return frozenset((r, c) for r in range(r0, r0 + rows) for c in range(c0, c0 + cols))


def _fagots_perches(game_state: dict, player: str) -> list:
    """Les fagots qui font de la charpente : droits, secs, assez gros."""
    ap = AP.lire(game_state, player)
    return [f for f in (ap or {}).get("fagots", ())
            if f["droit"] and f["sec"] >= PERCHE_SEC_MIN
            and f["diam_cm"] >= PERCHE_DIAM_MIN]


def perches_disponibles(game_state: dict, player: str) -> int:
    """Combien de perches de charpente attendent à l'appentis (comptées en masse)."""
    masse = sum(f["masse"] for f in _fagots_perches(game_state, player))
    return int(masse / MASSE_PERCHE + 1e-9)


_BANDES_PERCHES = ("pas encore une perche à l'abri", "quelques perches sèchent",
                   "presque de quoi monter une charpente", "les perches sont prêtes")


def eval_perches(game_state: dict, player: str | None, n: int):
    """Évaluateur de la condition de quête `("perches_appentis", n)` → (comblée,
    phrase diégétique sans chiffre)."""
    k = perches_disponibles(game_state, player) if player is not None else 0
    ratio = k / n if n > 0 else 1.0
    i = 3 if ratio >= 1.0 else (2 if ratio >= 2 / 3 else (1 if ratio >= 1 / 3 else 0))
    return k >= n, _BANDES_PERCHES[i]


# --- Refus (aucune dépense) -------------------------------------------------------
def _obstacle(game_state: dict, tile, eco, plots: frozenset) -> str | None:
    """Ce qui empêche de bâtir sur `plots`, ou None."""
    for p in tile.plants:
        if p.is_alive and p.position in plots and getattr(p.plant_class, "ligneux", False):
            return "un ligneux pousse là, il faudrait bâtir ailleurs"
    if any(s.plot in plots for s in eco.structures or ()):
        return f"{_STRUCTURES} occupe déjà la place"
    for s in tile.supports:
        if (int(s.y_cm // PLOT_CM), int(s.x_cm // PLOT_CM)) in plots:
            return f"{_STRUCTURES} occupe déjà la place"
    if any(puits.touche(game_state, tile.origin_x_cm + c * PLOT_CM, tile.origin_y_cm + r * PLOT_CM,
                        tile.origin_x_cm + (c + 1) * PLOT_CM, tile.origin_y_cm + (r + 1) * PLOT_CM)
           for r, c in plots):
        return "le puits est là, il faudrait bâtir ailleurs"
    for ctn in game_state.get("containers", ()):
        if ctn.tile_eco is eco and ctn.tile_rc in plots:
            return f"{_STRUCTURES} occupe déjà la place"
    if any((r, c) in plots for r, c, _ in eco.sources or ()):
        return "c'est une mare, on n'y bâtit pas"
    mem = eco.marais_memory
    if mem is not None and any(mem.at_plot(r, c) >= MARAIS_MIN for r, c in plots):
        return "c'est une mare, on n'y bâtit pas"
    return None


def _payer_vigueur(game_state: dict, player: str, cout: float) -> bool:
    """Payé EN ENTIER ou rien (on ne draine pas un joueur qu'on refuse)."""
    if not game_state.get("options", {}).get(player, {}).get("vigueur_infinie", False):
        if vigueur.ensure_player(game_state, player)["courante"] < cout:
            return False
    return vigueur.spend(game_state, player, cout) >= 1.0


def _consommer_perches(game_state: dict, player: str) -> float:
    """Retire `N_PERCHES` perches (en masse) des fagots de charpente, plus vieux d'abord."""
    reste = N_PERCHES * MASSE_PERCHE
    for f in _fagots_perches(game_state, player):
        pris = min(reste, f["masse"])
        AP.retirer(game_state, player, f, pris)
        reste -= pris
        if reste <= 1e-9:
            break
    return N_PERCHES * MASSE_PERCHE


def _log(game_state: dict, ligne: str) -> None:
    log = game_state.get("log")
    if log is not None:
        log.append(ligne)


# --- Gestes -----------------------------------------------------------------------
def poser_atelier(game_state: dict, player: str, tile, eco, x_cm: float, y_cm: float,
                  orientation: int) -> tuple[bool, str]:
    """Pose l'Atelier (chantier) centré sur le point tuile-local. → (fait, message)."""
    if orientation not in range(len(ORIENTATIONS)):
        return False, f"orientation inconnue : {orientation!r}"
    if not est_permis(game_state, player):
        return False, "tu n'as encore personne pour t'aider à bâtir"
    if lire(game_state, player) is not None:
        return False, "tu as déjà un atelier"
    emp = emprise(tile, x_cm, y_cm, orientation)
    if emp is None:
        return False, "pas assez de place dans cette parcelle"
    plots = plots_de(*emp)
    refus = _obstacle(game_state, tile, eco, plots)
    if refus is not None:
        return False, refus
    if perches_disponibles(game_state, player) < N_PERCHES:
        return False, "pas assez de perches sèches à l'appentis"
    if not _payer_vigueur(game_state, player, COUT_ATELIER):
        return False, "trop las pour bâtir"
    masse = _consommer_perches(game_state, player)
    for p in list(tile.plants):          # herbacées sacrifiées : arrachées, en litière
        if p.is_alive and p.position in plots:
            appliquer_deracinage(p, eco)
    tile.plots_couverts = tile.plots_couverts | plots
    r0, c0, _, _ = emp
    game_state.setdefault(CLE, {})[player] = {
        "tile": tile.tile_id, "r0": r0, "c0": c0, "orientation": orientation,
        "etat": "chantier", "semaine_pose": game_state.get("week", 0),
        "masse_bois": masse}
    _log(game_state, f"  🔨 Atelier en chantier ({tile.tile_id})")
    return True, "le chantier de l'atelier commence"


def tick_chantier(game_state: dict) -> None:
    """Pas HEBDOMADAIRE (couche joueur, après le tick écologique) : un chantier posé
    depuis `SEMAINES_CHANTIER` semaines devient un Atelier bâti. No-op sans Atelier."""
    week = game_state.get("week", 0)
    for player in sorted(game_state.get(CLE) or {}):
        at = game_state[CLE][player]
        if at["etat"] == "chantier" and week - at["semaine_pose"] + 1 >= SEMAINES_CHANTIER:
            at["etat"] = "bati"
            tile = _tuile(game_state, at["tile"])
            if tile is not None:             # ② : bûches percées sous l'avant-toit
                from sim.atelier_milieu import nichoirs   # paresseux (il nous importe)
                tile.nichoirs = nichoirs(at)
            _log(game_state, f"  🏠 Atelier bâti ({at['tile']})")


def _tuile(game_state: dict, tile_id: str):
    return next((t for t in game_state.get("tiles") or () if t.tile_id == tile_id), None)


def demonter_atelier(game_state: dict, player: str) -> tuple[bool, str]:
    """Démonte l'Atelier (bâti ou en chantier). → (fait, message)."""
    at = lire(game_state, player)
    if at is None:
        return False, "pas d'atelier à démonter"
    if not _payer_vigueur(game_state, player, COUT_DEMONTER):
        return False, "trop las pour démonter"
    tile = _tuile(game_state, at["tile"])
    plots = plots_de(at["r0"], at["c0"], *dimensions(at["orientation"]))
    if tile is not None:
        tile.plots_couverts = tile.plots_couverts - plots
        tile.nichoirs = ()                   # ② : les bûches partent avec le bois
        sol = game_state["eco"][tile.tile_id].structure_sol
        for r, c in sorted(plots):        # sol tassé par les murs et les pas
            sol.set(r, c, sol.at_plot(r, c) * (1.0 - TASSEMENT))
    AP.ajouter_bois_mele(game_state, player, at["masse_bois"] * PART_BOIS_RECUP, 0.0)
    for outil, obj in ((game_state.get("outils_objets") or {}).get(player) or {}).items():
        if obj["lieu"] == ATELIER:   # ABRI DE JARDIN ① : à l'abri s'il existe (hache : appentis)
            lieu = lieu_abri(game_state, outil)
            obj.update(lieu=lieu, retour=lieu)
    from sim import tonne                # TONNE À EAU ① : paresseux (elle nous importe)
    tonne.reprendre(game_state, player, "atelier")
    del game_state[CLE][player]
    _log(game_state, f"  🪵 Atelier démonté ({at['tile']})")
    return True, "l'atelier est démonté, le bois rangé à l'appentis"


# --- Exposition au pont -------------------------------------------------------------
def rect_monde(game_state: dict, at: dict) -> dict | None:
    """Rectangle MONDE de l'emprise {x0_cm, y0_cm, x1_cm, y1_cm}."""
    tile = _tuile(game_state, at["tile"])
    if tile is None:
        return None
    rows, cols = dimensions(at["orientation"])
    x0 = tile.origin_x_cm + at["c0"] * PLOT_CM
    y0 = tile.origin_y_cm + at["r0"] * PLOT_CM
    return {"x0_cm": x0, "y0_cm": y0, "x1_cm": x0 + cols * PLOT_CM,
            "y1_cm": y0 + rows * PLOT_CM}
