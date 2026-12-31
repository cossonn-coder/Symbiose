"""
SYMBIOSE — sim/outils_objets.py
L'OUTIL DEVIENT UN OBJET (sprint OUTILS INCARNÉS ①, dette D149).
Spec : `docs/joueur/outils/conception_outils_incarnes.md` §2.

Avant ce sprint, posséder un outil n'était qu'un MARQUEUR (`posseder_secateur`) :
l'outil n'existait nulle part. Ici chaque outil possédé a un LIEU :
  - `jardin`  : posé au sol, position continue (x_cm, y_cm) dans le repère MONDE ;
  - `appentis` : rangé, à l'abri (APPENTIS VISIBLE ①, D153 §3 — ex-`atelier`) ;
  - `abri`    : rangé à l'abri de jardin (ABRI DE JARDIN ①, D185) — le lieu des outils
                dans un monde de jeu ; l'appentis n'y garde que la hache ;
  - `main`    : tenu — l'outil ACTIF, un seul à la fois ;
  - `porte`   : sur soi, pas en main (INVENTAIRE DES OUTILS ①, D153 §2) ;
  - `boite`   : colis livré pas encore pris (le ④ s'en servira) ;
  - `suit`    : la brouette seule (BROUETTE ①) — elle accompagne le joueur sans occuper
                de place ; ses effets vivent dans `sim/brouette.py`.

INVENTAIRE (D153 §2, retour F5 de D149) : un outil ramassé RESTE SUR SOI. `main` +
`porte` = les outils portés, bornés par `capacite` (2, +1 avec un panier, +10 avec
la brouette, moins une par pelletée de terre qu'elle porte ; le broyeur compte pour 2 places, `encombrement`). Saisir un
autre outil ne repose plus rien : l'ancien actif passe `porte`. Armer un geste dont
l'outil est porté en fait l'actif, sans coût (`armer`). Poser au jardin est un geste
VOLONTAIRE (`poser`) ; `reposer` ne survit que pour compatibilité (obsolète).

État JSON lisible, par avatar : `game_state["outils_objets"][player][outil] =
{lieu, x_cm, y_cm, retour, pieces}`. `retour` = où l'outil retourne quand on le
repose (`jardin` au point du dernier clic, ou `appentis` s'il n'a jamais servi
dehors). `pieces` = {lame|manche|metal: [0, 1]}, usées par `sim/outils_usure.py` (②).

LA RÈGLE (gate « en main », §2.1) : un geste qui demande un outil TENU
(`OUTILS_DU_GESTE`, dérivé du registre `sim/outils.py`) est REFUSÉ sans dépense de
Vigueur si l'outil n'est pas en main. Le savoir (palette, `deblocage`) reste une
question DISTINCTE : un geste peut être su et pourtant impossible faute d'outil.

OPT-IN (patron de toute la couche joueur) : l'état n'existe que dans les mondes de
JEU (`full`/`propre`, posé par le pont à l'init). Sans état → aucune exigence
d'outil (smoke, bancs, tests de façades : comportement d'avant, inchangé). Le golden
tourne sans joueur → ce module n'est jamais appelé → golden intact.

COUCHES : vit au niveau `sim`, au-dessus du tick ; importe `fields.noise` (hash),
`sim.vigueur`, `sim.actions.deblocage` et le registre `sim.outils`. Rien ne
l'importe en dessous. Aucun RNG : les positions de départ viennent d'un hash du seed.
"""
from __future__ import annotations

from constants import PLOT_CM
from fields.noise import _hash_noise
from sim import brouette, eau_arrosoir, vigueur
from sim.appentis import lire as lire_appentis   # compteur de paniers (capacité)
from sim.actions.deblocage import marquer_action, evaluer_deblocages
from sim.outils import OUTILS, OUTILS_DU_GESTE, outil_servant
from sim.outils import _possede   # possession par marqueur (INTÉRIEUR APPENTIS ①)
from sim.outils_usure import etat_lisible, huile_lisible   # usure par pièce (②) : états lus à l'œil
from sim.outils_usure import migrer_lieux   # lieux anciens (APPENTIS VISIBLE ①)
from sim.outils_usure import ABRI, abri_present      # outils de départ à l'abri (D149)
from sim.outils_usure import lieu_rangement          # abri / Atelier bâti / appentis (ABRI DE JARDIN ①)
from sim.outils_usure import refus_lieu              # « Ranger ici » (INTÉRIEUR APPENTIS ①, ABRI ①)

CLE = "outils_objets"

# Les trois outils du départ. Rangés à l'abri dans un monde de jeu (Nico, 2026-12-30 ;
# remplace la décision D5, « trouvés au jardin », gardée pour un monde sans abri).
OUTILS_DEPART: tuple[str, ...] = ("arrosoir", "secateur", "beche")

# Sans abri, distance au MUR de la maison où ils traînent : « à quelques mètres », jamais
# dessous. Placeholders de calibrage F5 (trouvables vite, pas collés au mur).
DISTANCE_MUR_CM = (100.0, 300.0)
MARGE_MONDE_CM = 50.0      # jamais au ras du bord du monde

# Ranger à l'abri = un aller-retour à la maison : coût FAIBLE (§2.3).
# Où arrive un outil acheté sans colis : `sim.outils_usure.lieu_abri` (l'abri de jardin
# dans un monde de jeu, la hache à l'appentis ; l'appentis sans abri). Le geste `ranger`
# va à `lieu_rangement` (ABRI DE JARDIN ①, D185 ; ex-`LIEU_RANGEMENT`, retiré).
COUT_RANGER = 2.0          # placeholder, calibrage F5

# Capacité de l'inventaire (D153 §2, I2) : placeholders de calibrage F5.
CAPACITE_BASE = 2
BONUS_PANIER = 1           # un panier tressé à l'appentis (sprint ⑧ vannerie)
SUR_SOI = ("main", "porte")

# Canal de hash propre au placement des outils (≠ des autres usages du bruit).
_CANAL = 7919


# --- Lecture ------------------------------------------------------------------
def objets(game_state: dict, player: str) -> dict | None:
    """Les outils-objets de l'avatar, ou None dans un monde sans outils incarnés.
    Lecture pure : ne crée aucune clé (renomme seulement un lieu ancien, `migrer_lieux`)."""
    return migrer_lieux((game_state.get(CLE) or {}).get(player))


def en_main(game_state: dict, player: str) -> str | None:
    """L'outil tenu (au plus un), ou None si les mains sont libres."""
    for outil, obj in (objets(game_state, player) or {}).items():
        if obj["lieu"] == "main":
            return outil
    return None


def portes(game_state: dict, player: str) -> list[str]:
    """Les outils sur soi (actif compris), dans l'ordre du registre. Lecture pure."""
    objs = objets(game_state, player) or {}
    return [o for o in OUTILS if o in objs and objs[o]["lieu"] in SUR_SOI]


def capacite(game_state: dict, player: str) -> int:
    """Combien d'outils l'avatar peut porter. POINT D'EXTENSION : chaque contenant
    ajoute son bonus ici (le panier ; la brouette qui suit, BROUETTE ①)."""
    n = CAPACITE_BASE
    if (lire_appentis(game_state, player) or {}).get("paniers", 0) >= 1:
        n += BONUS_PANIER
    return n + brouette.bonus_capacite(game_state, player)


def encombrement(game_state: dict, player: str) -> int:
    """Places occupées par les outils sur soi (BROUETTE ① : le broyeur en prend deux)."""
    return sum(brouette.places(o) for o in portes(game_state, player))


def place_pour(game_state: dict, player: str, outil: str) -> bool:
    """Reste-t-il de quoi prendre `outil` sur soi ? Lecture pure."""
    return (encombrement(game_state, player) + brouette.places(outil)
            <= capacite(game_state, player)
            and brouette.machine_tient(game_state, player, outil))


def _avec_soi(obj: dict) -> bool:
    """Porté, ou qui suit : ce qu'on peut poser ou ranger."""
    return obj["lieu"] in SUR_SOI or obj["lieu"] == brouette.SUIT


def _refus_quitter(game_state: dict, player: str, outil: str) -> str | None:
    """On ne laisse pas la brouette CHARGÉE : ce qu'elle porte ne tiendrait pas dans les
    bras (ou ne se porte pas). None si `outil` peut quitter le joueur. Lecture pure."""
    if outil != brouette.BROUETTE:
        return None
    sans = capacite(game_state, player) - brouette.bonus_capacite(game_state, player)
    if (encombrement(game_state, player) > sans
            or any(brouette.est_machine(o) for o in portes(game_state, player))):
        return "la brouette est chargée : pose ou range d'abord des outils"
    return None


def _activer(objs: dict, outil: str) -> None:
    """`outil` (déjà sur soi ou qu'on prend) devient l'ACTIF ; l'ancien actif passe
    `porte`. `activation` = rang croissant (le moins récent = le plus petit), lu par
    l'automate quand il doit faire de la place. Déterministe, sans horloge."""
    for o, obj in objs.items():
        if obj["lieu"] == "main" and o != outil:
            obj["lieu"] = "porte"
    objs[outil]["activation"] = 1 + max(o.get("activation", 0) for o in objs.values())
    objs[outil]["lieu"] = "main"


def _dispense(game_state: dict, player: str) -> bool:
    """Drapeau explicite « outils d'office » (ops debug) : la règle en main est levée."""
    return bool(((game_state.get("options") or {}).get(player) or {})
                .get("outils_d_office"))


def dispenser(game_state: dict, player: str) -> None:
    """Pose le drapeau « outils d'office » : les gestes à outil passent sans l'outil
    en main. Réservé aux raccourcis DEBUG qui ouvrent des gestes d'un coup."""
    game_state.setdefault("options", {}).setdefault(player, {})["outils_d_office"] = True


def refus_outil(game_state: dict, player: str, verbe: str) -> str | None:
    """L'outil qui MANQUE sur soi pour faire `verbe`, ou None si rien ne manque
    (UN des outils du verbe en main OU porté : `armer` le passera actif).
    None aussi pour un geste à mains nues, dans un monde sans outils incarnés, ou
    sous dispense. LAMES BORNÉES ① : un verbe peut avoir plusieurs outils (`couper`,
    les trois lames) ; l'outil nommé est le premier possédé (à aller chercher), sinon
    le premier du registre. Lecture pure — à appeler AVANT toute dépense de Vigueur."""
    outils = OUTILS_DU_GESTE.get(verbe, ())
    if not outils:
        return None
    objs = objets(game_state, player)
    if objs is None or _dispense(game_state, player):
        return None
    if any(o in objs and objs[o]["lieu"] in SUR_SOI for o in outils):
        return None
    return next((o for o in outils if o in objs), outils[0])


def armer(game_state: dict, player: str, verbe: str) -> None:
    """Le geste `verbe` ARME son outil s'il est porté : il passe actif (0 Vigueur).
    No-op si l'outil est déjà actif, absent ou hors de soi. À appeler après un
    `refus_outil` sans refus (l'usure et `noter_usage` lisent l'actif). Plusieurs
    outils pour le verbe : celui déjà en main garde la main (`outil_servant`)."""
    objs = objets(game_state, player)
    outil = outil_servant(objs, verbe)
    if outil is not None and objs is not None and outil in objs \
            and objs[outil]["lieu"] == "porte":
        _activer(objs, outil)


# --- Création -----------------------------------------------------------------
def _objet(outil: str, lieu: str, x_cm=None, y_cm=None) -> dict:
    obj = {"lieu": lieu, "x_cm": x_cm, "y_cm": y_cm, "retour": lieu,
           "pieces": {p: 1.0 for p in OUTILS[outil]["pieces"]}}
    if outil == eau_arrosoir.ARROSOIR:   # EAU DE L'ARROSOIR ① : un contenant, livré plein
        obj["eau"] = eau_arrosoir.CONTENANCE
    return obj


def _etendue_monde(game_state: dict) -> tuple[float, float]:
    """Taille (x, y) du monde en cm, lue sur les tuiles (le monde de jeu fait 20 m)."""
    tuiles = game_state.get("tiles") or []
    lx = max((t.origin_x_cm + t.grid_cols * PLOT_CM for t in tuiles), default=2000.0)
    ly = max((t.origin_y_cm + t.grid_rows * PLOT_CM for t in tuiles), default=2000.0)
    return lx, ly


def position_depart(seed: int, rang: int, house, monde: tuple[float, float]):
    """Monde SANS abri : point (x_cm, y_cm) MONDE d'un outil de départ : un côté de la maison, un point
    le long de ce mur, une distance au mur — trois tirages de hash du seed (philo #7 :
    deux jardins n'ont pas leurs outils au même endroit). Hors de l'emprise de la
    maison par construction (on part du mur vers l'extérieur), puis borné au monde."""
    u_cote, u_long, u_dist = (_hash_noise(seed, k, _CANAL, rang) for k in range(3))
    d = DISTANCE_MUR_CM[0] + u_dist * (DISTANCE_MUR_CM[1] - DISTANCE_MUR_CM[0])
    if house is None:   # monde sans maison : autour du centre du monde
        x0 = x1 = monde[0] / 2.0
        y0 = y1 = monde[1] / 2.0
    else:
        x0, y0, x1, y1 = house.footprint_bounds
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    t = 2.0 * u_long - 1.0   # position le long du mur, ∈ [-1, 1]
    cote = int(u_cote * 4) % 4
    if cote == 0:     # nord
        x, y = cx + t * (x1 - x0) / 2.0, y0 - d
    elif cote == 1:   # sud
        x, y = cx + t * (x1 - x0) / 2.0, y1 + d
    elif cote == 2:   # ouest
        x, y = x0 - d, cy + t * (y1 - y0) / 2.0
    else:             # est
        x, y = x1 + d, cy + t * (y1 - y0) / 2.0
    x = min(max(x, MARGE_MONDE_CM), monde[0] - MARGE_MONDE_CM)
    y = min(max(y, MARGE_MONDE_CM), monde[1] - MARGE_MONDE_CM)
    return round(x, 1), round(y, 1)


def init_outils_depart(game_state: dict, player: str) -> dict:
    """OPT-IN : crée l'état des outils de l'avatar et les trois outils de départ, RANGÉS
    à l'abri de jardin (D149 ; appeler APRÈS `abri_lieu.poser`) ; monde sans abri → au
    jardin, comme avant. Idempotent (un outil déjà présent n'est pas déplacé). Le marqueur
    `posseder_*` n'est PAS posé ici : un outil n'est à soi, et n'ouvre ses gestes, qu'une
    fois pris (voir `saisir`), à l'abri comme au jardin."""
    objs = game_state.setdefault(CLE, {}).setdefault(player, {})
    seed = int(game_state.get("seed", 0))
    monde = _etendue_monde(game_state)
    for rang, outil in enumerate(OUTILS_DEPART):
        if outil in objs:
            continue
        if abri_present(game_state):
            objs[outil] = _objet(outil, ABRI)
        else:
            x, y = position_depart(seed, rang, game_state.get("house"), monde)
            objs[outil] = _objet(outil, "jardin", x, y)
    return objs


def livrer(game_state: dict, player: str, outil: str, lieu: str) -> bool:
    """Fait exister un outil acquis à `lieu` (`lieu_abri` pour un achat direct,
    `boite` au ④). No-op (False) dans un monde sans outils incarnés, ou si l'outil
    existe déjà (on ne double pas un objet)."""
    objs = objets(game_state, player)
    if objs is None or outil in objs:
        return False
    objs[outil] = _objet(outil, lieu)
    return True


# --- Gestes sur l'objet ---------------------------------------------------------
def saisir(game_state: dict, player: str, outil: str) -> tuple[bool, str]:
    """Met `outil` en main (0 Vigueur). D'où qu'il vienne (jardin : la vue a cliqué
    l'objet ; appentis : la palette ; porté : on change d'actif), l'outil tenu
    jusque-là reste SUR SOI (`porte`) — plus de reposé automatique. Refusé, sans
    Vigueur, si l'inventaire est plein (« les mains pleines »). Le premier ramassage d'un outil trouvé pose son marqueur `posseder_*` et rouvre la
    chaîne de savoir (le sécateur ouvre `couper`). Renvoie (fait, message)."""
    objs = objets(game_state, player)
    if objs is None:
        return False, "pas d'outils dans ce jardin"
    obj = objs.get(outil)
    if obj is None:
        return False, f"{outil} : pas à toi"
    if obj["lieu"] == "main":
        return True, f"{outil} déjà en main"
    if obj["lieu"] == "boite":
        return False, f"{outil} : le colis attend à la boîte aux lettres"
    if OUTILS[outil].get("suit"):   # BROUETTE ① : elle suit, elle n'occupe aucune place
        if obj["lieu"] != brouette.SUIT:
            obj.update(lieu=brouette.SUIT, retour="jardin")
        return True, f"la {outil} te suit"
    if obj["lieu"] != "porte":
        if brouette.trop_lourd(game_state, player, outil):
            return False, f"{outil} : {brouette.REFUS_LOURD}"
        if not brouette.machine_tient(game_state, player, outil):
            return False, f"{outil} : la terre ne lui laisse pas assez de place dans la brouette"
        if not place_pour(game_state, player, outil):
            return False, "les mains pleines"
        obj["retour"] = obj["lieu"]
    _activer(objs, outil)
    marquer_action(game_state, player, OUTILS[outil]["marqueur"])
    evaluer_deblocages(game_state, player)
    return True, f"{outil} en main"


def reposer(game_state: dict, player: str) -> tuple[bool, str]:
    """OBSOLÈTE (inventaire ①, D153) : la vue ne l'appelle plus au changement de
    geste — poser est désormais volontaire (`poser`). Gardé pour compatibilité.
    Repose l'outil tenu là où on s'en est servi en dernier (`retour`) : au jardin
    au point du dernier clic, ou à l'appentis s'il n'en est jamais sorti."""
    outil = en_main(game_state, player)
    if outil is None:
        return False, "rien en main"
    obj = objets(game_state, player)[outil]
    obj["lieu"] = obj["retour"]
    return True, f"{outil} reposé ({obj['lieu']})"


def poser(game_state: dict, player: str, outil: str, x_cm, y_cm) -> tuple[bool, str]:
    """Geste VOLONTAIRE (0 Vigueur) : l'outil porté retombe au jardin au point
    MONDE donné (borné au monde). Il y rouillera comme tout outil laissé dehors."""
    obj = (objets(game_state, player) or {}).get(outil)
    if obj is None or not _avec_soi(obj):
        return False, f"{outil} : pas sur toi"
    refus = _refus_quitter(game_state, player, outil)
    if refus is not None:
        return False, refus
    lx, ly = _etendue_monde(game_state)
    x = min(max(float(x_cm), 0.0), lx)
    y = min(max(float(y_cm), 0.0), ly)
    obj.update(lieu="jardin", retour="jardin", x_cm=round(x, 1), y_cm=round(y, 1))
    return True, "la brouette reste ici" if outil == brouette.BROUETTE else f"{outil} posé"


def ranger(game_state: dict, player: str, outil: str | None = None,
           lieu: str | None = None) -> tuple[bool, str]:
    """Range l'outil porté désigné (défaut : l'actif) à l'abri — `lieu_rangement` :
    l'abri de jardin dans un monde de jeu (la hache : l'appentis, ABRI DE JARDIN ①),
    sinon l'Atelier s'il est bâti, sinon l'appentis. Coût Vigueur FAIBLE, payé en
    entier ou refusé (un outil n'est pas « à moitié rangé »).
    INTÉRIEUR APPENTIS ① (D166 §4) : `lieu` optionnel = « Ranger ICI » depuis une
    pièce. Il doit être un lieu rangé qui existe dans ce monde et qui accueille cet
    outil (`refus_lieu` : atelier BÂTI, abri présent, appentis = hache seule quand
    l'abri existe). Refus en mots AVANT toute dépense. None = choix automatique."""
    if outil is None:
        outil = en_main(game_state, player)
        if outil is None:
            return False, "rien en main à ranger"
    refus = None if lieu is None else refus_lieu(game_state, player, outil, lieu)
    if refus is not None:
        return False, refus
    obj = (objets(game_state, player) or {}).get(outil)
    if obj is None or not _avec_soi(obj):
        return False, f"{outil} : pas sur toi"
    refus = _refus_quitter(game_state, player, outil)
    if refus is not None:
        return False, refus
    if vigueur.spend(game_state, player, COUT_RANGER) < 1.0:
        return False, "trop las pour aller ranger"
    lieu = lieu or lieu_rangement(game_state, player, outil)
    obj.update(lieu=lieu, retour=lieu, x_cm=None, y_cm=None)
    return True, (f"la brouette est rangée à l'{lieu}" if outil == brouette.BROUETTE
                  else f"{outil} rangé à l'{lieu}")


def noter_usage(game_state: dict, player: str, verbe: str, x_cm, y_cm) -> None:
    """Après un geste RÉUSSI : l'outil tenu qui l'a servi retiendra ce point (MONDE)
    comme lieu où le reposer. Point absent (geste sur un secteur de lisière) →
    l'ancien point est gardé."""
    outil = outil_servant(objets(game_state, player), verbe)
    if outil is None or x_cm is None or en_main(game_state, player) != outil:
        return
    obj = objets(game_state, player)[outil]
    obj.update(x_cm=round(float(x_cm), 1), y_cm=round(float(y_cm), 1), retour="jardin")


def ramasser_pour(game_state: dict, player: str, verbe: str) -> None:
    """Pour l'AUTOMATE : s'il possède l'outil du geste et ne le tient pas, il va le
    chercher (où qu'il soit, hors colis). Il ne reçoit rien qu'il ne possède pas.
    Inventaire plein → il range d'abord à l'abri (sans Vigueur) le porté activé le
    moins récemment, autant de fois qu'il faut : l'automate ne se bloque jamais. Une
    machine trop lourde (broyeur sans brouette, ou brouette pleine de terre) reste où elle est."""
    objs = objets(game_state, player)
    outil = outil_servant(objs, verbe)
    if outil is None or objs is None or outil not in objs:
        return
    lieu = objs[outil]["lieu"]
    if lieu in ("main", "boite"):
        return
    if lieu != "porte" and (brouette.trop_lourd(game_state, player, outil)
                            or not brouette.machine_tient(game_state, player, outil)):
        return
    while (lieu != "porte" and portes(game_state, player)
           and not place_pour(game_state, player, outil)):
        vieux = min(portes(game_state, player),
                    key=lambda o: objs[o].get("activation", 0))
        abri = lieu_rangement(game_state, player, vieux)
        objs[vieux].update(lieu=abri, retour=abri, x_cm=None, y_cm=None)
    saisir(game_state, player, outil)


# --- Exposition au pont ---------------------------------------------------------
def bloc_outils(game_state: dict, player: str) -> list[dict]:
    """`player.outils` du snapshot : un objet par outil possédé, dans l'ordre du
    registre (déterministe). Liste vide hors monde à outils incarnés. Lecture pure.
    `etat` = mots lus à l'œil (②, ce que la vue affiche) ; `pieces` = nombres bruts,
    réservés au DEBUG (philo #5 : jamais en HUD)."""
    objs = objets(game_state, player) or {}
    bloc = [{"id": outil, "lieu": objs[outil]["lieu"],
             "x_cm": objs[outil]["x_cm"], "y_cm": objs[outil]["y_cm"],
             "provenance": OUTILS[outil]["provenance"],
             "gestes": list(OUTILS[outil]["gestes"]),
             "places": brouette.places(outil),   # cases d'inventaire (BROUETTE ①)
             "etat": etat_lisible(outil, objs[outil]),
             "huile": huile_lisible(objs[outil]),   # mot ou None (INTÉRIEUR ATELIER ①)
             "eau": eau_arrosoir.eau_lisible(objs[outil]),   # mot ou None (EAU DE L'ARROSOIR ①)
             "pieces": dict(objs[outil]["pieces"])}
            for outil in OUTILS if outil in objs]
    terre = brouette.terre_lisible(game_state, player)   # clé absente sans terre
    if terre is not None:
        next(o for o in bloc if o["id"] == brouette.BROUETTE)["terre"] = terre
    return bloc


def possedes_sans_objet(game_state: dict, player: str) -> list[str]:
    """`player.materiel_possede` du snapshot (INTÉRIEUR APPENTIS ①, D166) : les entrées
    du registre POSSÉDÉES (marqueur `posseder_*` posé) qui n'ont PAS d'objet incarné —
    aujourd'hui les tuteurs construits à l'Atelier, la girouette sur la cheminée.
    Des NOMS, jamais un chiffre (philo #5) : la pièce y dessine le matériel au sol ou
    sur l'étagère. Ordre du registre (déterministe). Lecture pure."""
    objs = objets(game_state, player) or {}
    return [o for o in OUTILS if o not in objs
            and _possede(game_state, player, OUTILS[o]["marqueur"])]
