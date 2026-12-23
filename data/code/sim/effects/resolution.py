"""
SYMBIOSE — sim/effects/resolution.py
Pipeline de résolution des effets : `resolve` (un effet déclaratif → mutations),
les callbacks complexes enregistrés (`basil_companion_check`), `apply_mutations`
(mutations → effet réel sur tuiles/champs + log) et `resolve_plant_turn` (tous
les effets d'une plante pour un trigger).

Les apports à la terre (`InjectField`) d'un tour de plante ne sont PAS écrits ici :
`resolve_plant_turn` les rend, et le tick les écrit quand toutes les tuiles ont calculé
les leurs (`sim/engine/apports.py`), car une racine dépose aussi chez la voisine.

Philosophie : jamais bonus/malus directs sur les plantes — flux → contrainte
écologique → réponse émergente. Déterminisme (philo #3) : les tirages discrets
passent par `_hash_noise(seed, week·K, r, c)`, jamais de RNG live (canaux
week·19 / week·23 / week·29). Identique à l'ancien effects.py.
"""

from __future__ import annotations

from plants import PlantInstance, EFFECT_REGISTRY, register_effect
from world import Tile
from fields import _hash_noise, VITALITE_STEP
from fields.sous_sol import racines_de, recoit, teneur
from .mutations import (AddRondelle, RemoveRondelle, ReduceHealth, PerteTissus, Oidium, AddScore,
                        InjectField, PropagateDisease, Notification, Mutation)

# Sémiologie ② (docs/narration/semiologie/conception_semiologie_foliaire.md §2.5) — gain de marque foliaire :
# convertit le coup de santé d'un ReduceHealth à cause typée en intensité [0,1]
# cumulable. Couplé à SYMPTOM_DECAY (croissance.py) : à GAIN 0.5 / DECAY 0.8, un
# coup unique laisse une marque ~0.5, de demi-vie ~3 semaines (0.8³≈0.5) → la
# plante soignée s'éclaircit nettement en ~3-4 semaines, purge sous epsilon ensuite.
SYMPTOM_MARK_GAIN = 0.5

# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def _get_tile(game_state, tile_id):
    return next((t for t in game_state["tiles"] if t.tile_id == tile_id), None)

def _get_eco(game_state, tile_id):
    return game_state.get("eco", {}).get(tile_id)

def _alive_in_radius(tile, plant, radius):
    nearby = set(tile.plots_within_radius(*plant.position, radius))
    return [p for p in tile.plants
            if p is not plant and p.is_alive
            and (p.position in nearby or any(fp in nearby for fp in p.foliar_plots))]

def _clamp_rondelle(tile, variable, delta, max_val=3):
    current = tile.get_rondelle_count(variable)
    if delta > 0: return min(delta, max_val - current)
    return max(delta, -current)

# ---------------------------------------------------------------------------
# RÉSOLUTION PRINCIPALE
# ---------------------------------------------------------------------------

def resolve(effect: dict, plant: PlantInstance, tile: Tile,
            game_state: dict, trigger: str) -> list[Mutation]:
    mutations = []
    effect_type = effect.get("type", "")

    # Filtre temporel
    if effect_type == "permanent":
        if trigger != "weekly": return []
        if effect.get("trigger", "weekly") != "weekly": return []
    elif effect_type != trigger:
        return []

    # Callback complexe prioritaire
    stage_idx = plant.current_stage
    callback_name = (effect.get("callback") or
                     (plant.plant_class.growth_stages[stage_idx].callback
                      if stage_idx < len(plant.plant_class.growth_stages) else None))
    if callback_name and callback_name in EFFECT_REGISTRY:
        return EFFECT_REGISTRY[callback_name](effect, plant, tile, game_state)

    action = effect.get("action", "")
    eco = _get_eco(game_state, tile.tile_id)
    r, c = plant.position
    seed = game_state.get("seed", 42)
    week = game_state.get("week", 0)

    # --- inject_field : flux écologique direct ---
    if action == "inject_field":
        variable = effect["variable"]
        amount   = effect.get("amount", 0.0)
        cible    = effect.get("cible", "local")
        # Caractère génétique qui module le flux (D139 caractères vivants ④) : clé
        # `gene` de l'effet (`fixation_azote` des fixatrices) ; toute émission du
        # champ `allelopathie` lit le gène `allelopathie`. La quantité émise est
        # celle de CETTE plante, pas de l'espèce moyenne.
        gene = effect.get("gene") or ("allelopathie" if variable == "allelopathie"
                                      else None)
        if gene is not None:
            amount *= plant.gene(gene)
        if cible == "local" and eco:
            # Enrichissement spatial (chantier B) : réparti sur les racines, pas sur
            # le seul plot central, plus dense au pied (sous-sol commun ③). Les poids
            # font 1 : la quantité totale n'est pas dupliquée. Une racine sous l'allée
            # ou chez la voisine y dépose sa part ; sans champ pour la recevoir (vie du
            # sol, allélopathie, pH sous une allée), cette part est perdue.
            # Clé optionnelle `sature_a` (D126 ①) : le flux décroît linéairement avec
            # le champ qu'il nourrit, plein à 0, nul à `sature_a`. C'est le frein de
            # nodulation d'une légumineuse sur sol déjà riche. Sans la clé, flux constant.
            sature_a = effect.get("sature_a")
            racines = racines_de(plant, eco)
            sol = eco.sous_sol.sous_sol
            for cellule, poids in racines:
                if not recoit(sol, cellule, variable):
                    continue
                part = amount * poids
                if sature_a is not None:
                    part *= max(0.0, 1.0 - teneur(sol, cellule, variable) / sature_a)
                    if part <= 0.0:
                        continue
                chez, rr, cc = sol.adresse(cellule)
                nom = (tile.tile_id if chez is eco
                       else None if chez is None else chez.tile_id)
                mutations.append(InjectField(nom, variable, part, rr, cc,
                                             source=f"{plant.name}"))
        elif cible == "global" and eco:
            mutations.append(InjectField(tile.tile_id, variable, amount,
                                         source=f"{plant.name}"))

    # --- add_rondelle : discret probabiliste ---
    elif action == "add_rondelle":
        variable = effect["variable"]
        amount   = effect.get("amount", 1)
        max_val  = effect.get("max", 3)
        # Probabilité modulée par champ si disponible
        proba = effect.get("probability", 1.0)
        if eco and variable == "pollinisateur":
            # Les pollinisateurs sont attirés par la lumière locale
            light = eco.lumiere.at_plot(r, c)
            proba *= (0.5 + light * 0.5)
        if _hash_noise(seed, week * 19, r, c) <= proba:
            real = _clamp_rondelle(tile, variable, amount, max_val)
            if real > 0:
                mutations.append(AddRondelle(tile.tile_id, variable, real,
                                             source=plant.name))

    # --- reduce_rondelle ---
    elif action == "reduce_rondelle":
        variable = effect["variable"]
        amount   = effect.get("amount", 1)
        real = _clamp_rondelle(tile, variable, -amount)
        if real < 0:
            mutations.append(RemoveRondelle(tile.tile_id, variable, -real,
                                            source=plant.name))

    # --- reduce_health : probabiliste via microbiome ---
    elif action == "reduce_health":
        condition = effect.get("condition")
        if condition:
            cond_var = condition.get("rondelle")
            if tile.get_rondelle_count(cond_var) < condition.get("min", 1):
                return []
        amount = effect.get("amount", 1)
        # Probabilité de dégât réduite par microbiome local
        base_p = effect.get("probability", 0.8)
        if eco:
            # `family` (inoculum ②) : le mildiou-rondelle (Solanacées) est aggravé par
            # l'inoculum persistant de la MÊME famille (terre viciée). Plot vierge /
            # INOC_GAIN=0 → amplif neutre (golden-safe).
            p = eco.disease_probability(r, c, base_rate=base_p,
                                        family=plant.plant_class.family)
        else:
            p = base_p
        if _hash_noise(seed, week * 23, r, c) <= p:
            # SUPPLANTÉ (stress au bilan ③) — conservé pour mémoire : le coup de santé
            # passait par `erode`, qui DÉTRUISAIT la plante quand le coup dépassait sa
            # vitalité restante. Seul effet d'espèce `reduce_health` à ce jour : le
            # mildiou familial des Solanacées — or le mildiou détruit des FEUILLES, pas
            # le collet : perte de feuillage (÷ constitution, comme `erode`) ; la plante
            # meurt ensuite par le bilan si elle ne peut pas les refaire.
            # mutations.append(ReduceHealth(plant, amount,
            #                               reason=effect.get("description", "")))
            resil = getattr(plant.plant_class, "resilience_base", 1.0)
            mutations.append(PerteTissus(plant, amount * VITALITE_STEP / resil,
                                         reason=effect.get("description", "")))

    # --- score ---
    elif action == "score":
        axis   = effect["axis"]
        amount = effect.get("amount", 1)
        player_id = game_state.get("current_player", "joueur_1")
        mutations.append(AddScore(player_id, axis, amount, source=plant.name))

    # --- adjacency_bonus : devient injection microbiome ---
    elif action == "adjacency_bonus":
        bonus  = effect.get("bonus", "")
        radius = effect.get("radius", 1)
        if bonus == "reduce_maladie_rondelle" and eco:
            # Lamiaceae : booste le microbiome local plutôt que supprimer maladie directement
            micro_boost = effect.get("amount", 1) * 0.15
            mutations.append(InjectField(tile.tile_id, "microbiome",
                                         micro_boost, r, c,
                                         source=f"{plant.name}/aromatique"))
            nearby = _alive_in_radius(tile, plant, radius)
            if nearby:
                mutations.append(Notification(
                    message=(f"{plant.name} enrichit le microbiome local "
                             f"(protection {len(nearby)} voisine(s))."),
                    severity="info", plant=plant))

    return mutations

# ---------------------------------------------------------------------------
# CALLBACKS COMPLEXES
# ---------------------------------------------------------------------------

@register_effect("basil_companion_check")
def basil_companion_check(effect, plant, tile, game_state):
    """
    Basilic : boost microbiome ciblé sur les Solanacées voisines.
    Le microbiome élevé réduit probabilistiquement la maladie — pas d'annulation directe.
    """
    mutations = []
    eco = _get_eco(game_state, tile.tile_id)
    radius  = effect.get("radius", 2)
    nearby  = _alive_in_radius(tile, plant, radius)
    solanacees = [p for p in nearby if p.plant_class.family == "Solanaceae"]

    if not solanacees:
        return []

    # Boost microbiome proportionnel au nombre de solanacées protégées
    boost = min(len(solanacees) * 0.12, 0.35)
    r, c = plant.position
    if eco:
        mutations.append(InjectField(tile.tile_id, "microbiome",
                                     boost, r, c,
                                     source="basilic/compagnonnage"))
        # Diffusion légère vers les solanacées voisines
        for sol in solanacees:
            sr, sc = sol.position
            mutations.append(InjectField(tile.tile_id, "microbiome",
                                         boost * 0.4, sr, sc,
                                         source="basilic→solanacée"))

    noms = ", ".join(p.name for p in solanacees)
    mutations.append(Notification(
        message=f"Basilic → microbiome +{boost:.2f} (protège {noms}).",
        severity="info", plant=plant))

    return mutations

# ---------------------------------------------------------------------------
# APPLICATION DES MUTATIONS
# ---------------------------------------------------------------------------

def apply_mutations(mutations: list, game_state: dict) -> list[str]:
    log = []
    for m in mutations:

        if isinstance(m, AddRondelle):
            tile = _get_tile(game_state, m.tile_id)
            if not tile: continue
            added = 0
            for stake in tile.stakes:
                if added >= m.amount: break
                if stake.variable is None or stake.variable == m.variable:
                    if stake.add(m.variable): added += 1
            if added: log.append(f"  ✓ {m}")

        elif isinstance(m, RemoveRondelle):
            tile = _get_tile(game_state, m.tile_id)
            if not tile: continue
            removed = 0
            for stake in reversed(tile.stakes):
                if removed >= m.amount: break
                if stake.variable == m.variable:
                    stake.remove_top(); removed += 1
            if removed: log.append(f"  ✓ {m}")

        elif isinstance(m, ReduceHealth):
            # `m.amount` reste exprimé à l'échelle ENTIÈRE d'antan (1 = un cran) ;
            # on le convertit en érosion de vitalité continue via VITALITE_STEP,
            # puis `erode` le divise par la constitution d'espèce (no-op au ①).
            m.plant.erode(m.amount * VITALITE_STEP)
            # Sémiologie ② : une cause typée (maladie/gel/grêle) laisse une marque
            # foliaire décroissante. `* SYMPTOM_MARK_GAIN` (knob) convertit le coup de
            # santé en intensité [0,1] cumulable, plafonnée. Marque PURE cosmétique :
            # lue par sim.semiologie au snapshot, jamais reboucle sur la santé.
            if m.cause:
                marks = m.plant.symptom_marks
                marks[m.cause] = min(1.0, marks.get(m.cause, 0.0) + m.amount * SYMPTOM_MARK_GAIN)
            status = "meurt" if not m.plant.is_alive else f"vitalité={m.plant.vitalite:.2f}"
            log.append(f"  {'✗' if not m.plant.is_alive else '!'} {m} → {status}")

        elif isinstance(m, PerteTissus):
            # D140 G ③ : tissus mangés (herbivorie par atteinte). Réserves vidées =
            # mort (`vitalite = 0` remet feuillage et réserves à zéro).
            m.plant.feuillage = max(0.0, m.plant.feuillage - m.feuillage)
            m.plant.reserves = max(0.0, m.plant.reserves - m.reserves)
            if m.plant.reserves <= 0.0 or m.destruction:
                m.plant.vitalite = 0.0
            # Stress au bilan ② : un tissu gelé/lésé/échaudé laisse sa marque foliaire,
            # à la même échelle qu'un `ReduceHealth` (1 point = VITALITE_STEP de feuillage).
            if m.cause:
                marks = m.plant.symptom_marks
                marks[m.cause] = min(1.0, marks.get(m.cause, 0.0)
                                     + m.feuillage / VITALITE_STEP * SYMPTOM_MARK_GAIN)
            status = "meurt" if not m.plant.is_alive else f"vitalité={m.plant.vitalite:.2f}"
            log.append(f"  {'✗' if not m.plant.is_alive else '!'} {m} → {status}")

        elif isinstance(m, Oidium):
            # Stress au bilan ③ : feutrage blanc sur les feuilles — rendement baissé
            # (lu par le bilan), aucun tissu retiré, jamais mortel par lui-même.
            m.plant.oidium = min(1.0, m.plant.oidium + m.couverture)
            if m.cause:
                marks = m.plant.symptom_marks
                marks[m.cause] = min(1.0, marks.get(m.cause, 0.0)
                                     + m.couverture / VITALITE_STEP * SYMPTOM_MARK_GAIN)
            log.append(f"  ! {m} → couverture={m.plant.oidium:.2f}")

        elif isinstance(m, AddScore):
            scores = game_state.setdefault("scores", {})
            player = scores.setdefault(m.player_id,
                                       {"recolte": 0, "luxuriance": 0, "biodiversite": 0})
            player[m.axis] = player.get(m.axis, 0) + m.amount
            log.append(f"  ✓ {m}")

        elif isinstance(m, InjectField):
            eco = _get_eco(game_state, m.tile_id)
            if not eco: continue
            # `om_fresh` n'est plus un GridField : les injections d'espèces
            # (paillage / engrais vert, plants/species.py) déposent une parcelle
            # `herbace` (tissu générique en ① ; ② raffinera). Intercepté AVANT
            # get_field, qui renverrait None (le champ n'existe plus).
            if m.variable == "om_fresh":
                if m.row is not None:
                    eco.deposer_litiere(m.row, m.col, "herbace", m.amount)
                else:
                    for r in range(eco.rows):
                        for c in range(eco.cols):
                            eco.deposer_litiere(r, c, "herbace", m.amount)
                log.append(f"  ~ {m}")
                continue
            f = eco.get_field(m.variable)
            if not f: continue
            if m.row is not None:
                f.add(m.row, m.col, m.amount)
            else:
                for r in range(f.rows):
                    for c in range(f.cols):
                        f.add(r, c, m.amount)
            log.append(f"  ~ {m}")

        elif isinstance(m, PropagateDisease):
            eco = _get_eco(game_state, m.source_plant.position[0])
            # Tirage déterministe (philo #3) : hash spatial sur la cible, canal
            # week·29 décorrélé. game_state porte seed/week pendant le tick.
            seed = game_state.get("seed", 42)
            week = game_state.get("week", 0)
            tr, tc = m.target_plant.position
            if _hash_noise(seed, week * 29, tr, tc) <= m.probability:
                m.target_plant.erode(VITALITE_STEP)
                log.append(f"  ✓ {m}")
            else:
                log.append(f"  ○ {m} (bloqué par microbiome)")

        elif isinstance(m, Notification):
            icon = {"info":"ℹ","warning":"⚠","danger":"🔴"}.get(m.severity,"ℹ")
            log.append(f"  {icon} {m.message}")

    return log

# ---------------------------------------------------------------------------
# RÉSOLUTION D'UN TOUR PLANTE
# ---------------------------------------------------------------------------

def resolve_plant_turn(plant, tile, game_state, trigger):
    """Tous les effets d'une plante pour un déclencheur. Rend `(apports, log)`. Les
    `apports` (`InjectField`) restent À ÉCRIRE par l'appelant, une fois que toutes les
    plantes du jardin ont calculé les leurs sur le même sol ; le reste est appliqué."""
    all_effects = plant.plant_class.get_all_effects(plant.plant_class, plant.current_stage)
    all_mutations = []
    for effect in all_effects:
        all_mutations.extend(resolve(effect, plant, tile, game_state, trigger))
    apports = [m for m in all_mutations if isinstance(m, InjectField)]
    log = apply_mutations([m for m in all_mutations if not isinstance(m, InjectField)],
                          game_state)
    return apports, log
