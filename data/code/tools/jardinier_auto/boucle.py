# SYMBIOSE — tools/jardinier_auto/boucle.py
# Le CHEF D'ORCHESTRE : la boucle de décision en cinq étapes (§3), un passage par
# tick de semaine. Invoquée ENTRE deux ticks, côté APPELANT (banc, sim_server) —
# JAMAIS depuis `tick_semaine` (invariant H2) → golden intact par construction.
#
#   1. Percevoir      (perception.percevoir — plante + voisinage)
#   2. Diagnostiquer  (diagnostic.facteur_limitant — loi de Liebig)
#   3. Proposer       (proposition.proposer → Plan jouable OU Impasse §7)
#   4. Prioriser      (part_recoltee, puis tri stable, puis budget de Vigueur)
#   5. Exécuter       (execution.executer) + consigner (trace : gestes ET impasses),
#                     puis tenir la réserve (reserve_auto)
#
# DÉTERMINISME (philo #3, §10) : itération sur des LISTES (engine.tiles, puis
# tile.plants), jamais sur un set ni un dict pour un tri ; tout tri final porte une
# clé de départage TOTALE `(tile_id, plant.y_cm, plant.x_cm)` — pas d'uid sur
# PlantInstance, mais les positions continues sont uniques. Zéro RNG.

from __future__ import annotations

from sim.actions.couts import cout_action
from sim.actions.recolte import devis, disponible, fiche_de
from sim.magazine import COUT_MAGAZINE
from sim import vigueur as V
from sim import eau_arrosoir as EA

from .perception import percevoir
from sim.quatre_feuilles import est_quatre_feuilles
from sim.recolte_fiches import MOISSON, PIED
from .diagnostic import facteur_limitant
from .proposition import proposer
from .impasses import Impasse, GESTE_VERROUILLE, OBJECTIF_INATTEIGNABLE
from .execution import executer, point_vise
from .resume import resumer
from .trace import (consigner, entree, entree_impasse, entree_consequence,
                    entree_geste_coupe, entree_veille)
from .tutelle import especes_posees, zones_cultivees, sous_tutelle
from .planification import avancer_plans, marquer_veille_signalee
from .operateurs import FACTEUR_ADVENIR
from .repiquage import proposer_repiquages
from .reserve_auto import tenir_reserve
from . import comptabilite as CPT
from . import objectifs as OBJ

# Verbes dont la clé de coût diffère du nom (budget) : `recolter_paille` est tarifé
# comme `recolter`. Tous les autres verbes SONT des clés de `COUTS`. `recolter` lui-même n'y
# passe plus : son prix dépend du nombre de pièces (`recolte.devis`, D137).
_COUT_KEY = {"recolter_paille": "recolter"}


def _cle_creatif(cible) -> tuple:
    """Clé de départage canonique d'un geste CRÉATIF (③), homogène avec la clé
    réactive `(tile_id, y_cm, x_cm)` pour un tri stable commun (philo #3). Un
    `planter`/`favoriser_auxiliaire` porte la position de son plot `(tile_id, r, c)` ;
    un `acheter_magazine` n'a PAS de lieu → sentinelle `("~", 0, 0)` (tri en fin, "~"
    au-delà des tile_id réels). Nombres (r,c ou 0) comparables aux `y_cm/x_cm`
    flottants réactifs → aucune erreur de tri."""
    if cible.tile is None:
        return ("~", 0, 0)
    return (cible.tile.tile_id, cible.r or 0, cible.c or 0)


def _oid_pour_espece(actifs: list, espece: str):
    """L'`objectif_id` (actifs déjà trié par id) dont la cible `recolter` est
    `espece`, ou None. Rattache un geste CRÉATIF à l'objectif qu'il fait ADVENIR pour
    la trace ; le COMPTAGE de progression, lui, reste réservé au geste-cible réactif
    `recolter` (③ : planter/acheter n'incrémentent jamais l'objectif)."""
    return next((o.id for o in actifs
                 if o.geste == "recolter" and o.cible == espece), None)


class JardinierAutomate:
    """Un automate déterministe piloté par un `ProfilAutomate`. Sans état narratif
    propre (§12) : ni Vigueur, ni sprite — c'est un « doigt », pas un être vivant.
    Le seul état porté entre ticks est la trace, qui vit dans `game_state`."""

    def __init__(self, profil):
        self.profil = profil
        # Plantes parties avec la récolte du dernier passage : la chronique du pont ne doit
        # pas les compter comme des morts (D137).
        self.cueillies = []

    def _collecter(self, engine, cultivees):
        """Étapes 1→3 : perçoit, diagnostique et propose pour chaque CULTIVÉE (tutelle
        = zones `replante`, §3/Q3). Renvoie `(plans, impasses)` :
          - plans   : `(cle_tri, tile, eco, plant, Plan)` — gestes jouables ;
          - impasses: `(cle_tri, tile_id, Impasse)` — trous de gameplay (§7)."""
        plans, impasses = [], []
        gs = engine.game_state
        posees = especes_posees(gs, gs["current_player"])
        for tile in engine.tiles:
            eco = engine._eco(tile)
            voisins = tile.plants                      # voisinage LOCAL (même tuile)
            for plant in tile.plants:
                if not sous_tutelle(plant, tile.tile_id, cultivees):
                    continue
                percept = percevoir(plant, eco, self.profil, voisins,
                                    tile.tile_id, cultivees, engine.week, posees)
                facteur = facteur_limitant(percept)
                if facteur is None:
                    continue
                prop = proposer(gs, plant, voisins, tile.tile_id, facteur, percept)
                cle = (tile.tile_id, plant.y_cm, plant.x_cm)
                if isinstance(prop, Impasse):
                    impasses.append((cle, tile.tile_id, prop))
                else:
                    plans.append((cle, tile, eco, plant, prop))
        return plans, impasses

    def _appliquer_part_recoltee(self, plans, seed):
        """Slider `part_recoltee` (§4/Q5) : ne garder que `round(part×n)` des récoltes
        (ordre stable) ; le reste TOMBE (fruit non cueilli → faune/décompo). Défaut
        1.0 → tout gardé (comportement ①). N'affecte QUE les gestes `recolter`.
        Un trèfle à quatre feuilles tombe d'abord : sa cueillette est une trouvaille du
        joueur, l'automate ne doit pas l'empocher à sa place."""
        plans = [p for p in plans if not (p[4].verbe == "recolter"
                                          and est_quatre_feuilles(p[3], seed))]
        recoltes = sorted((p for p in plans if p[4].verbe == "recolter"),
                          key=lambda p: p[0])
        garde = self.profil.n_a_recolter(len(recoltes))
        a_retirer = {id(p) for p in recoltes[garde:]}
        return [p for p in plans if id(p) not in a_retirer]

    def _couper_au_budget(self, gs, player, plans):
        """Étape 4bis (mode `paie_vigueur`) : parcourt les plans TRIÉS (priorité déjà
        appliquée) et ne retient que ceux qui tiennent dans le solde de Vigueur, le
        décrémentant au fil de l'eau. Un geste trop cher est REPORTÉ (non exécuté ce
        tick) — un geste moins cher plus loin peut encore passer. En mode LIBRE, non
        appelé : tous les plans passent (le refus interne des gestes fait foi)."""
        solde = V.ensure_player(gs, player)["courante"]
        eau = EA.reste(gs, player)   # doses ; None = illimité (EAU DE L'ARROSOIR ①)
        retenus = []
        for p in plans:
            verbe = p[4].verbe
            # `acheter_magazine` n'est pas un geste `sim.actions` (pas dans `COUTS`) :
            # il débite `COUT_MAGAZINE` via `acheter_au_magazine` (③). Coût pris ICI en
            # amont pour la cohérence budget (survie mieux priorisée passe d'abord).
            if verbe == "acheter_magazine":
                cout = COUT_MAGAZINE
            elif verbe == "recolter":
                # Le prix que le geste demandera, pour ce que le solde permet de cueillir.
                n, cout = devis(gs, player, p[3], disponible(p[3], gs["week"])[0], solde)
                if n == 0:
                    continue
            else:
                cout = cout_action(gs, player, _COUT_KEY.get(verbe, verbe), None)
            # Arrosoir vide à ce point de la file : l'arrosage coûte aussi l'aller au puits.
            a_sec = verbe == "arroser" and eau == 0
            if a_sec:
                cout += EA.COUT_REMPLIR["puits"]
            if cout <= solde:
                retenus.append(p)
                solde -= cout
                if verbe == "arroser" and eau is not None:
                    eau = (EA.CONTENANCE if a_sec else eau) - 1
        return retenus

    def _tuple_creatif(self, engine, plan):
        """Emballe un `Plan` créatif (②) au format des tuples réactifs `(cle, tile,
        eco, plant, Plan)` pour un tri/budget COMMUN. `plant=None` (aucune cultivée en
        cours) ; `tile`/`eco` sont ceux du plot choisi (None pour `acheter_magazine`).
        L'`eco` sert à `planter` (auto-paillage) — lu une fois ici (pas de recalcul)."""
        cible = plan.cible_obj
        tile = cible.tile
        eco = engine._eco(tile) if tile is not None else None
        return (_cle_creatif(cible), tile, eco, None, plan)

    def _executer_creatif(self, gs, player, semaine, eco, plan, actifs) -> None:
        """Exécute un geste CRÉATIF (planter/acheter_magazine/favoriser_auxiliaire) et
        le trace en ligne `geste` (schéma legacy : la position vit dans `cible`). Le
        `objectif_id` RATTACHE le geste à l'objectif qu'il fait advenir (trace), sans
        JAMAIS incrémenter sa progression (réservé au `recolter` réactif, kickoff ③)."""
        cr = plan.cible_obj
        tile_id = cr.tile.tile_id if cr.tile is not None else "-"
        oid = _oid_pour_espece(actifs, cr.espece)
        resultat, _ = executer(gs, player, eco, None, plan)
        consigner(gs, entree(semaine, tile_id, f"{cr.espece}@{tile_id}",
                             plan.facteur, plan.verbe, resultat, oid,
                             point=point_vise(None, plan)))

    def jouer_tick(self, engine) -> None:
        """Un passage complet de la boucle sur l'état courant de `engine`.
        À appeler APRÈS `engine.tick_semaine()`, côté appelant."""
        gs = engine.game_state
        player = gs["current_player"]
        semaine = engine.week
        cultivees = zones_cultivees(gs, player)
        effort_joueur = CPT.effort_note(gs, player)   # rendu en fin de passage (D192)
        # En LIBRE, rien n'est payé : la Vigueur du joueur lui est rendue en fin de passage.
        # Sans cela le solde géant, ramené au plafond par la première récolte puis dépensé,
        # le laissait à 0 presque chaque semaine (Nico, 2027-01-01 ; D81 c).
        vigueur_joueur = V.ensure_player(gs, player)["courante"]

        # Comptabilité ③ — références AVANT gestes (pour diff des conséquences).
        vivantes_avant = CPT.snapshot_vivantes(engine)
        paliers_avant = (CPT.snapshot_paliers(gs, player)
                         if self.profil.credite_maitrise else {})

        # Objectifs actifs (④, §8) : snapshot AVANT gestes → biais de priorisation +
        # comptage. Liste vide (défaut opt-in) ⇒ bonus nul ⇒ comportement ①-③ intact.
        actifs = OBJ.objectifs_actifs(gs)

        plans, impasses = self._collecter(engine, cultivees)
        # Repiquage différé (départ du jardin ⑤) : une règle réactive de plus, sur les
        # plants en POT (hors tuiles) — même gating, même budget, même trace.
        plans += proposer_repiquages(engine)
        plans = self._appliquer_part_recoltee(plans, gs.get("seed", 0))

        # Étage CRÉATIF (③) — le PLANIFICATEUR (②) propose le prochain geste d'ADVENUE
        # par objectif (planter/acheter/favoriser). NO-OP strict sans objectif (actifs
        # vide → `avancer_plans` renvoie ([], []) → golden intact). `avancer_plans`
        # trace déjà ses lignes `plan`/`diagnostic` ; ici on EXÉCUTE + trace `geste`.
        plans_creatifs, veilles = avancer_plans(engine, actifs, self.profil)
        creatifs = [self._tuple_creatif(engine, p) for p in plans_creatifs]

        # Étape 4 — prioriser : priorité DÉCROISSANTE, puis clé de départage totale. Un
        # geste servant un objectif actif reçoit BONUS_OBJECTIF (biais, pas exclusivité :
        # le tri reste stable, les autres soins passent ensuite). Les gestes créatifs
        # portent PRIO_CREATIF (5) SANS bonus (plant=None → objectifs_servis vide) → ils
        # se rangent SOUS les facteurs de survie (10-20) : PRÉEMPTION SURVIE (l'advenir
        # ralentit, jamais au prix du vivant), valable en mode payé ET libre.
        def _prio(p):
            bonus = OBJ.BONUS_OBJECTIF if OBJ.objectifs_servis(actifs, p[4].verbe, p[3]) else 0
            return (-(p[4].priorite + bonus), p[0])
        # Étape 4bis — comptabilité (§4). Mode payé : écarter les gestes RÉACTIFS
        # VERROUILLÉS (→ impasses) AVANT la fusion (les créatifs planter/favoriser sont
        # de BASE, acheter a sa propre porte magazine → pas de gating `gestes_debloques`),
        # puis couper au budget de Vigueur sur la liste TRIÉE commune.
        verrous = []
        if self.profil.paie_vigueur:
            plans, verrous = CPT.separer_verrouilles(gs, player, plans)
        plans = plans + creatifs
        plans.sort(key=_prio)
        coupes = []
        if self.profil.paie_vigueur:
            retenus = self._couper_au_budget(gs, player, plans)
            ids_retenus = {id(p) for p in retenus}
            coupes = [p for p in plans if id(p) not in ids_retenus]
            plans = retenus

        # Étape 5 — exécuter + consigner les gestes. Un geste RÉACTIF servant un objectif
        # porte son `objectif_id` et, s'il RÉUSSIT, incrémente la progression des
        # objectifs qu'il sert (④, §8). Un geste CRÉATIF (advenir) est exécuté à part :
        # il ne compte JAMAIS dans la progression (seul `recolter` le fait).
        self.cueillies = []
        cles_cueillies = set()
        for _cle, tile, eco, plant, plan in plans:
            # Mode libre : solde sans fin AVANT CHAQUE geste. Un geste qui rend de la Vigueur
            # (`tailler`, par `vigueur.gain`) le rabat au plafond du joueur, et les tailles
            # suivantes rataient (D219 c).
            if not self.profil.paie_vigueur:
                CPT.assurer_solde_libre(gs, player)
            if plan.facteur == FACTEUR_ADVENIR:
                self._executer_creatif(gs, player, semaine, eco, plan, actifs)
                continue
            cible = f"{plant.name}@{plant.position}"
            resultat, nombre = executer(gs, player, eco, plant, plan)
            if nombre and fiche_de(plant).organe in (PIED, MOISSON):
                self.cueillies.append(plant)
                cles_cueillies.add(CPT.cle_plante(tile, plant))
            servis = OBJ.objectifs_servis(actifs, plan.verbe, plant)
            oid = servis[0].id if servis else None
            consigner(gs, entree(semaine, tile.tile_id, cible, plan.facteur,
                                 plan.verbe, resultat, oid,
                                 point=point_vise(plant, plan), nombre=nombre))
            if resultat != "echec":
                for o in servis:
                    if OBJ.incrementer(gs, o.id, nombre or 1):
                        consigner(gs, entree_consequence(semaine, "objectif",
                                                         f"{o.id}:accompli"))
        # La RÉSERVE (D137), une fois la cueillette rentrée : un brin cueilli aujourd'hui est
        # gâté la semaine prochaine, il faut le faire sécher dans le même passage. Elle se
        # sert de la Vigueur qui reste ; aucun gating : ces gestes sont de base.
        # 📖 En mode libre, on lui prête le même solde géant qu'aux gestes.
        if self.profil.paie_vigueur:
            tenir_reserve(gs, player, self.profil, semaine)
        else:
            CPT.assurer_solde_libre(gs, player)
            tenir_reserve(gs, player, self.profil, semaine)
        # Gestes CRÉATIFS COUPÉS au budget (mode payé) : la survie, mieux priorisée, a
        # consommé la Vigueur → l'advenir est REPORTÉ. Trace `geste_coupe` (cause budget)
        # pour rendre la préemption visible, ordre stable de la clé de départage.
        for _cle, _tile, _eco, _plant, plan in sorted(
                (p for p in coupes if p[4].facteur == FACTEUR_ADVENIR), key=lambda p: p[0]):
            cr = plan.cible_obj
            zone = (cr.tile.tile_id, cr.r, cr.c) if cr.tile is not None else None
            consigner(gs, entree_geste_coupe(
                semaine, espece=cr.espece, zone=zone,
                objectif_id=_oid_pour_espece(actifs, cr.espece),
                detail={"verbe": plan.verbe, "cause": "budget"}))
        # Veilles (③) : un objectif ACTIF sans geste créatif faisable maintenant attend
        # un DÉCLENCHEUR. On consigne une ligne `veille` UNE fois par chaînon (dédup via
        # `marquer_veille_signalee`) — la re-sonde armée fine est ④.
        for obj_id, chainon, source in veilles:
            if marquer_veille_signalee(gs, obj_id, chainon):
                consigner(gs, entree_veille(semaine, objectif_id=obj_id,
                                            detail={"chainon": chainon, "source": source}))
        # Consigner les IMPASSES (signalement — n'interrompt jamais la boucle, §7),
        # dans l'ordre stable de la clé de départage.
        for _cle, tile_id, imp in sorted(impasses, key=lambda x: x[0]):
            consigner(gs, entree_impasse(semaine, tile_id, imp.cible,
                                         imp.facteur, imp.cause))
        # Impasses de GESTE VERROUILLÉ (mode payé) — même journal, ordre stable.
        for _cle, tile, _eco, plant, plan in sorted(verrous, key=lambda p: p[0]):
            cible = f"{plant.name}@{plant.position}"
            consigner(gs, entree_impasse(semaine, tile.tile_id, cible,
                                         plan.facteur, GESTE_VERROUILLE))
        # Impasse OBJECTIF INATTEIGNABLE (④, §8) : cible absente ET sans moyen de
        # l'obtenir → signalée UNE fois (ordre stable = actifs déjà trié par id).
        for o in actifs:
            if (not OBJ.est_atteignable(gs, o)
                    and OBJ.marquer_inatteignable_signale(gs, o.id)):
                consigner(gs, entree_impasse(semaine, "-", f"{o.cible}#{o.id}",
                                             o.geste, OBJECTIF_INATTEIGNABLE))

        # Étape 6 (③) — consigner les CONSÉQUENCES du tick (§6). Déblocages/paliers
        # seulement si `credite_maitrise` (sinon on ne mute PAS la maîtrise) ; morts
        # toujours (diff des vivantes avant/après les gestes, corrèle un deraciner).
        conseq = []
        if self.profil.credite_maitrise:
            conseq += CPT.consequences_maitrise(gs, player, paliers_avant)
        conseq += CPT.consequences_morts(vivantes_avant, CPT.snapshot_vivantes(engine),
                                         cles_cueillies)
        for type_, detail in conseq:
            consigner(gs, entree_consequence(semaine, type_, detail))
        CPT.rendre_effort(gs, player, effort_joueur)
        if not self.profil.paie_vigueur:
            V.ensure_player(gs, player)["courante"] = vigueur_joueur
        resumer(gs, semaine)   # une fois par an : le journal ne garde que trois ans
