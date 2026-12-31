"""
SYMBIOSE — sim/outils_usure.py
L'OUTIL S'USE, PIÈCE PAR PIÈCE (sprint OUTILS INCARNÉS ②, dette D149).
Spec : `docs/joueur/outils/conception_outils_incarnes.md` §3.

Chaque outil à main porte des pièces (`lame`, `manche`, `metal`), état continu
[0, 1] (1 = neuve), rangées dans l'objet du ① : `obj["pieces"]`. Deux usures :
  - AU GESTE  : la lame s'émousse (∝ dureté du travail), le manche fatigue
                (∝ effort ÷ résistance aux chocs de son bois) ;
  - À LA SEMAINE, si l'outil n'est PAS à l'abri (appentis, colis) : le manche
                POURRIT à l'humidité du plot, le métal ROUILLE, et une lame rouillée
                s'émousse d'elle-même.

L'usure pèse sur le JARDINIER, jamais sur une plante (philo #2) :
  - lame émoussée / manche lourd → le geste coûte PLUS de Vigueur (`facteur_vigueur`,
    branché dans `cout_action` À CÔTÉ du seam de maîtrise, sans le toucher) ;
  - manche à 0 → CASSÉ : outil inutilisable, geste refusé sans Vigueur (`casse`) ;
  - arrosoir rouillé → PERCÉ : il livre moins d'eau (`facteur_eau`), le reste est perdu.
Remise en état : `affuter` (coût faible, lame → 1 si le geste et l'objet sont justes) ;
le manche se remplace au ③ (il demande du bois de l'appentis) ; dérouiller et huiler
vivent dans `sim/etabli.py` (INTÉRIEUR ATELIER ①), l'huile ralentit ici la pourriture.

Zéro RNG (philo #3) : la casse est un SEUIL, pas un tirage. OPT-IN : sans état des
outils (`game_state["outils_objets"]`), toutes les fonctions sont NEUTRES (facteurs
1.0, aucune écriture) → golden intact.

COUCHES : niveau `sim`, au-dessus du tick. N'importe QUE le registre `sim.outils`,
`sim.vigueur`, `sim.maitrise` et `sim.mains` ; lit l'état des outils directement (pas d'import de
`sim.outils_objets`, pour que `sim.actions.couts` puisse l'appeler sans cycle).
"""
from __future__ import annotations

from constants import PLOT_CM
from sim import mains, maitrise, vigueur
from sim.outils import OUTILS, outil_servant

CLE = "outils_objets"   # même clé que `sim.outils_objets.CLE`

# --- Bois du manche -------------------------------------------------------------
# Qualités normalisées [0, 1] (doc §4.2). Tant que le ③ n'a pas sa table d'espèces,
# tout manche d'origine est en bois MOYEN. Le ③ posera `obj["bois"]` (même forme).
BOIS_DEFAUT = {"densite": 0.5, "chocs": 0.5, "dehors": 0.5}

# --- Coefficients (PLACEHOLDERS de calibrage F5, chiffrés par le banc du ②) ------
U_LAME = 0.006      # émoussement par geste de dureté 1 (≈ 65 gestes → lame 0,6)
U_MANCHE = 0.001    # fatigue du manche par geste d'effort 1, bois moyen
P_POURRI = 0.01     # pourriture hebdo du manche à humidité 1, bois moyen, dehors
R_ROUILLE = 0.02    # rouille hebdo du métal à humidité 1, dehors
R_LAME = 0.02       # émoussement hebdo d'une lame entièrement rouillée
K_LAME = 1.0        # lame à 0 → le geste coûte ×2
K_DENS = 0.1        # manche de densité 1 → +10 % ; bois moyen → +5 %
EAU_MIN = 0.4       # arrosoir entièrement rouillé : 40 % de la dose livrée
COUT_AFFUTER = 3.0  # coût FAIBLE (même ordre que ranger)

# --- QUALITÉ du geste et JUSTE EMPLOI (INTÉRIEUR ATELIER ①, D185 §5 ; placeholders F5) --
# Une action d'entretien reçoit une qualité `q` ∈ [0, 1] : l'adresse du joueur, mesurée
# par la vue (mini-jeu) et passée en PARAMÈTRE, comme les coordonnées d'un clic → le
# moteur reste déterministe (philo #3). q = 1 (défaut) = le résultat plein d'avant.
Q_PLANCHER = 0.6       # geste le plus maladroit : 60 % du résultat, jamais de dégât
G_MAUVAIS_EMPLOI = 0.7 # grosse lame à la pierre, lame fine à la meule
MEULE_COUT = 0.5       # la meule va vite : la moitié de l'effort
MEULE = "meule"
# Lame de chaque outil : `fin` → la pierre, `gros` → la meule. Les trois cas laissés
# ouverts par la conception (serpe, coupe-branches, scie) sont `fin` : fil mince, qu'une
# meule mangerait (la fiche de la pierre nomme déjà la serpe).
EMPLOI = {"secateur": "fin", "greffoir": "fin", "serpe": "fin", "coupe_branches": "fin",
          "scie": "fin", "hache": "gros", "beche": "gros"}
JUSTE_EMPLOI = {"pierre": "fin", MEULE: "gros"}

# --- Huile de lin sur le manche (`obj["huile"]` ∈ [0, 1], clé absente = bois nu) ------
K_HUILE = 0.6          # manche bien huilé : pourrit 60 % moins vite dehors
HUILE_PERTE = 0.1      # couche perdue par semaine passée dehors
SEUIL_HUILE = 0.35     # au-dessous, l'huile « s'en va » (mot lu)

# Dureté/effort du travail PAR VERBE (le moteur ne donne pas, à ce stade, la masse
# coupée de façon uniforme : une constante par verbe, doc §3). 1 = tailler une tige.
DURETE = {
    "couper": 1.0, "tailler": 1.0, "bouturer": 0.5, "greffer": 0.5,
    "receper": 3.0, "eteter": 3.0, "abattre": 6.0,
    "becher": 1.0, "creuser": 2.0, "porter_terre": 1.0, "drainer": 1.5, "endiguer": 2.0, "deriver": 2.0,
    "entailler": 4.0, "grelinette": 1.0, "broyer": 2.0, "arroser": 0.0,
}

# Seuils de LECTURE (placeholders) : la vue n'affiche que ces mots, jamais un nombre.
SEUIL_EMOUSSE = 0.6
SEUIL_ROUILLE = 0.75
SEUIL_MANCHE_USE = 0.5

# Où l'on RANGE un outil : l'appentis (APPENTIS VISIBLE ①, D153 §3), coin de départ
# adossé à la maison, et l'ATELIER BÂTI (sprint ATELIER BÂTI ①, D153 §4 G7), second
# lieu rangé — le seul où l'on construit. Tout test d'abri passe par ces ensembles,
# jamais par un littéral.
APPENTIS = "appentis"
ATELIER = "atelier"
# ABRI DE JARDIN ① (D185 §1) : troisième lieu, celui des OUTILS. Posé par le pont dans
# les mondes de jeu (`sim/abri_lieu.py`, même clé lue ici sans import → pas de cycle).
# Tant qu'il existe, l'appentis ne reçoit plus que la HACHE (sa place est au billot) ;
# monde sans abri (bancs, tests) → règles d'avant, inchangées.
ABRI = "abri"
ABRI_CLE = "abri_lieu"
HACHE = "hache"
PIERRE = "pierre"   # pierre à aiguiser : requise pour affûter dans un monde à abri
RANGES = (APPENTIS, ABRI, ATELIER)
# Lieux à l'abri : rangé, ou encore dans son colis à la boîte.
ABRIS = RANGES + ("boite",)
# Ancien nom du lieu rangé (D149, Atelier abstrait) : la table de migration douce
# `atelier → appentis` est RETIRÉE au sprint ATELIER BÂTI ①, qui refait de `atelier`
# un lieu RÉEL (pas de migration de save < v1.0). Le mécanisme reste, vide.
_LIEUX_ANCIENS: dict = {}
# Sur soi (INVENTAIRE ①, D153 §2) : porté = usure à l'EFFORT seulement, jamais de
# rouille ni de pourriture (même valeurs que `sim.outils_objets.SUR_SOI`).
SUR_SOI = ("main", "porte")

# Humidité normalisée : le champ `humidite` vit entre ~0,8 (été) et ~2,1 (hiver) sur
# un monde full [n=1 seed, 1 an mesuré] et plafonne à 3,0 (cap d'arrosage). On divise
# par HUMIDITE_REF (≈ plot détrempé) et on borne à 1 : un outil ne rouille pas « plus
# que mouillé ».
HUMIDITE_REF = 2.0


# Histoire des outils, par avatar (sprint ATELIER BÂTI ①, déclencheur de la lettre
# de Gaston) : `game_state["outils_histoire"][player] = {gestes, casse, affute}` —
# combien de gestes à outil, un manche a-t-il déjà cassé, une lame a-t-elle déjà été
# affûtée. Écrite seulement là où un outil-objet sert (mondes de jeu) → golden intact.
HISTOIRE = "outils_histoire"
USAGE_MIN = 30      # gestes à outil avant que Gaston écrive (placeholder F5)


def _histoire(game_state: dict, player: str) -> dict:
    return game_state.setdefault(HISTOIRE, {}).setdefault(
        player, {"gestes": 0, "casse": False, "affute": False})


def premiere_casse(game_state: dict, player: str) -> bool:
    """Le déclencheur `("outils", "premiere_casse")` : un manche cassé (aujourd'hui ou
    jadis) OU une lame affûtée au moins une fois, ET au moins `USAGE_MIN` gestes à
    outil. Lecture pure (aucune clé créée)."""
    h = (game_state.get(HISTOIRE) or {}).get(player) or {}
    casse_now = any(o["pieces"].get("manche", 1.0) <= 0.0
                    for o in ((game_state.get(CLE) or {}).get(player) or {}).values())
    return (h.get("gestes", 0) >= USAGE_MIN
            and (h.get("casse", False) or h.get("affute", False) or casse_now))


def atelier_bati(game_state: dict, player: str) -> bool:
    """L'avatar a-t-il un Atelier BÂTI (chantier fini) ? Lecture pure de l'état posé
    par `sim/atelier_batiment.py` (même clé ; lu ici pour rester sous `sim.actions`)."""
    return ((game_state.get("atelier") or {}).get(player) or {}).get("etat") == "bati"


def abri_present(game_state: dict) -> bool:
    """Le monde a-t-il son abri de jardin (monde de jeu) ? Lecture pure."""
    return game_state.get(ABRI_CLE) is not None


def lieu_abri(game_state: dict, outil: str | None = None) -> str:
    """Le lieu rangé « de la maison » d'un outil (livraison directe, démontage de
    l'Atelier) : l'abri, sauf la hache qui retourne au billot de l'appentis. Monde
    sans abri → l'appentis, comme avant."""
    if abri_present(game_state) and outil != HACHE:
        return ABRI
    return APPENTIS


def lieu_rangement(game_state: dict, player: str, outil: str | None = None) -> str:
    """Où l'on range par défaut. Monde à abri (D185 §1) : l'abri (la hache : l'appentis),
    même si l'Atelier est bâti — l'Atelier se choisit (`ranger(lieu=...)`). Sans abri
    (G7, inchangé) : l'Atelier s'il est bâti, sinon l'appentis."""
    if abri_present(game_state) or not atelier_bati(game_state, player):
        return lieu_abri(game_state, outil)
    return ATELIER


def refus_lieu(game_state: dict, player: str, outil: str, lieu: str) -> str | None:
    """Pourquoi `outil` ne peut pas être rangé à `lieu` (en mots), ou None. Lecture pure."""
    if lieu not in RANGES:
        return f"on ne range pas à « {lieu} »"
    if lieu == ATELIER and not atelier_bati(game_state, player):
        return "pas d'atelier bâti"
    if lieu == ABRI and not abri_present(game_state):
        return "pas d'abri dans ce jardin"
    if lieu == APPENTIS and abri_present(game_state) and outil != HACHE:
        return "à l'appentis, le bois ; les outils vont à l'abri"
    return None


# --- Lecture ------------------------------------------------------------------
def migrer_lieux(objs: dict | None) -> dict | None:
    """Renomme sur place les lieux anciens (`_LIEUX_ANCIENS`) de `lieu` et `retour`.
    Idempotent, déterministe ; no-op sur un état à jour."""
    for obj in (objs or {}).values():
        for k in ("lieu", "retour"):
            if obj.get(k) in _LIEUX_ANCIENS:
                obj[k] = _LIEUX_ANCIENS[obj[k]]
    return objs


def _objets(game_state: dict, player: str) -> dict | None:
    return migrer_lieux((game_state.get(CLE) or {}).get(player))


def _dispense(game_state: dict, player: str) -> bool:
    return bool(((game_state.get("options") or {}).get(player) or {})
                .get("outils_d_office"))


def _objet_du_geste(game_state: dict, player: str, verbe: str):
    """(outil, objet) qui sert `verbe`, ou (None, None) (geste à mains nues, monde
    sans outils incarnés, outil non possédé). Plusieurs outils pour le verbe (LAMES
    BORNÉES ①, `couper`) : c'est la lame qui SERT (en main d'abord) qui s'use."""
    objs = _objets(game_state, player)
    outil = outil_servant(objs, verbe)
    if outil is None:
        return None, None
    return outil, objs[outil]


def bois(obj: dict) -> dict:
    return obj.get("bois") or BOIS_DEFAUT


def facteur_vigueur(game_state: dict, player: str, verbe: str) -> float:
    """Multiplicateur du coût Vigueur de `verbe` dû à l'outil qui le sert :
    `(1 + K_LAME·(1 − lame)) × (1 + K_DENS·densité du manche)`. 1.0 sans outil."""
    _, obj = _objet_du_geste(game_state, player, verbe)
    if obj is None:
        return 1.0
    p = obj["pieces"]
    f = 1.0
    if "lame" in p:
        f *= 1.0 + K_LAME * (1.0 - p["lame"])
    if "manche" in p:
        f *= 1.0 + K_DENS * bois(obj)["densite"]
    return f


def facteur_eau(game_state: dict, player: str) -> float:
    """Part de la dose d'arrosage réellement livrée : `EAU_MIN + (1 − EAU_MIN)·metal`
    de l'arrosoir (percé par la rouille). 1.0 sans arrosoir-objet."""
    _, obj = _objet_du_geste(game_state, player, "arroser")
    if obj is None or "metal" not in obj["pieces"]:
        return 1.0
    return EAU_MIN + (1.0 - EAU_MIN) * obj["pieces"]["metal"]


def casse(game_state: dict, player: str, verbe: str) -> str | None:
    """L'outil qui sert `verbe` s'il a le manche CASSÉ (≤ 0) ou pas de manche alors
    qu'il en demande un, sinon None. Lecture pure, à appeler avant toute dépense."""
    outil, obj = _objet_du_geste(game_state, player, verbe)
    if obj is None or _dispense(game_state, player):
        return None
    if "manche" in OUTILS[outil]["pieces"] and obj["pieces"].get("manche", 0.0) <= 0.0:
        return outil
    return None


def etat_lisible(outil: str, obj: dict) -> list[str]:
    """Les états LUS à l'œil (doc §3, D8), plusieurs à la fois possibles :
    `neuf`, `emousse`, `rouille`, `manche_use`, `manche_casse`, `sans_manche`."""
    p = obj["pieces"]
    etats = []
    if p.get("lame", 1.0) < SEUIL_EMOUSSE:
        etats.append("emousse")
    if p.get("metal", 1.0) < SEUIL_ROUILLE:
        etats.append("rouille")
    if "manche" in OUTILS[outil]["pieces"]:
        if "manche" not in p:
            etats.append("sans_manche")
        elif p["manche"] <= 0.0:
            etats.append("manche_casse")
        elif p["manche"] < SEUIL_MANCHE_USE:
            etats.append("manche_use")
    return etats or ["neuf"]


def huile_lisible(obj: dict) -> str | None:
    """L'huile du manche EN MOTS (philo #5), None si le bois est nu. Séparée
    d'`etat_lisible` : un outil huilé peut être neuf ou émoussé."""
    h = obj.get("huile", 0.0)
    if h <= 0.0:
        return None
    return "huilé" if h >= SEUIL_HUILE else "l'huile s'en va"


def borner_q(q: float) -> float:
    return min(1.0, max(0.0, float(q)))


def effet_q(q: float) -> float:
    """Résultat d'un geste de qualité `q` : de `Q_PLANCHER` (maladroit) à 1 (juste)."""
    return Q_PLANCHER + (1.0 - Q_PLANCHER) * borner_q(q)


# Mots du fil APRÈS l'affûtage (décision Nico 2026-12-21) : la maladresse se dit, elle ne
# punit pas. On juge la lame OBTENUE et non le geste : une lame déjà bonne, que le geste
# raté n'abîme pas, reste « affûté ». Seuils placeholders F5 (q ≈ 0,8 et q ≈ 0,4).
FIL_NET = "affûté"
FIL_SEUILS = ((0.92, FIL_NET), (0.76, "affûté, le fil accroche encore un peu"))
FIL_RATE = "repassé, mais le fil accroche encore"


def mots_fil(lame: float) -> str:
    """`lame` rapportée au mieux que permet l'objet choisi (1 = fil parfait)."""
    return next((mots for seuil, mots in FIL_SEUILS if lame >= seuil), FIL_RATE)


def objet_present(objs: dict, objet: str, lieu: str) -> bool:
    """L'objet d'établi est-il possédé ET à ce lieu ? Lecture pure."""
    return objet in objs and objs[objet]["lieu"] == lieu


# --- Écritures ------------------------------------------------------------------
def _user(p: dict, piece: str, delta: float) -> None:
    if piece in p:
        p[piece] = max(0.0, round(p[piece] - delta, 6))


def user_au_geste(game_state: dict, player: str, verbe: str) -> None:
    """Après un geste APPLIQUÉ : la lame s'émousse (∝ dureté), le manche fatigue
    (∝ effort ÷ chocs du bois, normalisé : bois moyen → ÷ 1)."""
    _, obj = _objet_du_geste(game_state, player, verbe)
    if obj is None:
        return
    d = DURETE.get(verbe, 1.0)
    p = obj["pieces"]
    _user(p, "lame", U_LAME * d)
    _user(p, "manche", U_MANCHE * d / (0.5 + bois(obj)["chocs"]))
    h = _histoire(game_state, player)
    h["gestes"] += 1
    if p.get("manche", 1.0) <= 0.0:
        h["casse"] = True


def _humidite_point(game_state: dict, x_cm, y_cm) -> float | None:
    """Humidité du plot sous le point MONDE, ou None hors tuile (chemin, maison)."""
    for t in game_state.get("tiles") or []:
        c = int((x_cm - t.origin_x_cm) // PLOT_CM)
        r = int((y_cm - t.origin_y_cm) // PLOT_CM)
        if 0 <= r < t.grid_rows and 0 <= c < t.grid_cols:
            return game_state["eco"][t.tile_id].humidite.at_plot(r, c)
    return None


def _humidite_ambiante(game_state: dict) -> float:
    """Humidité moyenne du jardin : repli pour un outil dehors hors de toute tuile. Moyenne arithmétique, ordre des tuiles = déterministe."""
    vals = [e.humidite.average() for e in (game_state.get("eco") or {}).values()]
    return sum(vals) / len(vals) if vals else 0.0


def humidite_exposition(game_state: dict, obj: dict) -> float:
    """Humidité [0, 1] que subit un outil dehors : celle du plot où il est posé ; à
    défaut (hors tuile), l'ambiante. (Un outil porté ne rouille pas : inventaire ①.)"""
    h = None
    if obj.get("x_cm") is not None:
        h = _humidite_point(game_state, obj["x_cm"], obj["y_cm"])
    if h is None:
        h = _humidite_ambiante(game_state)
    return min(1.0, max(0.0, h / HUMIDITE_REF))


def tick_usure_outils(game_state: dict) -> None:
    """Pas HEBDOMADAIRE (couche joueur de la boucle) : tout outil laissé dehors
    (ni à l'abri, ni porté) pourrit (manche) et rouille (métal) à l'humidité de son
    plot ; la lame rouillée s'émousse. No-op strict sans état des outils (golden intact)."""
    for player in sorted(game_state.get(CLE) or {}):
        objs = _objets(game_state, player)
        for outil in sorted(objs):
            obj = objs[outil]
            if obj["lieu"] in ABRIS or obj["lieu"] in SUR_SOI or not obj["pieces"]:
                continue
            h = humidite_exposition(game_state, obj)
            p = obj["pieces"]
            _user(p, "manche", P_POURRI * h / (0.5 + bois(obj)["dehors"])
                  * (1.0 - K_HUILE * obj.get("huile", 0.0)))
            if "huile" in obj:   # l'huile s'use dehors ; épuisée, le bois est nu
                obj["huile"] = max(0.0, round(obj["huile"] - HUILE_PERTE, 6))
                if obj["huile"] == 0.0:
                    del obj["huile"]
            _user(p, "metal", R_ROUILLE * h)
            _user(p, "lame", R_LAME * (1.0 - p.get("metal", 1.0)))
            if "manche" in p and p["manche"] <= 0.0:
                _histoire(game_state, player)["casse"] = True


def affuter(game_state: dict, player: str, outil: str, avec: str = PIERRE,
            q: float = 1.0, sur: bool = False) -> tuple[bool, str]:
    """Affûter la lame d'un outil RANGÉ. Coût FAIBLE, payé en entier ou refusé.
    ABRI DE JARDIN ① (D185 §1) : dans un monde à abri, on affûte à l'abri ou à
    l'Atelier (pas au billot de l'appentis), et il faut la PIERRE au même lieu que
    l'outil — refus en mots AVANT dépense. Sans abri (bancs) : tout lieu rangé, sans
    pierre, comme avant.
    INTÉRIEUR ATELIER ① (D185 §5) : `avec` = `pierre` ou `meule` (à l'Atelier, moitié
    moins de Vigueur). Lame → `effet_q(q) × juste emploi`, et jamais moins qu'avant : la
    maladresse n'abîme pas. Le bon objet et q = 1 → lame 1, comme avant.
    MINI-JEUX ① : `sur` = geste sûr (q = 1), refusé tant qu'il n'est pas acquis."""
    objs = _objets(game_state, player) or {}
    obj = objs.get(outil)
    if obj is None:
        return False, f"{outil} : pas à toi"
    if "lame" not in obj["pieces"]:
        return False, f"{outil} : rien à affûter"
    if avec not in JUSTE_EMPLOI:
        return False, f"on n'affûte pas avec « {avec} »"
    lieux = (ABRI, ATELIER) if abri_present(game_state) else RANGES
    if obj["lieu"] not in lieux:
        return False, f"{outil} : à ranger à l'abri pour l'affûter"
    if avec == MEULE:
        if obj["lieu"] != ATELIER:
            return False, f"{outil} : à ranger à l'atelier pour passer à la meule"
        if not objet_present(objs, MEULE, ATELIER):
            return False, "il te faudrait une meule"
    elif abri_present(game_state) and not objet_present(objs, PIERRE, obj["lieu"]):
        return False, "il te faudrait une pierre"
    action = f"affuter_{avec}"
    q = mains.qualite(game_state, player, action, q, sur)
    if q is None:
        return False, mains.REFUS_SUR
    cout = COUT_AFFUTER * (MEULE_COUT if avec == MEULE else 1.0)
    if vigueur.spend(game_state, player, cout) < 1.0:
        return False, "trop las pour affûter"
    # Sans pierre-objet (bancs), l'affûtage reste celui d'avant : pas de juste emploi.
    juste = EMPLOI[outil] == JUSTE_EMPLOI[avec] or avec not in objs
    lame = round(effet_q(q) * (1.0 if juste else G_MAUVAIS_EMPLOI), 6)
    obj["pieces"]["lame"] = max(obj["pieces"]["lame"], lame)
    _histoire(game_state, player)["affute"] = True
    mains.exercer(game_state, player, action)
    if avec in objs:   # s'en servir, c'est la connaître (fiche d'encyclopédie)
        maitrise.decouvrir(game_state, player, OUTILS[avec]["fiche"])
    fil = mots_fil(obj["pieces"]["lame"] / (1.0 if juste else G_MAUVAIS_EMPLOI))
    if juste:
        return True, f"{outil} {fil}"
    lien = ", mais" if fil == FIL_NET else " ; et"
    return True, f"{outil} {fil}{lien} " + (
        "la pierre est bien fine pour une si grosse lame" if avec == PIERRE else
        "la meule est bien rude pour une lame si fine")
