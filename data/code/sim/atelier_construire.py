"""
SYMBIOSE — sim/atelier_construire.py
L'ATELIER CONSTRUIT (sprint OUTILS INCARNÉS ③, D149) — à partir du bois de
l'appentis (`sim/appentis.py`), contre Vigueur.
Spec : `docs/joueur/outils/conception_outils_incarnes.md` §4.3.

Les recettes :
  - `manche`  : un fagot DROIT, gros comme un manche (2,5-4 cm), long d'au moins
                80 cm, remplace le manche d'un outil RANGÉ à l'Atelier. Le manche
                neuf prend les qualités du bois du fagot (`sim/bois_qualites.py`) ;
                du bois encore VERT donne un manche qui s'use plus vite (chocs et
                tenue dehors réduits, lus par `sim/outils_usure.py`) ;
  - `panier`  : de l'osier (saule fin), et le SAVOIR de la vannerie (la lettre de
                Gaston, marqueur `lettre_vannerie`). Le premier panier fait
                découvrir la technique `vannerie` (découverte à l'usage) ;
  - `tuteurs` : un fagot droit et fin, assez long : pose le marqueur
                `posseder_tuteurs` que lit la porte `palissage` (inchangée) ;
  - `brouette` : (BROUETTE ①, D153 §5) un fagot droit et gros pour les brancards, le
                reste en bois de tout fagot sauf l'osier (caisse, roue de bois). Une seule
                par avatar ; elle naît à l'Atelier (`sim/brouette.py`). Pas de mini-jeu :
                `q` et `sur` y sont sans effet.

APPENTIS VISIBLE ① (D153 §3 AP3) : dans un monde de JEU, on ne construit rien à
l'appentis → refus « il te faudrait un atelier » (`sim/appentis_lieu.refus_construire`)
tant que l'Atelier n'est pas BÂTI (ATELIER BÂTI ①, G7) ; le manche s'y refait sur un
outil rangé À L'ATELIER. Monde sans appentis-lieu (bancs, tests) → construire comme
avant (dispense implicite).

INTÉRIEUR ATELIER ① (D185 §5) : `q` ∈ [0, 1] = qualité du geste (défaut 1 = résultat
d'avant). Manche → état neuf `effet_q(q)` ; dans un monde de jeu il faut en plus un ÉTAU à
l'Atelier. Panier et tuteurs : `q` est GARDÉE dans l'appentis (`paniers_q`, `tuteurs_q`)
et dite en mots par le pont, sans effet mécanique (dette D188).

TONNE À EAU ① (D153 §7) : deux recettes pour une tonne POSÉE (`tonne` = son id), sans
mini-jeu : `couvercle` (planches de tout fagot sauf l'osier) et `cerclage` (des brins droits
et fins, fendus en cercles de bois) quand le gel l'a fait sauter.

Portes « refuser sans rien coûter » : pas d'atelier, recette inconnue, outil absent/pas rangé,
matière insuffisante, savoir manquant → aucun débit. Puis la Vigueur, payée en
entier ou rien n'est construit (patron `affuter`). Zéro RNG ; hors tick.
"""
from __future__ import annotations

from sim import appentis as AP
from sim.appentis_lieu import refus_construire, lire as lire_lieu
from sim import mains, maitrise, tonne as TN, vigueur
from sim.bois_qualites import qualites
from sim.brouette import BROUETTE
from sim.outils import OUTILS
from sim.outils_objets import livrer
from sim.outils_usure import (RANGES, ATELIER, atelier_bati, borner_q, effet_q, lieu_abri,
                              objet_present)
from sim.actions.deblocage import (marquer_action, evaluer_deblocages,
                                   _a_evenement, condition_remplie)

RECETTES = ("manche", "panier", "tuteurs", "brouette", "couvercle", "cerclage")
ETAU = "etau"
MAIN_DE = {"manche": "emmancher", "panier": "panier", "tuteurs": "tuteurs"}   # → `sim/mains.py`
FAGOT_AU_CHOIX = ("manche", "tuteurs", "brouette")   # recettes où l'on désigne un `lot`

# --- Placeholders de calibrage F5 (coût MODÉRÉ, sous `couts.MODERE` = 15) --------
COUT = {"manche": 8.0, "panier": 10.0, "tuteurs": 6.0, "brouette": 15.0,
        "couvercle": 5.0, "cerclage": 6.0}
MANCHE_DIAM_CM = (2.5, 4.0)
MANCHE_LONG_MIN_CM = 80.0
MASSE_MANCHE = 1.0          # ~ 30 cm de brin au barème `BOIS_PAR_CM`
TUTEURS_DIAM_MAX_CM = 2.5
TUTEURS_LONG_MIN_CM = 100.0
MASSE_TUTEURS = 2.0
MASSE_PANIER = 3.0
MASSE_BROUETTE = 4.0        # tout compris
BRANCARD_DIAM_MIN_CM = 3.0
MASSE_BRANCARDS = 1.0       # part minimale du fagot droit (la longueur : celle d'un manche)
MASSE_COUVERCLE = 2.0
MASSE_CERCLAGE = 1.0        # brins droits, fins et longs comme des tuteurs
VERT_MALUS = 0.5            # bois tout vert : chocs et tenue dehors × 0,5


def convient(recette: str, f: dict) -> bool:
    if recette == "manche":
        lo, hi = MANCHE_DIAM_CM
        return (f["droit"] and lo <= f["diam_cm"] <= hi
                and f["longueur_cm"] >= MANCHE_LONG_MIN_CM and f["masse"] >= MASSE_MANCHE)
    if recette == "brouette":   # le fagot des brancards
        return (f["droit"] and f["diam_cm"] >= BRANCARD_DIAM_MIN_CM
                and f["longueur_cm"] >= MANCHE_LONG_MIN_CM and f["masse"] >= MASSE_BRANCARDS)
    return (f["droit"] and f["diam_cm"] <= TUTEURS_DIAM_MAX_CM
            and f["longueur_cm"] >= TUTEURS_LONG_MIN_CM and f["masse"] >= MASSE_TUTEURS)


def _fagot(game_state: dict, player: str, recette: str, lot) -> dict | None:
    """Le fagot désigné (`lot` = id) s'il convient, sinon le premier qui convient."""
    ap = AP.lire(game_state, player)
    if ap is None:
        return None
    for f in ap["fagots"]:
        if (lot is None or f["id"] == lot) and convient(recette, f):
            return f
    return None


def _payer(game_state: dict, player: str, recette: str) -> bool:
    return vigueur.spend(game_state, player, COUT[recette]) >= 1.0


def bois_du_manche(f: dict) -> dict:
    """Qualités du manche taillé dans le fagot `f` (bois vert → plus fragile)."""
    q = qualites(f["espece"])
    k = 1.0 - VERT_MALUS * (1.0 - f["sec"])
    return {"densite": q["densite"], "chocs": round(q["chocs"] * k, 6),
            "dehors": round(q["dehors"] * k, 6), "espece": f["espece"]}


def _manche(game_state: dict, player: str, lot, outil, q: float) -> tuple[bool, str]:
    objs = (game_state.get("outils_objets") or {}).get(player) or {}
    obj = objs.get(outil)
    if obj is None:
        return False, f"{outil} : pas à toi"
    if "manche" not in OUTILS[outil]["pieces"]:
        return False, f"{outil} : pas de manche à refaire"
    if obj["lieu"] not in RANGES:
        return False, f"{outil} : à ranger à l'abri pour l'emmancher"
    # ATELIER BÂTI ① (G7) : en monde de jeu, on emmanche À L'ATELIER, pas à l'appentis.
    if lire_lieu(game_state) is not None:
        if obj["lieu"] != ATELIER:
            return False, f"{outil} : à ranger à l'atelier pour l'emmancher"
        if not objet_present(objs, ETAU, ATELIER):
            return False, "il te faudrait un étau pour tenir le manche"
    f = _fagot(game_state, player, "manche", lot)
    if f is None:
        return False, "pas de bois droit de la bonne grosseur à l'appentis"
    if not _payer(game_state, player, "manche"):
        return False, "trop las pour emmancher"
    obj["bois"] = bois_du_manche(f)
    obj["pieces"]["manche"] = round(effet_q(q), 6)
    obj.pop("huile", None)      # bois neuf, encore nu
    AP.retirer(game_state, player, f, MASSE_MANCHE)
    return True, f"{outil} emmanché à neuf"


def _panier(game_state: dict, player: str, q: float) -> tuple[bool, str]:
    if not _a_evenement(game_state, player, "lettre_vannerie"):
        return False, "tu ne sais pas encore tresser l'osier"
    if AP.masse_osier(game_state, player) < MASSE_PANIER:
        return False, "pas assez d'osier à l'appentis"
    if not _payer(game_state, player, "panier"):
        return False, "trop las pour tresser"
    reste = MASSE_PANIER
    for f in [f for f in AP.etat(game_state, player)["fagots"] if AP.est_osier(f)]:
        pris = min(reste, f["masse"])
        AP.retirer(game_state, player, f, pris)
        reste -= pris
        if reste <= 1e-9:
            break
    ap = AP.etat(game_state, player)
    ap["paniers"] += 1
    ap.setdefault("paniers_q", []).append(borner_q(q))
    maitrise.decouvrir(game_state, player, "vannerie")
    return True, "un panier d'osier tressé"


def _tuteurs(game_state: dict, player: str, lot, q: float) -> tuple[bool, str]:
    if condition_remplie(game_state, player, ("action", "posseder_tuteurs")):
        return False, "tu as déjà des tuteurs"
    f = _fagot(game_state, player, "tuteurs", lot)
    if f is None:
        return False, "pas de brins droits et fins à l'appentis"
    if not _payer(game_state, player, "tuteurs"):
        return False, "trop las pour appointer des tuteurs"
    AP.retirer(game_state, player, f, MASSE_TUTEURS)
    AP.etat(game_state, player)["tuteurs_q"] = borner_q(q)
    marquer_action(game_state, player, "posseder_tuteurs")
    evaluer_deblocages(game_state, player)
    return True, "une botte de tuteurs appointés"


def bois_brouette(game_state: dict, player: str, lot=None) -> list[dict] | None:
    """Les fagots d'une brouette, brancards en tête, ou None si le bois manque. L'osier est
    laissé aux paniers. Lecture pure (lue aussi par le pont)."""
    brancards = _fagot(game_state, player, "brouette", lot)
    if brancards is None:
        return None
    bois = [brancards] + [f for f in AP.lire(game_state, player)["fagots"]
                          if f is not brancards and not AP.est_osier(f)]
    return bois if sum(f["masse"] for f in bois) >= MASSE_BROUETTE else None


def _brouette(game_state: dict, player: str, lot) -> tuple[bool, str]:
    objs = (game_state.get("outils_objets") or {}).get(player)
    if objs is None:
        return False, "pas d'outils dans ce jardin"
    if BROUETTE in objs:
        return False, "tu as déjà une brouette"
    bois = bois_brouette(game_state, player, lot)
    if bois is None:
        return False, "pas assez de bois à l'appentis, dont un fagot droit et gros pour les brancards"
    if not _payer(game_state, player, "brouette"):
        return False, "trop las pour monter une brouette"
    livrer(game_state, player, BROUETTE, ATELIER if atelier_bati(game_state, player)
           else lieu_abri(game_state, BROUETTE))
    objs[BROUETTE]["bois"] = bois_du_manche(bois[0])
    reste = MASSE_BROUETTE
    for f in bois:
        pris = min(reste, f["masse"])
        AP.retirer(game_state, player, f, pris)
        reste -= pris
        if reste <= 1e-9:
            break
    marquer_action(game_state, player, OUTILS[BROUETTE]["marqueur"])
    return True, "une brouette, roue de bois et brancards neufs"


def bois_tonne(game_state: dict, player: str, recette: str) -> list[dict] | None:
    """Les fagots d'un `couvercle` ou d'un `cerclage`, ou None si le bois manque. Lecture
    pure (lue aussi par le pont)."""
    ap = AP.lire(game_state, player)
    fagots = ap["fagots"] if ap else []
    if recette == "couvercle":
        bois, masse = [f for f in fagots if not AP.est_osier(f)], MASSE_COUVERCLE
    else:
        bois, masse = [f for f in fagots if f["droit"] and f["diam_cm"] <= TUTEURS_DIAM_MAX_CM
                       and f["longueur_cm"] >= TUTEURS_LONG_MIN_CM], MASSE_CERCLAGE
    return bois if sum(f["masse"] for f in bois) >= masse else None


def _pour_tonne(game_state: dict, player: str, recette: str, tonne) -> tuple[bool, str]:
    couvercle = recette == "couvercle"
    t = TN.trouver(game_state, player, tonne,
                   lambda t: not t["couvercle"] if couvercle else not t["cerclage_ok"])
    if t is None:
        return False, "pas de tonne"
    if t["couvercle"] if couvercle else t["cerclage_ok"]:
        return False, ("la tonne a déjà son couvercle" if couvercle
                       else "le cerclage de la tonne tient bon")
    bois = bois_tonne(game_state, player, recette)
    if bois is None:
        return False, ("pas assez de bois à l'appentis" if couvercle
                       else "pas de brins droits et fins à l'appentis")
    if not _payer(game_state, player, recette):
        return False, ("trop las pour faire un couvercle" if couvercle
                       else "trop las pour cercler la tonne")
    _prelever(game_state, player, bois, MASSE_COUVERCLE if couvercle else MASSE_CERCLAGE)
    t["couvercle" if couvercle else "cerclage_ok"] = True
    TN.maj_gites(game_state)
    return True, ("la tonne a son couvercle" if couvercle
                  else "la tonne est cerclée de neuf")


def _prelever(game_state: dict, player: str, bois: list[dict], reste: float) -> None:
    """Retire `reste` de masse aux fagots, dans l'ordre."""
    for f in bois:
        pris = min(reste, f["masse"])
        AP.retirer(game_state, player, f, pris)
        reste -= pris
        if reste <= 1e-9:
            break


def construire(game_state: dict, player: str, recette: str, lot=None,
               outil: str | None = None, q: float = 1.0,
               sur: bool = False, tonne=None) -> tuple[bool, str]:
    """Construit `recette` à l'Atelier. `lot` = id d'un fagot (sinon le premier qui
    convient) ; `outil` = l'outil à emmancher (recette `manche`) ; `q` = qualité du
    geste ; `sur` = geste sûr (q = 1), refusé tant qu'il n'est pas acquis
    (`sim/mains.py`) ; `tonne` = la tonne visée (couvercle, cerclage). → (fait, message)."""
    refus = refus_construire(game_state, player)
    if refus is not None:
        return False, refus
    if recette not in RECETTES:
        return False, f"recette inconnue : {recette!r}"
    if recette == "manche" and outil not in OUTILS:
        return False, f"outil inconnu : {outil!r}"
    if recette == "brouette":
        return _brouette(game_state, player, lot)
    if recette in ("couvercle", "cerclage"):
        return _pour_tonne(game_state, player, recette, tonne)
    action = MAIN_DE[recette]
    q = mains.qualite(game_state, player, action, q, sur)
    if q is None:
        return False, mains.REFUS_SUR
    if recette == "manche":
        fait, message = _manche(game_state, player, lot, outil, q)
    elif recette == "panier":
        fait, message = _panier(game_state, player, q)
    else:
        fait, message = _tuteurs(game_state, player, lot, q)
    if fait:
        mains.exercer(game_state, player, action)
    return fait, message
