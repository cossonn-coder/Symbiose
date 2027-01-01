"""
SYMBIOSE — sim/outils.py
L'ATELIER de la maison normande, canal d'acquisition des OUTILS (sprint
Acquisition des moyens d'agir, tronçon ②, dette D82).
Spec de référence : `docs/joueur/outils/conception_acquisition_outils.md` §B.

Rôle : donner au joueur un flux qui POSE le marqueur d'outil (`posseder_secateur`)
que RIEN ne posait — sans quoi toute la chaîne « taille » (`couper`→`tailler`→
`bouturer`, `sim/actions/deblocage.py`) reste morte (D82). L'Atelier est la seule
des 5 fonctions du hub-maison non câblée. Commande Vigueur-SEULE, **jumeau
d'`acheter_au_magazine`** (`sim/magazine.py`) : le magazine gate une offre + débite
la Vigueur + dépose une GRAINE ; ici on gate une offre + débite la Vigueur + pose
un MARQUEUR d'outil (puis on réévalue les déblocages qu'il ouvre).

PORTE — Vigueur SEULE, TÔT, AUCUNE maîtrise (spec §B) : le sécateur est de
l'outillage d'entrée de gamme, et gater sur la maîtrise « taille » créerait un
poule-œuf (on ne peut tailler sans sécateur, on n'aurait pas le sécateur sans
avoir taillé). C'est la différence de fond avec le magazine, dont la maîtrise EST
la condition d'apparition.

GARDE-FOU DE COUCHE (identique à `magazine`/`carnet`/`vigueur`) : `outils` vit au
niveau `sim`, AU-DESSUS du tick. Il importe `sim.vigueur` (fonds) et
`sim.actions.deblocage` (poser le marqueur + rouvrir la chaîne) — **jamais
l'inverse** : `engine`/`fields`/`plants` ne l'importent pas. Aucun RNG (philo #3).
Pas de joueur → pas d'appel ; le golden tourne SANS joueur → ce module n'est
jamais sollicité → no-op strict (golden intact).
"""
from __future__ import annotations

from sim import maitrise, vigueur
from sim.actions.deblocage import marquer_action, evaluer_deblocages, condition_remplie
from sim.actions.paillage import mulch_stock   # canal 3 : l'import matériau crédite le STOCK de mulch
from fields.ecofields import PAILLAGE_DOSE      # unité du stock (une dose = un geste `pailler`)

# --- Registre `OUTILS` data-driven (spec §B) --------------------------------
# Un outil = un MARQUEUR d'action à poser (le même vocabulaire que la chaîne de
# déblocage, `("action", "posseder_secateur")` dans `GESTE_UNLOCK`) + un COÛT
# Vigueur + un drapeau `offre` (l'outil est-il présenté à l'Atelier). Structure
# EXTENSIBLE : greffoir, bêche… s'ajouteront ici sans toucher la logique.
#
# `cout_vigueur` = PLACEHOLDER de calibrage F5 (comme `COUT_MAGAZINE`). Choisi
# MODÉRÉ (bien en-dessous du magazine) : l'outil d'entrée de gamme doit être
# accessible tôt, sur la seule Vigueur de base (MAX_BASE=100), sans progression
# préalable — sinon la chaîne taille resterait inatteignable au débutant (D82).
OUTILS: dict[str, dict] = {
    "secateur": {
        "marqueur": "posseder_secateur",
        "cout_vigueur": 40.0,   # placeholder, calibrage F5
        "offre": False,         # ④ : du kit de départ, plus vendu
        "gestes": ("couper", "bouturer"), "en_main": True,
        "pieces": ("lame", "metal"), "provenance": "depart",
        "bornes": {"diam_max_cm": 2.0},   # placeholder F5 (D165 §2)
    },
    # --- LAMES de coupe (sprint LAMES BORNÉES ①, D165, conception
    # `docs/joueur/outils/conception_bornes_outils.md` §2) ------------------------
    # Un seul geste de lame, `couper`, servi par la lame TENUE ; chaque lame a sa
    # BORNE physique (diamètre du segment, `segment.thickness_cm`). Clé GÉNÉRIQUE
    # `bornes` (les autres outils l'adopteront plus tard — non remplie ici) :
    #   - `diam_max_cm` : plus gros segment que l'outil tranche ; None = sans plafond ;
    #   - `diam_ref_cm` : (outil sans plafond) diamètre de référence d'effort, qui
    #                     tient lieu de capacité dans le facteur de travail.
    # Valeurs = PLACEHOLDERS de calibrage F5. Le tronc ENTIER reste `abattre` (hache).
    "coupe_branches": {
        "marqueur": "posseder_coupe_branches",
        "cout_vigueur": 40.0,   # placeholder, calibrage F5
        "offre": True,
        "fiche": "coupe-branches",
        "gestes": ("couper",), "en_main": True,
        "pieces": ("lame", "manche", "metal"), "provenance": "catalogue",
        "bornes": {"diam_max_cm": 4.5},
    },
    "scie": {
        "marqueur": "posseder_scie",
        "cout_vigueur": 45.0,   # placeholder, calibrage F5
        "offre": True,
        "fiche": "scie",
        "gestes": ("couper",), "en_main": True,
        "pieces": ("lame", "manche", "metal"), "provenance": "catalogue",
        "bornes": {"diam_max_cm": None, "diam_ref_cm": 15.0},
    },
    # --- Outils de PAYSAGE (sprint PÉRIPHÉRIE ④, conception §4.3) --------------
    # Trois entrées, zéro logique : `GESTE_UNLOCK` lit les marqueurs, la porte reste
    # Vigueur-SEULE (aucune maîtrise — sinon poule-œuf, cf. le sécateur). Coûts
    # PLACEHOLDERS de calibrage F5, ordonnés comme l'effort qu'ils permettent : la
    # hache (qui ouvre `abattre`, le geste le plus cher) est l'outil le plus cher.
    # D93 tombe pour ce périmètre : aucun inventaire à concevoir.
    "serpe": {
        "marqueur": "posseder_serpe",
        "cout_vigueur": 50.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("receper", "eteter"), "en_main": True,
        "pieces": ("lame", "manche", "metal"), "provenance": "catalogue",
    },
    "hache": {
        "marqueur": "posseder_hache",
        "cout_vigueur": 70.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("abattre",), "en_main": True,
        "pieces": ("lame", "manche", "metal"), "provenance": "catalogue",
    },
    # La pioche n'ouvre encore AUCUN geste : elle sera l'outil d'`entailler` au
    # tronçon ⑤ (entaille de falaise). Posée ici pour que le registre soit complet
    # côté Atelier ; sans entrée dans `GESTE_UNLOCK` elle n'a aucun effet.
    "pioche": {
        "marqueur": "posseder_pioche",
        "cout_vigueur": 60.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("entailler",), "en_main": True,
        "pieces": ("metal", "manche"), "provenance": "catalogue",
    },
    # --- Outils des PORTES de technique (sprint ACCÈS AUX GESTES ②, conception
    # `docs/joueur/gestes/conception_refonte_palette.md` §3.2) -------------------
    # Cinq entrées, zéro logique, même règle que plus haut : Vigueur SEULE, aucune
    # maîtrise (sinon poule et œuf). Chaque marqueur est LU par `PORTES_TECHNIQUE`
    # ou `GESTE_UNLOCK` (`sim/actions/deblocage.py`) : l'acheter DÉCOUVRE la
    # technique, qui ouvre ses gestes d'entrée. Coûts = PLACEHOLDERS de calibrage
    # F5, tous payables sur la Vigueur de base (100) ; le petit matériel (pots,
    # tuteurs) est le moins cher, la machine (broyeur) la plus chère.
    "broyeur": {
        "marqueur": "posseder_broyeur",    # ouvre `broyer` directement (l'outil fait le geste)
        "cout_vigueur": 60.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("broyer",), "en_main": True,
        "places": 2, "pousse": True,   # BROUETTE ① : une machine se pousse, ne se porte pas
        "pieces": ("metal",), "provenance": "catalogue",
    },
    "pots": {
        "marqueur": "posseder_pots",       # porte de `jardinage_hors_sol`
        "cout_vigueur": 30.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("poser_pot", "poser_bac_culture"), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    "tuteurs": {
        "marqueur": "posseder_tuteurs",    # porte de `palissage`
        "cout_vigueur": 30.0,   # placeholder, calibrage F5
        "offre": False,         # ④ : construits à l'Atelier (③), plus vendus
        "gestes": ("poser_tuteur",), "en_main": False,
        "pieces": (), "provenance": "atelier",
    },
    # Le greffoir seul n'ouvre RIEN : la porte de la greffe demande aussi le savoir,
    # qui vient d'une lettre (`lettre_greffe`, `sim/quetes_corpus.py`).
    "greffoir": {
        "marqueur": "posseder_greffoir",
        "cout_vigueur": 45.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("greffer",), "en_main": True,
        "pieces": ("lame", "manche", "metal"), "provenance": "catalogue",
    },
    "voile": {
        "marqueur": "posseder_voile",      # porte de `protection-climatique`
        "cout_vigueur": 40.0,   # placeholder, calibrage F5
        "offre": True,
        "gestes": ("poser_voile",), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    # --- Instrument d'OBSERVATION (sprint FENÊTRE MÉTÉO ③, conception
    # `docs/joueur/interface/conception_fenetre_meteo_rose.md` §3.3) ---------------
    # La girouette n'ouvre AUCUN geste : c'est un coq de métal sur la cheminée qui
    # montre d'où vient le vent. Deux clés optionnelles, génériques :
    #   - `requiert` : condition (grammaire de `deblocage`) sans laquelle l'outil n'est
    #     pas présenté — ici, la fenêtre météo ouverte par la lettre de Gaston ;
    #   - `fiche` : l'objet d'encyclopédie découvert à l'achat (il n'a pas de geste
    #     par lequel se découvrir à l'usage, comme le sécateur).
    "girouette": {
        "marqueur": "posseder_girouette",
        "cout_vigueur": 35.0,   # placeholder, calibrage F5
        "offre": True,
        "requiert": ("evenement", "fenetre_meteo"),
        "fiche": "girouette",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    # --- Outils INCARNÉS (sprint OUTILS INCARNÉS ①, D149, conception
    # `docs/joueur/outils/conception_outils_incarnes.md` §2.2) ------------------
    # Quatre entrées neuves. L'arrosoir et la bêche ne s'achètent pas (`offre`
    # False) : ils sont là au départ, comme le sécateur, rangés à l'abri de jardin
    # (`sim/outils_objets.init_outils_depart`). Leurs marqueurs ne sont lus par aucune table :
    # ils ne servent qu'à dire « possédé » de la même façon que les autres.
    # La grelinette et le composteur se COMMANDENT au catalogue (④). Le composteur
    # est l'objet qui sert `poser_bac` : le recevoir fait découvrir le compostage
    # (`PORTES_TECHNIQUE`), comme les pots ; il n'est pas tenu en main.
    "arrosoir": {
        "marqueur": "posseder_arrosoir",
        "cout_vigueur": 25.0,   # au départ ; prix du RACHAT s'il est percé (④), placeholder F5
        "offre": False,
        "gestes": ("arroser",), "en_main": True,
        "pieces": ("metal",), "provenance": "depart",
    },
    "beche": {
        "marqueur": "posseder_beche",
        "cout_vigueur": 40.0,   # au départ ; prix du RACHAT (④), placeholder F5
        "offre": False,
        "gestes": ("becher", "creuser", "porter_terre", "drainer", "endiguer", "deriver"),
        "en_main": True,
        "pieces": ("lame", "manche", "metal"), "provenance": "depart",
    },
    "grelinette": {
        "marqueur": "posseder_grelinette",
        "cout_vigueur": 50.0,   # placeholder, calibrage F5 (commande au ④)
        "offre": True,
        "gestes": ("grelinette",), "en_main": True,
        "pieces": ("metal", "manche"), "provenance": "catalogue",
    },
    "composteur": {
        "marqueur": "posseder_composteur",
        "cout_vigueur": 40.0,   # placeholder, calibrage F5 (commande au ④)
        "offre": True,
        "gestes": ("poser_bac",), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    # --- La BROUETTE (sprint BROUETTE ①, D153 §5) ----------------------------------
    # Construite à l'Atelier, jamais vendue (`cout_vigueur` 0 = hors catalogue, même dans
    # un monde sans outils incarnés). Ses règles vivent dans `sim/brouette.py`. Pièce
    # `manche` = ses brancards de bois : ils pourrissent dehors et se refont pareil.
    "brouette": {
        "marqueur": "posseder_brouette",
        "cout_vigueur": 0.0,
        "offre": False,
        "gestes": (), "en_main": False, "suit": True,
        "pieces": ("manche",), "provenance": "atelier",
    },
    # --- Objet d'ÉTABLI du kit de départ (ABRI DE JARDIN ①, D185 §4) --------------
    # La pierre à aiguiser n'ouvre aucun geste : elle est REQUISE pour affûter dans un
    # monde à abri (`sim/outils_usure.affuter`). Posée rangée à l'abri à l'ouverture
    # (`sim/abri_lieu.equiper`) ; sa fiche se découvre au premier affûtage.
    "pierre": {
        "marqueur": "posseder_pierre",
        "cout_vigueur": 10.0,   # pas vendue aujourd'hui ; placeholder F5
        "offre": False,
        "fiche": "pierre-à-aiguiser",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "depart",
    },
    # --- Objets d'ÉTABLI commandés (INTÉRIEUR ATELIER ①, D185 §4) -------------------
    # Aucun geste au jardin : ils servent les ACTIONS d'entretien (`sim/outils_usure.affuter`,
    # `sim/etabli.py`, `sim/atelier_construire.py`). Clé `rangement` = le lieu qui les
    # reçoit à la prise du colis ; tant que ce lieu n'existe pas (Atelier non bâti), ils ne
    # sont pas offerts (`rangement_pret`). Coûts = placeholders F5 (petit matériel).
    # Enclumette et lime : à regarder seulement (la faux n'existe pas, D189).
    "meule": {
        "marqueur": "posseder_meule",
        "cout_vigueur": 40.0,   # placeholder, calibrage F5
        "offre": True, "rangement": "atelier",
        "fiche": "meule",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    "etau": {
        "marqueur": "posseder_etau",
        "cout_vigueur": 30.0,   # placeholder, calibrage F5
        "offre": True, "rangement": "atelier",
        "fiche": "étau",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    "brosse": {
        "marqueur": "posseder_brosse",
        "cout_vigueur": 15.0,   # placeholder, calibrage F5
        "offre": True, "rangement": "atelier",
        "fiche": "brosse-métallique",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    "huile_lin": {
        "marqueur": "posseder_huile_lin",
        "cout_vigueur": 15.0,   # placeholder, calibrage F5
        "offre": True, "rangement": "atelier",
        "fiche": "huile-de-lin",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    "enclumette": {
        "marqueur": "posseder_enclumette",
        "cout_vigueur": 20.0,   # placeholder, calibrage F5
        "offre": True, "rangement": "atelier",
        "fiche": "enclumette",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
    "lime": {
        "marqueur": "posseder_lime",
        "cout_vigueur": 15.0,   # placeholder, calibrage F5
        "offre": True, "rangement": "atelier",
        "fiche": "lime",
        "gestes": (), "en_main": False,
        "pieces": (), "provenance": "catalogue",
    },
}

# Champs ajoutés par OUTILS INCARNÉS ① à chaque entrée :
#   - `gestes`     : verbes que l'outil sert (la table §2.2 du doc, vérifiée au code) ;
#   - `en_main`    : le geste exige-t-il l'outil TENU ? Vrai pour les outils à main ;
#                    faux pour les objets de POSE (pots, tuteurs, voile, composteur) et
#                    la girouette, qui restent gérés comme avant (posséder suffit) ;
#   - `pieces`     : `lame` / `manche` / `metal`, usées par `sim/outils_usure.py` (②).
#                    Toute lame porte aussi `metal` : elle rouille dehors (doc §3) ;
#   - `provenance` : `depart` (kit de départ rangé à l'abri : arrosoir, sécateur, bêche, D149 ;
#                    la pierre), `catalogue` (commandé, ④), `atelier` (construit, ③).
# Clés optionnelles de BROUETTE ① (lues par `sim/brouette.py` et `sim/outils_objets.py`) :
#   - `places` : places d'inventaire occupées (défaut 1) ;
#   - `pousse` : machine à pousser, transportable seulement avec la brouette ;
#   - `suit`   : saisi, l'objet SUIT le joueur au lieu d'aller en main (aucune place).
# OUTILS INCARNÉS ④ : `offre` veut désormais dire « au CATALOGUE » (commande livrée
# par colis, `sim/catalogue.py`) ; `cout_vigueur` = prix de la commande. L'Atelier ne
# vend plus rien.
# Gestes restés aux MAINS (pas d'outil plausible ou décision D2) : planter, recolter,
# manger, ecraser, deraciner, pincer, arracher, glaner, favoriser_auxiliaire, et les
# gestes de pose/compost/ruche/paillage dont l'outil n'est pas modélisé ici.

# LAMES BORNÉES ① : `tailler` n'est plus un choix du joueur mais le NOM d'une coupe
# fine. La façade interne `tailler` (automate, bancs, pont d'avant ②) reste servie
# par les mêmes lames que `couper` : l'alias le dit une fois, sans dupliquer le registre.
ALIAS_GESTE: dict[str, str] = {"tailler": "couper"}

# Index inverse verbe → outils TENUS qui le servent, dans l'ordre du registre (dérivé,
# jamais saisi à la main). Un verbe peut avoir PLUSIEURS outils (`couper` : les trois
# lames) ; c'est `outil_servant` qui choisit celui qui sert.
OUTILS_DU_GESTE: dict[str, tuple[str, ...]] = {}
for _outil, _spec in OUTILS.items():
    if _spec["en_main"]:
        for _geste in _spec["gestes"]:
            OUTILS_DU_GESTE[_geste] = OUTILS_DU_GESTE.get(_geste, ()) + (_outil,)
for _alias, _verbe in ALIAS_GESTE.items():
    OUTILS_DU_GESTE[_alias] = OUTILS_DU_GESTE[_verbe]

# Verbe → PREMIER outil (ordre du registre). Gardé pour le pont (`player.gestes_outil`,
# un seul outil par verbe côté vue jusqu'au tronçon ②) ; la logique lit `OUTILS_DU_GESTE`.
OUTIL_DU_GESTE: dict[str, str] = {g: o[0] for g, o in OUTILS_DU_GESTE.items()}


def outil_servant(objs: dict | None, verbe: str) -> str | None:
    """L'outil qui SERT `verbe` parmi les objets de l'avatar : celui EN MAIN s'il le
    sert ; à défaut le premier PORTÉ (ordre du registre) ; à défaut le premier
    possédé hors colis. None si aucun (geste à mains nues, monde sans outils incarnés,
    outil non possédé). Lecture pure, déterministe (ordre du registre, aucun RNG)."""
    outils = OUTILS_DU_GESTE.get(verbe, ())
    if not outils or objs is None:
        return None
    for lieux in (("main",), ("porte",)):
        for o in outils:
            if o in objs and objs[o]["lieu"] in lieux:
                return o
    return next((o for o in outils if o in objs and objs[o]["lieu"] != "boite"), None)


def capacite_coupe(outil: str) -> tuple[float | None, float]:
    """(borne, capacité) de coupe d'une lame, en cm de diamètre : la borne (None =
    sans plafond) et la capacité qui normalise le travail (la borne, ou le diamètre
    de référence d'effort pour un outil sans plafond)."""
    b = OUTILS[outil]["bornes"]
    return b["diam_max_cm"], b["diam_max_cm"] or b["diam_ref_cm"]


def _possede(game_state: dict, player: str, marqueur: str) -> bool:
    """Le joueur porte-t-il déjà ce marqueur d'outil ? Lecture PURE de la tranche
    `actions_faites` (là où `marquer_action` consigne les verbes-déclencheurs et
    les marqueurs d'outil, `sim/actions/deblocage.py`). Ne crée AUCUNE clé (no-op
    golden) : un joueur sans couche déblocage n'a rien acquis → False."""
    faites = game_state.get("actions_faites")
    if not faites:
        return False
    porte = faites.get(player)
    return bool(porte) and marqueur in porte


def est_objet(outil: str) -> bool:
    """L'article du catalogue devient-il un OBJET qui a un lieu ? Oui s'il sert un geste
    ou se range à l'établi ; non pour la girouette (elle va sur la cheminée)."""
    return bool(OUTILS[outil]["gestes"]) or "rangement" in OUTILS[outil]


def rangement_pret(game_state: dict, player: str, spec: dict) -> bool:
    """Le lieu qui doit recevoir l'objet (`rangement`) existe-t-il ? Vrai sans cette clé ;
    un objet d'établi attend l'Atelier BÂTI. Lecture pure. (Pas une condition `requiert` :
    sa grammaire lit des marqueurs définitifs, or l'Atelier peut être démonté.)"""
    if "rangement" not in spec:
        return True
    from sim.outils_usure import atelier_bati   # différé : `outils_usure` lit ce registre
    return atelier_bati(game_state, player)


def offre_outils(game_state: dict, player: str) -> list[str]:
    """Outils présentés à l'Atelier pour ce joueur (spec §B) : ceux dont le drapeau
    `offre` est ouvert ET dont la condition `requiert` (optionnelle) est remplie —
    la girouette attend la fenêtre météo (FENÊTRE MÉTÉO ③). Sans `requiert`, porte
    Vigueur-SEULE, aucune maîtrise à vérifier. Tri STABLE = ordre du registre
    (déterminisme, pas de RNG). Lecture PURE. Le `game_state`/`player` sont acceptés
    pour figer la signature (parité `magazine_offres`) et brancher un futur gating
    par état sans casser l'appelant."""
    return [outil for outil, spec in OUTILS.items() if spec.get("offre")
            and rangement_pret(game_state, player, spec)
            and ("requiert" not in spec
                 or condition_remplie(game_state, player, spec["requiert"]))]


def acquerir_outil(game_state: dict, player: str, outil: str) -> bool:
    """OBSOLÈTE depuis OUTILS INCARNÉS ④ : l'Atelier ne vend plus, le pont commande au
    catalogue (`sim/catalogue.py`, livraison par colis). Gardée comme ACHAT À LIVRAISON
    IMMÉDIATE pour les tests et bancs qui ne passent pas par la boîte aux lettres.

    Acquiert un outil à l'Atelier : gate offre → (idempotence) → dépense Vigueur
    → pose le marqueur → rouvre la chaîne de déblocage (spec §B). Renvoie `True` ssi
    l'acquisition a eu lieu, `False` SANS aucun effet sinon. Jumeau
    d'`acheter_au_magazine` : event-driven HORS TICK (appelé par le pont/UI, jamais
    le tick). Aucune exception (bool franc, kickoff §Le patron).

    Séquence (ordre important pour ne JAMAIS débiter sans livrer) :
      1. GATE STRICT — `outil` doit être dans `offre_outils(...)` au moment de
         l'acquisition (on RE-VÉRIFIE, on ne fait pas confiance à l'appelant). Hors
         offre → `False`, rien débité.
      2. IDEMPOTENCE — si le marqueur est DÉJÀ posé (outil déjà possédé), on refuse
         proprement SANS nouvelle dépense (`False`) : ré-acquérir ne coûte rien et ne
         double rien. Distinct d'un « succès » : l'appelant sait qu'aucun débit n'a
         eu lieu (le `bilan` du pont rafraîchit la Vigueur inchangée).
      3. VIGUEUR — `vigueur.spend(cost)` renvoie le RATIO d'effort : 1.0 ssi payé en
         entier. Fonds insuffisants → ratio < 1.0 ; on ANNULE (on ne livre pas un
         outil à moitié payé). NB : `spend` draine `min(cost, courante)` même en
         échec — coût « tenté » de l'acte (sémantique de `sim/actions.py`).
      4. LIVRAISON — `marquer_action(gs, player, marqueur)` pose l'outil, puis
         `evaluer_deblocages(gs, player)` rouvre tout geste que ce marqueur débloque
         (`couper`, puis `tailler` en cascade). `True`.

    PUR côté écolo : touche UNIQUEMENT l'état JOUEUR (`vigueur`, `actions_faites`/
    `gestes_debloques`), jamais les champs ni le tick. Aucun RNG."""
    if outil not in offre_outils(game_state, player):
        return False                          # gate : hors offre, aucun effet
    marqueur = OUTILS[outil]["marqueur"]
    if _possede(game_state, player, marqueur):
        return False                          # déjà possédé → pas de nouvelle dépense
    cost = OUTILS[outil]["cout_vigueur"]
    if vigueur.spend(game_state, player, cost, travail=False) < 1.0:
        return False                          # fonds insuffisants → acquisition annulée
    marquer_action(game_state, player, marqueur)
    # OUTILS INCARNÉS ① : l'outil acheté devient un OBJET rangé à l'abri (l'appentis
    # depuis APPENTIS VISIBLE ① ; no-op dans un monde sans outils incarnés). Import
    # différé : `outils_objets` lit ce registre, l'importer en tête ferait un cycle.
    from sim.outils_objets import livrer
    from sim.outils_usure import lieu_abri   # ABRI DE JARDIN ① : l'abri, la hache à l'appentis
    livrer(game_state, player, outil, lieu_abri(game_state, outil))
    if "fiche" in OUTILS[outil]:
        maitrise.decouvrir(game_state, player, OUTILS[outil]["fiche"])
    evaluer_deblocages(game_state, player)
    return True


# --- Registre `MATERIAUX` data-driven (moyens d'agir ③, canal 3) -------------
# L'Atelier fournit aussi de la MATIÈRE contre Vigueur : un import EXTERNE de mulch,
# parallèle au magazine de graines (le magazine importe déjà des espèces « de
# l'extérieur ») → le principe de `paillage.py` (« le mulch VIENT de quelque part »)
# TIENT : ce n'est pas du « mulch abstrait », c'est un achat explicite en Vigueur.
# Un matériau = une NATURE de `NATURES_MULCH` (ici `paille`, déjà couplée) + une
# DOSE créditée au stock (en unités de `PAILLAGE_DOSE` : un geste `pailler` en
# consomme une) + un COÛT Vigueur + un drapeau `offre`. EXTENSIBLE (botte de BRF,
# ballot de foin…) sans toucher la logique. `dose`/`cout_vigueur` = PLACEHOLDERS de
# calibrage F5 : trois doses par botte, coût MODÉRÉ (dépannage bon marché, sans
# remplacer le glanage/la récolte gratuits — l'import RESTE un pis-aller Vigueur).
MATERIAUX: dict[str, dict] = {
    "botte_paille": {
        "nature": "paille",
        "dose": 3.0 * PAILLAGE_DOSE,   # placeholder, calibrage F5
        "cout_vigueur": 20.0,          # placeholder, calibrage F5
        "offre": True,
    },
}


def offre_materiaux(game_state: dict, player: str) -> list[str]:
    """Matériaux présentés à l'Atelier (parité `offre_outils`) : ceux dont le drapeau
    `offre` est ouvert. Vigueur-SEULE, aucune maîtrise → liste STABLE (ordre du
    registre, déterminisme). Lecture PURE ; `game_state`/`player` acceptés pour figer
    la signature et brancher un futur gating sans casser l'appelant."""
    return [mat for mat, spec in MATERIAUX.items() if spec.get("offre")]


def acquerir_materiau(game_state: dict, player: str, materiau: str) -> bool:
    """OBSOLÈTE depuis OUTILS INCARNÉS ④ (même raison qu'`acquerir_outil`) : la botte se
    commande au catalogue. Gardée pour les tests (livraison immédiate).

    Acquiert un matériau (mulch) à l'Atelier : gate offre → dépense Vigueur →
    crédite le STOCK de mulch de sa nature (moyens d'agir ③, canal 3). Renvoie `True`
    ssi l'acquisition a eu lieu, `False` SANS aucun effet sinon. Jumeau
    d'`acquerir_outil` (event-driven HORS TICK), à ceci près qu'il n'est PAS
    idempotent (on peut racheter du mulch autant qu'on veut : c'est un consommable,
    pas un outil) et qu'il pose de la MATIÈRE (stock) plutôt qu'un marqueur.

    Séquence (ordre important pour ne JAMAIS débiter sans livrer) :
      1. GATE STRICT — `materiau` doit être dans `offre_materiaux(...)` (on
         RE-VÉRIFIE, on ne fait pas confiance à l'appelant). Hors offre → `False`.
      2. VIGUEUR — `vigueur.spend(cost)` renvoie le RATIO d'effort : 1.0 ssi payé en
         entier. Fonds insuffisants → ratio < 1.0 ; on ANNULE (pas de botte à moitié
         payée). NB : `spend` draine `min(cost, courante)` même en échec.
      3. LIVRAISON — `mulch_stock(gs)[nature] += dose` : la matière atterrit au stock,
         `pailler` la posera au sol (le principe `paillage.py` tient : mulch sourcé).

    PUR côté écolo : touche l'état JOUEUR (`vigueur`) + le STOCK profil (`mulch_stock`,
    patron `player_seed_bank`, PAS un champ du tick) — jamais les champs ni le tick.
    Aucun RNG (philo #3)."""
    if materiau not in offre_materiaux(game_state, player):
        return False                          # gate : hors offre, aucun effet
    spec = MATERIAUX[materiau]
    if vigueur.spend(game_state, player, spec["cout_vigueur"], travail=False) < 1.0:
        return False                          # fonds insuffisants → acquisition annulée
    mulch_stock(game_state)[spec["nature"]] += spec["dose"]
    return True
