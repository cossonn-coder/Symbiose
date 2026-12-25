"""
SYMBIOSE — sim/clonal.py
LES TOUFFES QUI COURENT : une vivace installée avance par son bord, à sa vraie vitesse.
Conception : `docs/vegetal/sante/conception_releve_vivaces.md`, points 3 à 5.

📖 Pédagogie — une touffe ne se ressème pas, elle MARCHE : un stolon, un rhizome ou un
drageon part de la mère et s'enracine un peu plus loin. La pousse est une copie de sa mère
(mêmes gènes, pas de père, ≠ `reproduction.py`). Une fois par an, au printemps, dans une
semaine tirée pour chaque pied :
  - la VITESSE de l'espèce (`vitesse_touffe_cm`, × le gène `vigueur_clonale`) dit jusqu'où.
    Une pousse naît à `PAS_CM` au moins : une espèce lente (15 cm par an) n'en fait donc pas
    chaque année, mais une tous les deux ou trois ans ;
  - la mère a une belle saison et un hiver derrière elle, et elle est en feuilles ;
  - la place est libre en surface, et loin des pieds de la même espèce : un tapis plein ne
    s'épaissit plus, il avance par son bord. C'est ce qui le freine, sans aucun plafond ;
  - la pousse a son besoin : du clair au sol, ou du phosphore (`chance_de_prendre`) ;
  - la BÊCHE la coupe si elle est passée dans l'année sur l'une des parcelles traversées.

L'ALLÉE. Bambou, ortie, menthe et framboisier passent dessous et ressortent en face, un mètre
plus loin au plus (`passe_sous_allee`). La tuile d'arrivée n'a peut-être pas encore vécu sa
semaine, ou déjà : ces pousses attendent donc dans un TAMPON du monde (`game_state`), et sortent
toutes ensemble après la boucle des tuiles (`sortir_en_face`), rangées par place. L'ordre des
tuiles ne décide rien.

INVARIANTS (philo de design) :
  #1/#2 — le coût de cloner passe par un état PHYSIOLOGIQUE (`stress_memory`), pas par un malus
          direct ; la contrainte (place, clair, terre) précède la réponse (la pousse prend).
  #3    — déterministe, aucun hasard vivant : tout tirage passe par `_hash_noise`.

Pour mémoire, jusqu'au sprint de la relève une plante mûre pouvait émettre un ramet toutes les
trois ou quatre semaines, dès sa première année (`clonal_radius_cm`, `clonal_interval`) : le
bambou et le trèfle prenaient tout. L'ancien code est gardé en bas du fichier.

Couche `sim` : lit `fields` et `plants`. Appelé par `sim/engine` (étape 9e, puis fin de tick).
"""
from __future__ import annotations

import math

from calendrier import SAISONS, wiy_de
from constants import PLOT_CM
from fields import _hash_noise
from fields.clair import clair_au_sol
from fields.sous_sol import sous_sol_du_monde
from sim.capacite import recrutement_bloque

# --- Constantes (près du module, pas dans plants — règle de couches) ---
# Au-delà de cette fraction couverte, la place est prise en surface. Lu aussi par les recrues
# (`sim/engine/mortalite.py`).
COUVERTURE_SATURATION = 0.85
# Pour mémoire : lumière de la semaine qu'il fallait à tout stolon ou drageon ; le besoin est
# maintenant celui de l'espèce, sur la saison (`clair_requis`).
# CLONAL_LIGHT_SEUIL = 0.30
# Énergie minimale de la mère (façade `vigueur_plante`). Ne sert plus qu'à la bouture
# (`sim/actions/bouture.py`) : pour courir, c'est le feuillage qui compte (`FEUILLAGE_MIN`).
CLONAL_VIGUEUR_SEUIL = 0.02
# Coût d'une pousse pour sa mère : une bouffée de stress physiologique (`stress_memory`, de 0 à
# 1), comme une perturbation. Qui tapisse grandit et grène moins.
CLONAL_STRESS_COST = 0.06

# Les semaines où une touffe avance : de la mi-avril à la fin du printemps. Plus tôt, la violette
# et la menthe n'ont pas refait leurs feuilles [relevé, monde full, n=3 graines].
RENDEZ_VOUS = range(5, SAISONS["printemps"].stop)
# « En place depuis un an » : une pousse ne court pas le printemps même de sa naissance. On demande
# trois quarts d'an, c'est-à-dire une belle saison et un hiver derrière elle. À un an tout juste, un
# pied né en semaine 10 et tiré en semaine 8 manquait son tour de deux semaines ; un trèfle, qui
# vit deux ans, n'en avait plus d'autre, et l'espèce s'éteignait [monde full, graine 7].
AGE_MIN = 0.75
FEUILLAGE_MIN = 0.3               # une mère dégarnie refait d'abord ses feuilles [essai]
PAS_CM = 40.0                     # une pousse naît au moins à cette distance [essai]
ECART_CM = 0.8 * PAS_CM           # rien plus près d'un pied de la même espèce [essai]
SOUS_ALLEE_CM = (0.0, 50.0, 100.0)    # chemin en plus, pour ressortir en face
# Semaines pendant lesquelles un coup de bêche coupe ce qui passe. 52 COMPRIS : le compteur a
# déjà vieilli d'un cran quand les touffes le lisent (8d avant 9e), et bêcher chaque année à
# la même semaine ne doit laisser aucun trou.
BECHE_SEMAINES = 52

# Clé du tampon monde dans `game_state` : créée au besoin, retirée par `sortir_en_face`.
TAMPON = "touffes_tampon"
# Canaux de hash : l'année × 64, plus un canal par usage ; les brins en prennent un chacun.
_CANAL, _SEMAINE, _DIRECTION, _PAS, _BESOIN = 0x70FF, 0, 1, 8, 32


def _mature(plant) -> bool:
    """La plante est-elle assez avancée pour émettre un ramet ? Non-ligneuse :
    dernier stade atteint. ARBRE (`age_curve`, relève ③ — rejets du figuier) :
    un seul stade « arbre » → le critère de stade le dirait mûr dès sa naissance ;
    on lit donc l'âge de maturité (`maturity_years`), miroir de `is_seed_bearing`."""
    cls = plant.plant_class
    if hasattr(cls, "age_curve"):
        return plant.age_years >= getattr(cls, "maturity_years", 0.0)
    stages = cls.growth_stages
    return plant.current_stage >= len(stages) - 1


def _plot_of(x_cm: float, y_cm: float) -> tuple:
    """Plot-foyer (row, col) d'une position continue (miroir de PlantInstance)."""
    return int(math.floor(y_cm / PLOT_CM)), int(math.floor(x_cm / PLOT_CM))


# --- Ce qu'il faut à une pousse --------------------------------------------------------
def _rampe(x: float, requis: tuple | None) -> float:
    if requis is None:
        return 1.0
    rien, plein = requis
    return max(0.0, min(1.0, (x - rien) / (plein - rien)))


def chance_de_prendre(cls, eco, r: int, c: int) -> float:
    """De 0 à 1 : ce que cette parcelle offre à une jeune plante de l'espèce, d'après les besoins
    de sa fiche (clair au sol, phosphore du haut). 1 pour une espèce sans besoin."""
    return (_rampe(clair_au_sol(eco, r, c), cls.clair_requis)
            * _rampe(eco.p.at_plot(r, c), cls.phosphore_requis))


def _prend(cls, tile, eco, x: float, y: float, tirage: float) -> bool:
    """La pousse prend-elle ici ? Place en surface, besoin, et aucun pied de l'espèce trop près."""
    r, c = _plot_of(x, y)
    return (tile.is_valid_plot(r, c)
            and eco.couverture_sol.at_plot(r, c) < COUVERTURE_SATURATION
            and tirage < chance_de_prendre(cls, eco, r, c)
            and not any(p.is_alive and p.plant_class is cls
                        and math.hypot(p.x_cm - x, p.y_cm - y) < ECART_CM for p in tile.plants))


# --- La bêche --------------------------------------------------------------------------
def parcelles_du_trait(x0: float, y0: float, x1: float, y1: float) -> set:
    """Les parcelles (r, c) que traverse un trait. On le coupe à chaque ligne de la grille ; le
    milieu de chaque morceau dit la parcelle. Hors tuile, les indices sortent de la grille."""
    coupures = {0.0, 1.0}
    for a, b in ((x0, x1), (y0, y1)):
        if a != b:
            premiere = math.ceil(min(a, b) / PLOT_CM)
            derniere = math.floor(max(a, b) / PLOT_CM)
            coupures |= {(k * PLOT_CM - a) / (b - a) for k in range(premiere, derniere + 1)}
    bornes = sorted(coupures)
    return {_plot_of(x0 + (x1 - x0) * (t + u) / 2.0, y0 + (y1 - y0) * (t + u) / 2.0)
            for t, u in zip(bornes, bornes[1:])}


def _coupee(eco, x0: float, y0: float, x1: float, y1: float) -> bool:
    """La bêche est-elle passée dans l'année sur le chemin de la pousse, dans cette tuile ?"""
    if eco.coupes is None:
        return False
    return any(0 <= r < eco.rows and 0 <= c < eco.cols
               and eco.coupes[r][c] is not None and eco.coupes[r][c] <= BECHE_SEMAINES
               for r, c in parcelles_du_trait(x0, y0, x1, y1))


# --- La pousse -------------------------------------------------------------------------
def _poser(mere, tile, x: float, y: float) -> str | None:
    """Pose la pousse, copie de sa mère, et la fait payer à celle-ci. Rend la ligne du journal,
    None si la parcelle refuse (sous un toit)."""
    cls = mere.plant_class
    pousse = tile.add_plant(cls, *_plot_of(x, y))
    if pousse is None:
        return None
    # L'expression plastique suit : la pousse naît acclimatée comme sa mère. `branch_count` reste
    # à 0 : elle rejoue la séquence, sa k-ième branche tire le même angle (air de famille).
    pousse.genes = dict(mere.genes)
    pousse.F = mere.F                          # clone : même consanguinité (D139 ②)
    pousse.expression.update(mere.expression)
    pousse.form_seed = mere.form_seed
    pousse.x_cm, pousse.y_cm = x, y
    mere.stress_memory = min(1.0, mere.stress_memory + CLONAL_STRESS_COST)
    # Le mot entre parenthèses choisit la phrase du carnet (`sim/evenements.py`).
    mode = cls.clonal_mode if cls.clonal_mode != "none" else "touffe"
    return f"    🌿 Ramet ({mode}) : {cls.name} @{pousse.position} [clone de @{mere.position}"


def emettre_ramets(tile, eco, seed: int, week: int, passages: list | None = None) -> list[str]:
    """Les touffes de la tuile avancent (étape 9e). Au printemps seulement : rien ne s'enracine
    en hiver. Une pousse qui sort de la tuile va dans `passages` si son espèce passe sous
    l'allée ; sinon, ou sans `passages`, elle est perdue. Rend les lignes du journal."""
    semaine = wiy_de(week)
    if semaine not in RENDEZ_VOUS or recrutement_bloque(tile):
        return []
    log = []
    canal = _CANAL + (week - 1) // 52 * 64
    for mere in list(tile.plants):
        cls = mere.plant_class
        if (cls.vitesse_touffe_cm <= 0.0 or not mere.is_alive or mere.age_years < AGE_MIN
                or not _mature(mere)):
            continue
        place = int(tile.origin_y_cm + mere.y_cm), int(tile.origin_x_cm + mere.x_cm)
        if (RENDEZ_VOUS.start + int(len(RENDEZ_VOUS) * _hash_noise(seed, canal + _SEMAINE, *place))
                != semaine or mere.feuillage < FEUILLAGE_MIN):
            continue
        avance = cls.vitesse_touffe_cm * mere.gene("vigueur_clonale")
        pas = max(PAS_CM, avance)
        depart = _hash_noise(seed, canal + _DIRECTION, *place)
        for brin in range(cls.stolons_par_an):
            if _hash_noise(seed, canal + _PAS + brin, *place) >= avance / pas:
                continue
            # Les brins partent en étoile : ils ne se gênent pas entre eux.
            angle = 2.0 * math.pi * (depart + brin / cls.stolons_par_an)
            dx, dy = math.cos(angle), math.sin(angle)
            x, y = mere.x_cm + pas * dx, mere.y_cm + pas * dy
            tirage = _hash_noise(seed, canal + _BESOIN + brin, *place)
            if not tile.is_valid_plot(*_plot_of(x, y)):
                if passages is not None and cls.passe_sous_allee:
                    passages.append((place, brin, tile, mere, dx, dy, pas, tirage))
                continue
            if (_prend(cls, tile, eco, x, y, tirage)
                    and not _coupee(eco, mere.x_cm, mere.y_cm, x, y)):
                ligne = _poser(mere, tile, x, y)
                if ligne:
                    log.append(ligne + "]")
    return log


def sortir_en_face(game_state: dict) -> dict:
    """Vide le tampon : les pousses parties sous l'allée ressortent sur la tuile d'en face, un
    mètre plus loin au plus. Appelé UNE fois, après la boucle des tuiles. Rend les lignes du
    journal par tuile d'arrivée, `{tile_id: [lignes]}`."""
    passages = game_state.pop(TAMPON, None)
    if not passages:
        return {}
    sol = sous_sol_du_monde(game_state)
    fenetres = {t.tile_id: (t, fen) for t, fen in zip(game_state["tiles"], sol.fenetres)}
    journal: dict = {}
    for _place, _brin, tile, mere, dx, dy, pas, tirage in sorted(passages, key=lambda p: p[:2]):
        _, chez = fenetres[tile.tile_id]
        if chez.isolee:
            continue                     # tuiles superposées d'un banc : pas de voisine
        x0, y0 = chez.ox + mere.x_cm, chez.oy + mere.y_cm
        arrivee = next(((t, fen, pas + plus) for plus in SOUS_ALLEE_CM
                        for t, fen in fenetres.values()
                        if t is not tile and not fen.isolee and t.is_valid_plot(
                            *_plot_of(x0 + (pas + plus) * dx - fen.ox,
                                      y0 + (pas + plus) * dy - fen.oy))), None)
        if arrivee is None:
            continue                     # rien en face : la ceinture, ou la maison
        hote, fen, long = arrivee
        x1, y1 = x0 + long * dx, y0 + long * dy
        x, y = x1 - fen.ox, y1 - fen.oy
        # Rien ne passe sous la maison.
        if any(sol.sous_maison((c + 0.5) * PLOT_CM, (r + 0.5) * PLOT_CM)
               for r, c in parcelles_du_trait(x0, y0, x1, y1)):
            continue
        # Le chemin est coupé au bord de l'une ou de l'autre tuile, chacune dans son repère.
        if any(_coupee(f.eco, x0 - f.ox, y0 - f.oy, x1 - f.ox, y1 - f.oy) for f in (chez, fen)):
            continue
        if recrutement_bloque(hote) or not _prend(mere.plant_class, hote, fen.eco, x, y, tirage):
            continue
        ligne = _poser(mere, hote, x, y)
        if ligne:
            journal.setdefault(hote.tile_id, []).append(
                f"{ligne}, tuile {tile.tile_id}, sous l'allée]")
    return journal


# --- Pour mémoire : la cadence en semaines (sprint LUXURIANCE ②, D65 §2.2), remplacée par la
# vraie vitesse des touffes (relève des vivaces). Lisait `clonal_radius_cm`, `clonal_interval`
# et la façade `vigueur_plante`. ---
#
# _MODES_HELIOPHILES = ("stolon", "drageon")
#
# def _offset_hashe(mother, seed: int, week: int, radius: float) -> tuple:
#     """Direction + distance du ramet, DÉTERMINISTES (philo #3). Deux canaux de
#     `_hash_noise` décorrélés (décalés de reproduction.py par des multiplicateurs
#     de semaine distincts) : l'un pour l'angle, l'autre pour la distance. Distance
#     en sqrt(u) → répartition surfacique uniforme dans le disque (pas de
#     sur-concentration au centre)."""
#     r, c = mother.position
#     u_angle = _hash_noise(seed, week * 31, r, c)
#     u_dist = _hash_noise(seed, week * 37, r, c)
#     angle = u_angle * 2.0 * math.pi
#     dist = radius * math.sqrt(u_dist)
#     return math.cos(angle) * dist, math.sin(angle) * dist
#
#
# def _peut_etablir(cls, tr: int, tc: int, tile, eco) -> bool:
#     """Gate d'établissement du ramet sur le plot cible (tr, tc) :
#       • plot VALIDE sur la tuile ;
#       • couverture < COUVERTURE_SATURATION → auto-limitation + cap perf ;
#       • gate de MODE : stolon/drageon exigent de la lumière au sol ; rhizome non.
#     Lecture seule des champs (`couverture_sol`, `lumiere`) — aucune mutation."""
#     if not tile.is_valid_plot(tr, tc):
#         return False
#     if eco.couverture_sol.at_plot(tr, tc) >= COUVERTURE_SATURATION:
#         return False
#     if cls.clonal_mode in _MODES_HELIOPHILES:
#         if eco.lumiere.at_plot(tr, tc) < CLONAL_LIGHT_SEUIL:
#             return False
#     return True
#
#
# def emettre_ramets(tile, eco, seed: int, week: int) -> list[str]:
#     """Émission clonale pour toute la tuile ce tick. Pour chaque plante VIVANTE,
#     MATURE, de `clonal_mode != "none"`, dans sa fenêtre de cadence et assez
#     vigoureuse : tire un offset hashé, teste le gate d'établissement, et — si tout
#     passe — pose un ramet (clone génétique) via `tile.add_plant`, en imputant le
#     coût à la mère. Un ramet AU PLUS par mère et par tick (borne perf simple).
#
#     Déterministe (philo #3). No-op si aucune clonale mature → golden NEUTRE hors
#     trèfle stolonifère du smoke. Renvoie les lignes de log (diégétiques)."""
#     log = []
#     # DORMANCE CLONALE (sprint frein_rejets_figuier ①) : rien ne s'enracine en
#     # hiver — ni stolon, ni rhizome, ni drageon. Les deux portes d'établissement
#     # (lumière au sol, couverture) sont calibrées pour la saison FEUILLÉE : en
#     # hiver, caduc nu + herbe rase les ouvrent grand, et l'émission tournait à
#     # contre-saison (mesure 2026-11-09, verger_mur : 164 rejets de figuier en
#     # 25 ans, TOUS nés en hiver). Test placé AVANT tout tirage/lecture d'état.
#     if saison_de(wiy_de(week)) == "hiver":
#         return log
#     # Backstop PUR-perf (sprint PERF ③) : tuile au cap dur → aucun ramet ce tick.
#     # Disjoncteur jamais atteint en jeu normal (cf. sim/capacite.py).
#     if recrutement_bloque(tile):
#         return log
#     for mother in list(tile.plants):
#         if not mother.is_alive:
#             continue
#         cls = mother.plant_class
#         if cls.clonal_mode == "none" or not _mature(mother):
#             continue
#         r, c = mother.position
#         # Cadence : une fenêtre d'émission toutes `clonal_interval` semaines
#         # (porte hashée, pas un modulo de calendrier → indépendant du décalage).
#         # Gène `vigueur_clonale` (D139 ④) : la chance par semaine ET la portée sont
#         # multipliées par le gène (prix : moins de graines, `taux_graines`).
#         vc = mother.gene("vigueur_clonale")
#         if _hash_noise(seed, week * 41, r, c) >= vc / max(1, cls.clonal_interval):
#             continue
#         # Vigueur : la mère doit avoir l'énergie de cloner (façade read-only).
#         if vigueur_plante(mother, eco) < CLONAL_VIGUEUR_SEUIL:
#             continue
#         dx, dy = _offset_hashe(mother, seed, week, cls.clonal_radius_cm * vc)
#         tx, ty = mother.x_cm + dx, mother.y_cm + dy
#         tr, tc = _plot_of(tx, ty)
#         if not _peut_etablir(cls, tr, tc, tile, eco):
#             continue
#         ramet = tile.add_plant(cls, tr, tc)
#         if ramet is None:
#             continue
#         # Clone : vecteur de gènes COPIÉ (pas de brassage). L'expression plastique
#         # (priming maternel) suit le même principe que la graine → le ramet naît
#         # dans l'état d'acclimatation de la mère.
#         ramet.genes = dict(mother.genes)
#         ramet.F = mother.F                      # clone : même consanguinité (D139 ②)
#         ramet.expression.update(mother.expression)
#         ramet.form_seed = mother.form_seed      # air de famille : même patron de branches
#         # branch_count reste 0 : le ramet REJOUE la séquence de débourrement depuis le
#         # début → sa k-ième branche tire le même angle que la k-ième de la mère.
#         # Position continue = le point d'enracinement réel du stolon/rhizome.
#         ramet.x_cm, ramet.y_cm = tx, ty
#         # Coût sur la MÈRE : bouffée de stress physiologique (puise l'énergie propre
#         # → arbitrage graines ↔ ramets). Intégré comme les perturbations, clampé.
#         mother.stress_memory = min(1.0, mother.stress_memory + CLONAL_STRESS_COST)
#         log.append(f"    🌿 Ramet ({cls.clonal_mode}) : {cls.name} "
#                    f"@{(tr, tc)} [clone de @{(r, c)}]")
#     return log
