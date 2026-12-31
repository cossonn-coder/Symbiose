# SYMBIOSE — tools/jardinier_auto/execution.py
# Étape 5 de la boucle (§3.5) : traduire un `Plan` décidé en appel `sim.actions`.
# C'est la SEULE surface où l'automate touche le monde, et elle passe par les MÊMES
# fonctions que le joueur (philo #2 : aucune API privilégiée « soigner cette
# plante »). La vue Godot verra simplement leurs effets dans le snapshot suivant.
#
# Tronçon ② : toute la table §5 est câblée — arroser, recolter, pailler, broyer,
# recolter_paille, deraciner, tailler, grelinette. Chaque verbe renvoie un résultat
# NORMALISÉ pour la trace : "ok" | "tronque" | "echec".
#
# NOTE budget : le budget de Vigueur (coupe des gestes qui ne rentrent pas) est géré
# EN AMONT par la boucle (mode paie_vigueur). Ici on exécute et on rapporte
# fidèlement : les gestes `sim.actions` dépensent la Vigueur en interne et REFUSENT
# si le solde ne couvre pas — un "echec" reflète ce refus. Le respect fin de
# `gestes_debloques` (verrouillage par maîtrise) est câblé au ③.

from __future__ import annotations

from constants import PLOT_CM
from sim import actions as ACT
from sim import eau_arrosoir as EA   # eau de l'arrosoir ①
from sim.magazine import acheter_au_magazine
from sim.outils_objets import ramasser_pour   # outils incarnés ①
from sim.outils_usure import user_au_geste   # outils incarnés ② : l'outil s'use au geste
from sim.traces_sol import SORTE_DU_VERBE, ecrire_trace

# Gestes sur le VIVANT d'autrui : le point visé est celui de `plan.cible_obj`, pas
# celui de la cultivée en cours.
_SUR_CIBLE = frozenset(("broyer", "recolter_paille", "deraciner", "tailler"))


def point_vise(plant, plan):
    """GESTES LISIBLES ⑤ — le point `(x_cm, y_cm)` TUILE-LOCAL que vise le geste :
    la plante touchée (sa position continue), ou le centre du plot d'un `planter`
    créatif ou d'un `repiquer`. None pour un geste sans lieu (achat au magazine,
    rondelle posée au niveau de la tuile). Lecture pure : sert à la trace au sol ET
    au journal (la vue y joue l'animation de l'outil)."""
    if plan.verbe in _SUR_CIBLE:
        cible = plan.cible_obj
    elif plant is not None and plan.verbe != "repiquer":   # repiquer : le plot d'arrivée
        cible = plant
    else:
        cr = plan.cible_obj
        if cr.tile is None or cr.r is None:
            return None
        return ((cr.c + 0.5) * PLOT_CM, (cr.r + 0.5) * PLOT_CM)
    return (round(float(cible.x_cm), 1), round(float(cible.y_cm), 1))


def executer(game_state: dict, player: str, eco, plant, plan) -> tuple[str, int | None]:
    """Joue le geste puis, s'il a porté, laisse sa TRACE au sol (GESTES LISIBLES ⑤ :
    l'automate passe par les façades, pas par la route du pont qui écrit celle du
    joueur — sans ceci ses gestes ne marqueraient pas le sol). Hors tick, comme
    le reste de l'automate → golden neutre. Renvoie `(resultat, nombre)` : "ok" |
    "tronque" | "echec", et les pièces cueillies (None pour tout autre geste)."""
    # OUTILS INCARNÉS ① : l'automate va chercher l'outil du geste s'il le possède
    # (où qu'il traîne). Il appelle les façades, pas le pont : la règle « en main »
    # ne le bloque pas : un geste dont il n'a pas l'outil, il le joue comme avant
    # (dispense de fait, assumée — l'automate est un banc, pas un joueur).
    ramasser_pour(game_state, player, plan.verbe)
    # EAU DE L'ARROSOIR ① : vide, il le remplit au puits d'abord (Vigueur payée comme
    # le joueur ; trop las → l'arrosage échoue, comme tout geste impayable).
    if plan.verbe == "arroser" and EA.a_vide(game_state, player):
        EA.remplir(game_state, player, "puits")
    nombre = None
    if plan.verbe == "recolter":
        # Même façade que le joueur : ce qui est pris va dans la même réserve (D137).
        nombre = ACT.recolter(game_state, player, plant, eco).nombre
        resultat = "ok" if nombre else "echec"
    else:
        resultat = _jouer(game_state, player, eco, plant, plan)
    if resultat != "echec":
        user_au_geste(game_state, player, plan.verbe)
    sorte = SORTE_DU_VERBE.get(plan.verbe)
    point = point_vise(plant, plan) if sorte and resultat != "echec" else None
    if point is not None and eco is not None:
        x, y = point
        ecrire_trace(game_state, eco.tile_id, int(y // PLOT_CM), int(x // PLOT_CM),
                     x, y, sorte)
    return resultat, nombre


def _jouer(game_state: dict, player: str, eco, plant, plan) -> str:
    """Joue le `verbe` du `plan` (tout sauf `recolter`, qui compte ses pièces).
    `plant` = la cultivée en cours ; `plan.cible_obj` = la plante visée pour un geste sur le vivant (deraciner/tailler/broyer/
    recolter_paille). Renvoie "ok" | "tronque" | "echec"."""
    v = plan.verbe
    if v == "arroser":
        r, c = plant.position
        return "ok" if ACT.arroser(game_state, player, eco, r, c) else "echec"

    if v == "pailler":
        r, c = plant.position
        ok = ACT.pailler(game_state, player, eco, r, c, nature=plan.nature)
        return "ok" if ok else "echec"

    if v == "glaner":
        # Canal 1 de ravitaillement (moyens d'agir ③) : ramasse la litière tendre du
        # plot-foyer de `plant` → stock `feuilles`. >0 = de la matière a été glanée.
        r, c = plant.position
        return "ok" if ACT.glaner(game_state, player, eco, r, c) > 0.0 else "echec"

    if v == "broyer":
        # GRADUÉ : crédit de BRF ∝ effort. >0 = du bois a été broyé (ravitaillement).
        return "ok" if ACT.broyer(game_state, player, plan.cible_obj, eco) > 0.0 else "echec"

    if v == "recolter_paille":
        return "ok" if ACT.recolter_paille(game_state, player, plan.cible_obj, eco) > 0.0 else "echec"

    if v == "grelinette":
        r, c = plant.position
        return "ok" if ACT.grelinette(game_state, player, eco, r, c) else "echec"

    if v == "deraciner":
        return "ok" if ACT.deraciner(game_state, player, plan.cible_obj, eco) else "echec"

    if v == "tailler":
        # Écimage de l'apex meneur du voisin ombrageant (réponse ÉMERGENTE, philo #2).
        return "ok" if ACT.tailler(game_state, player, plan.cible_obj, eco, cible="apex") else "echec"

    # --- Gestes CRÉATIFS (③) : faire ADVENIR la cible (planification.py). `plant`
    # est None (aucune cultivée en cours) ; la charge vit dans `plan.cible_obj`
    # (CibleCreative espece/tile/r/c). Mêmes fonctions que le joueur (philo #2) : elles
    # dépensent la Vigueur en interne et REFUSENT si le solde ne couvre pas → "echec".
    if v == "planter":
        cr = plan.cible_obj
        return "ok" if ACT.planter(game_state, player, cr.tile, eco,
                                   cr.espece, cr.r, cr.c) else "echec"

    if v == "favoriser_auxiliaire":
        # Habitat auxiliaire posé « au plus tôt » (C4) : rondelle persistante sur la tuile.
        return "ok" if ACT.favoriser_auxiliaire(game_state, player, plan.cible_obj.tile) else "echec"

    if v == "repiquer":
        # Repiquage différé (départ du jardin ⑤) : pot → pleine terre au plot choisi
        # (`CibleRepiquage`, repiquage.py). Le geste renvoie la cause du choc, None
        # si refusé (Vigueur, pot vide, plot hors tuile).
        cr = plan.cible_obj
        return "ok" if ACT.repiquer(game_state, player, cr.container, cr.tile,
                                    cr.r, cr.c) else "echec"

    if v == "acheter_magazine":
        # Voie n°2 d'acquisition de graine (magazine, palier 3 famille). Sans lieu :
        # écrit UNIQUEMENT l'état joueur (Vigueur + banque), débite COUT_MAGAZINE.
        return "ok" if acheter_au_magazine(game_state, player, plan.cible_obj.espece) else "echec"

    # Défensif : un verbe non câblé ne doit jamais atteindre cette fonction.
    raise ValueError(f"verbe non câblé : {v!r}")
