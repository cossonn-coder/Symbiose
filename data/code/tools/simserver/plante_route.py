"""
SYMBIOSE — tools/simserver/plante_route.py
Routage des gestes sur une PLANTE VIVANTE désignée par position continue
(x_cm/y_cm) — extrait du routeur `actions.py` pour le garder court (un fichier =
une responsabilité). Huit verbes, tous résolus sur la même plante-cible :

  - `manger` (organe/fruit ciblé, gain Vigueur ∝ maturité, D19),
  - `recolter` / `deraciner` (récolte, arrachage racinaire),
  - `couper` (LE geste de lame : segment désigné, borné et nommé par le moteur,
    LAMES BORNÉES ②, route dans `lames_pont`),
  - `pincer` / `arracher` (gestes MANUELS de BASE, acquisition des moyens d'agir ① :
    `pincer` DOUX auxine↓, `arracher` NET à la main + `erode()` vitalité) — depuis
    0.6.40 `pincer` est AIMANTÉ (GESTES DE MAIN ②, route dans `main_pont`) ;
  - `tirer` (LA MAIN qui tire, force F = durée du clic, GESTES DE MAIN ②) : la cible
    décide (branche arrachée / plante déracinée / cassée au collet). `arracher` et
    `deraciner` restent routés (bancs, automate) mais quittent la palette.
  - `tailler` (coupe nette au segment près, tranche 5) — depuis 0.6.39 façade
    INTERNE (bancs, compat), retirée des choix joueur.

Validation des désignations ICI (refus → ne coûte rien) ; les façades `sim/actions`
font foi (validité, coût maîtrise × urgence, effet, plafonds). `plant_at` est le
résolveur de plante VIVANTE par position (le `CiblesMixin._plant_at` du serveur),
passé par l'appelant. `bilan(applied, cost, gain, message)` → dict est la fabrique
de réponse JSON commune à tous les gestes.
"""
from __future__ import annotations

from sim import actions as A      # façades des 7 gestes sur plante (foi métier)
from sim import quetes as Q       # hook de comptage des quêtes joueur (D79 ①)
from .champignon_route import route_carpophore   # `manger` un carpophore (sol qui respire ⑥)
from .lames_pont import route_couper   # `couper` borné et nommé (LAMES BORNÉES ②)
from .main_pont import route_tirer, route_pincer   # la MAIN (GESTES DE MAIN ②, 0.6.40)
from .mots import repas_en_mots   # gain dit en ressenti, pas en chiffre (0.6.14)

VERBES = ("manger", "recolter", "deraciner", "tailler", "couper",
          "pincer", "arracher", "tirer")


def route_plante(gs: dict, player: str, verb: str,
                 target: dict, params: dict, bilan, plant_at):
    """Aiguille un geste sur plante. Résout la tuile + la plante, délègue aux façades."""
    # `manger` un CARPOPHORE (sol qui respire ⑥, 0.5.54) : aiguillé sur la FORME du
    # target (`carpophore: [r, c, slot]`), la famille de cible reste « plante ».
    if verb == "manger" and "carpophore" in target:
        return route_carpophore(gs, player, target, bilan)
    tiles = {t.tile_id: t for t in gs["tiles"]}
    tile = tiles.get(target.get("tile"))
    if tile is None:
        return bilan(False, 0.0, 0.0,
                     f"tuile introuvable : {target.get('tile')!r}")
    eco = gs["eco"][tile.tile_id]
    plant = plant_at(tile, target.get("x_cm"), target.get("y_cm"))
    if plant is None:
        return bilan(False, 0.0, 0.0,
                     "aucune plante vivante à cette position")
    # Hook QUÊTES (D79 ①) : on ENROBE `bilan` pour notifier le système de quêtes
    # APRÈS un geste RÉUSSI (applied truthy). Rebind LOCAL du nom → toutes les
    # branches ci-dessous appellent la version enrobée SANS changer une ligne (les
    # deux retours d'échec au-dessus ont déjà utilisé le `bilan` brut, avant que
    # `plant` existe). `notifier_geste` est un no-op strict tant qu'aucune quête
    # n'est active (opt-in) → golden intact. Le verbe transmis est le verbe JOUEUR
    # (ex. `couper`), même quand la façade retombe sur `tailler` en interne.
    _bilan_brut = bilan

    def bilan(applied, cost, gain, message):
        if applied:
            Q.notifier_geste(gs, player, verb, plant)
        return _bilan_brut(applied, cost, gain, message)
    # LA MAIN (GESTES DE MAIN ②, 0.6.40) : `tirer` (force) et `pincer` (aimanté) ont
    # un coût RÉEL rendu par la façade (∝ F pour tirer, absent de `COUTS`) → routés
    # AVANT le coût nominal. Désignation, force et codes de refus dans `main_pont`.
    if verb == "tirer":
        return route_tirer(gs, player, plant, eco, target, params, bilan)
    if verb == "pincer":
        return route_pincer(gs, player, plant, eco, target, bilan)
    # Coût nominal AVANT le geste (cout_action est une lecture pure —
    # le geste recalcule le même en interne) : pour l'affichage HUD.
    cost = A.cout_action(gs, player, verb, A._objets_action(verb, plant))
    if verb == "manger":
        # Fruit ciblé (③, D19) : index dans plant.fruits du snapshot.
        # Validé AVANT la façade — un index invalide ne mange rien (et,
        # côté actions, retombe sur le mode générique). NB : bool < int.
        fidx = target.get("fruit")
        if fidx is not None:
            if not isinstance(fidx, int) or isinstance(fidx, bool):
                return bilan(False, 0.0, 0.0,
                             f"fruit non entier : {fidx!r}")
            if not 0 <= fidx < len(plant.fruits):
                return bilan(False, 0.0, 0.0,
                             f"fruit hors structure : {fidx} "
                             f"(la plante porte {len(plant.fruits)} fruits)")
        g = A.manger(gs, player, plant, eco, fruit_index=fidx)
        # Gain DANS le message (retour F5 Nico : « rien ne se passe » = organe
        # immature, gain ≈ 0 — qu'on le LISE), dit en mots depuis 0.6.14.
        cible = "un fruit" if fidx is not None else plant.name
        return bilan(True, 0.0, g, f"mangé : {cible} — {repas_en_mots(gs, player, g)}")
    if verb == "recolter":
        deja = plant.quatre_feuilles_cueilli
        ratio = A.recolter(gs, player, plant, eco)
        msg = ("récolté : " + plant.name if ratio >= 1.0
               else f"récolte partielle, le bras manque de force : {plant.name}")
        # Quatre feuilles (TRÈFLE DOMINANT ③) : le retour du geste, seul signe à la cueillette.
        if plant.quatre_feuilles_cueilli and not deja:
            msg = "un trèfle à quatre feuilles !"
        return bilan(ratio > 0.0, cost, 0.0, msg)
    if verb == "deraciner":
        ok = A.deraciner(gs, player, plant, eco)
        return bilan(ok, cost, 0.0,
                     "déraciné : " + plant.name if ok
                     else "Vigueur insuffisante — rien déraciné")
    # couper (LAMES BORNÉES ②, 0.6.39) : LE geste de lame du joueur. Segment désigné
    # à la souris (sinon apex) ; la façade ① borne, facture le travail et NOMME le
    # résultat. Route + codes de refus dans `lames_pont` (garde ce routeur court).
    if verb == "couper":
        return route_couper(gs, player, plant, eco, target, params, bilan)

    # Geste MANUEL de BASE (acquisition des moyens d'agir ①) : `arracher` (NET à
    # la main — écime + litière `bois` + `erode()` la vitalité, le différenciateur
    # main/outil). Même désignation que `tailler` (cible apex/branche + segment
    # cliqué validé en amont), coût ELEVE via la façade. Route INTERNE depuis 0.6.40
    # (le joueur `tire`) ; `pincer` est routé plus haut (aimanté).
    if verb == "arracher":
        cible = params.get("cible", "apex")
        if cible not in ("apex", "branche"):
            return bilan(False, 0.0, 0.0,
                         f"cible inconnue : {cible!r}")
        seg = target.get("segment")
        if seg is not None:
            if not isinstance(seg, int) or isinstance(seg, bool):
                return bilan(False, 0.0, 0.0, f"segment non entier : {seg!r}")
            if not 0 <= seg < len(plant.segments):
                return bilan(False, 0.0, 0.0,
                             f"segment hors structure : {seg} "
                             f"(plante à {len(plant.segments)} segments)")
            if plant.segments[seg].parent is None:
                return bilan(False, 0.0, 0.0,
                             "le collet est protégé — rien à retirer ici")
        cost = A.cout_action(gs, player, verb, A._objets_action(verb, plant))
        ok = A.arracher(gs, player, plant, eco, cible=cible, segment_id=seg)
        return bilan(ok, cost, 0.0, f"branche arrachée à la main : {plant.name}" if ok
                     else "Vigueur insuffisante — rien arraché")

    # tailler
    cible = params.get("cible", "apex")
    if cible not in ("apex", "branche"):
        return bilan(False, 0.0, 0.0,
                     f"cible de taille inconnue : {cible!r}")
    # Segment explicite (tranche 5, la branche cliquée) : validé AVANT
    # la façade — un refus de désignation ne draine pas la Vigueur.
    # NB : bool est un sous-type d'int en Python → exclu explicitement.
    seg = target.get("segment")
    if seg is not None:
        if not isinstance(seg, int) or isinstance(seg, bool):
            return bilan(False, 0.0, 0.0,
                         f"segment non entier : {seg!r}")
        if not 0 <= seg < len(plant.segments):
            return bilan(False, 0.0, 0.0,
                         f"segment hors structure : {seg} "
                         f"(plante à {len(plant.segments)} segments)")
        if plant.segments[seg].parent is None:
            return bilan(False, 0.0, 0.0,
                         "le collet est protégé — rien à couper ici")
    # Outils incarnés ③ (0.6.32) : `params.garder_bois` → fagot à l'appentis.
    ok = A.tailler(gs, player, plant, eco, cible=cible, segment_id=seg,
                   garder_bois=bool(params.get("garder_bois", False)))
    quoi = "la branche visée" if seg is not None else cible
    return bilan(ok, cost, 0.0,
                 f"taillé ({quoi}) : {plant.name}" if ok
                 else "Vigueur insuffisante — rien taillé")
