"""
SYMBIOSE — fields/ecofields/sol.py
Responsabilité : la mémoire et la santé du SOL — banque de graines, mémoire du
sol double-temps (annuelle + décennale), vitalité (grandeur dérivée) et
probabilité de maladie (réponse logistique au microbiome).

Mixin de comportement de `EcoFields` (scission refactor 2026-06-30, container
déjà dense). Aucun état propre : opère sur `self`. Comportement bit-identique
à l'ancien `container.py`.
"""

from __future__ import annotations
import math

from fields.sous_sol import releve_de
from fields.seedbank import SEED_OM_FACILITATION_REF
from .constants import *          # SOIL_SIGNATURE, SOIL_*_RATE, VIT_W_*…


class _OmIndexField:
    """Vue LECTURE SEULE de l'indice de matière organique par plot, exposant la
    même interface `at_plot(r, c)` qu'un `GridField` — pour que la banque-sol
    (`tick_disturbance_enrichment` / `tick_late_succession_enrichment`) le lise
    comme n'importe quel champ. Calculé une fois à la construction (les deux lecteurs le
    parcourent en entier), dans `data`, comme un `GridField`.

        om_index = clamp((om_active + om_stable) / SEED_OM_FACILITATION_REF, 0, 1)

    Signal de la facilitation écologique (tronçon ②) : la MO réactive bâtie par
    les pionnières, qui amorce les tardifs et bride le pioneer (cf. seedbank.py).
    """
    __slots__ = ("data",)

    def __init__(self, om_active, om_stable):
        self.data = [[min(1.0, max(0.0, (a + b) / SEED_OM_FACILITATION_REF))
                      for a, b in zip(x, y)] for x, y in zip(om_active.data, om_stable.data)]

    def at_plot(self, r: int, c: int) -> float:
        return self.data[r][c]


class SolMixin:
    """Banque de graines, mémoire du sol, vitalité, maladie."""

    # --- Banque de graines ---

    def tick_seed_bank(self, plants: list, seed: int = 0, week: int = 0,
                       ceinture=None, tile_origin: tuple = (0.0, 0.0)) -> None:
        """Mise à jour hebdomadaire de la banque de graines.

        `ceinture`/`tile_origin` (sprint PÉRIPHÉRIE ③, D73) : la matrice qui entoure
        le jardin sème dans les plots de bord (canal d'acquisition #3). ABSENTE →
        l'apport n'est même pas appelé → banque strictement inchangée (golden INTACT)."""
        # Le paillage (③, D69) accélère le vieillissement des graines ENFOUIES sous le
        # mulch → épuisement durable de la banque locale. Champ NUL au repos (golden) →
        # vieillissement inchangé (cf. `SeedBank.tick_aging`).
        self.seed_bank.tick_aging(self.paillage)
        self.seed_bank.tick_species_aging()
        om_index = _OmIndexField(self.om_active, self.om_stable)
        self.seed_bank.tick_disturbance_enrichment(self.disturbance, om_index)
        self.seed_bank.tick_late_succession_enrichment(om_index)
        self.seed_bank.tick_plant_production(plants)
        # Pluie de graines de la périphérie (③) — APRÈS le vieillissement et les
        # enrichissements internes : l'apport de la matrice est un flux du tick, il
        # n'a pas à être immédiatement rogné par le vieillissement de la semaine.
        if ceinture:
            self.seed_bank.tick_apport_peripherie(ceinture, tile_origin)

    # --- Soil memory ---

    def tick_soil_memory(self, plants: list) -> None:
        """
        Mémoire du sol double temps :
          soil_memory_fast : lerp 0.15 — changements annuels (activité biologique)
          soil_memory_deep : lerp 0.02 — changements décennaux (structure, mycorhizes)
          soil_memory      : 0.7*fast + 0.3*deep (mémoire effective)

        Le sol ne peut pas être réinitialisé instantanément.
        """
        # Signature par plot, préparée en UNE passe sur les plantes (FLUIDITÉ AN 2
        # ②) : avant, chaque plot reparcourait toutes les plantes (plots × plantes,
        # ~150 × 650 par tuile).
        signatures = _signatures_par_plot(self, plants)
        for r in range(self.rows):
            for c in range(self.cols):
                micro = min(1.0, self.microbiome.at_plot(r, c) / MICROBE_RHYTHM_REF)
                fert  = min(1.0, self.fertilite_index(r, c) / 3.0)
                om    = min(1.0, (self.om_fresh_at(r, c) +
                                  self.om_active.data[r][c] +
                                  self.om_stable.data[r][c]) / 5.0)

                # Signature des plantes sur ce plot
                sig = max(-0.2, min(0.2, signatures.get((r, c), 0.0)))

                # Cible écologique
                target = (micro * 0.4 + fert * 0.2
                          + om * 0.2 + (0.5 + sig) * 0.2)
                target = max(0.0, min(1.0, target))

                # Mémoire rapide (annuelle)
                fast = self.soil_memory_fast.data[r][c]
                fast += (target - fast) * SOIL_FAST_RATE
                self.soil_memory_fast.set(r, c, fast)

                # Mémoire profonde (décennale)
                deep = self.soil_memory_deep.data[r][c]
                deep += (target - deep) * SOIL_DEEP_RATE
                self.soil_memory_deep.set(r, c, deep)

                # Mémoire effective composite
                effective = fast * 0.7 + deep * 0.3
                self.soil_memory.set(r, c, effective)

    # --- Probabilité de maladie (hybride probabiliste) ---

    def disease_probability(self, r: int, c: int, base_rate: float = 0.3,
                            family=None) -> float:
        """
        Probabilité de propagation maladie — réponse logistique.

        La réponse logistique produit :
          microbiome faible  → presque aucune protection
          microbiome moyen   → phase critique (grande sensibilité)
          microbiome mature  → protection forte et stable

        logistic(x, k=6) = 1 / (1 + exp(-k*(x-0.5)))
        protection = logistic(microbiome_normalisé)
        p = base_rate * (1 + INOC_GAIN·load[family]) * (1 - protection)

        `family` (tronçon ② mémoire d'inoculum, D5) : SI une famille botanique est
        passée, la charge d'inoculum HÔTE-SPÉCIFIQUE persistante du plot amplifie la
        proba de maladie de CETTE famille — replanter la même famille sur une terre
        viciée aggrave la maladie (rotation émergente, philo #2/#6). SANS famille
        (`family=None`, cas du signal SAR `croissance.py`), l'inoculum est IGNORÉ :
        la boucle inoculum→SAR→infection_memory→inoculum est cassée (anti-runaway).
        À INOC_GAIN=0 OU sur un plot vierge (charge=0), formule bit-identique à l'avant-②.
        """
        micro_norm = min(1.0, self.microbiome.at_plot(r, c) / MICROBE_EFFECT_REF)
        protection = 1.0 / (1.0 + math.exp(-6.0 * (micro_norm - 0.5)))
        charge = 0.0 if family is None else self.inoculum.at(r, c, family)
        amplif = 1.0 + INOC_GAIN * charge
        return base_rate * amplif * max(0.02, 1.0 - protection)

    # --- Vitalité (grandeur dérivée, non stockée) ---

    def vitalite(self, r: int, c: int) -> float:
        """
        Vitalité du sol en un plot — grandeur DÉRIVÉE calculée à la demande,
        jamais stockée (décision #2 : le Qi territorial = les champs existants).

        Synthèse lisible de la santé du sol vivant : vie microbienne, réserve de
        fertilité (om_active + fertilite), structure (humus), moins la perturbation.
        Bornée [0, 1]. Préfigure la Vigueur (D11) que plantes et joueur puiseront.
        """
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            return 0.0
        micro     = min(1.0, self.microbiome.data[r][c] / MICROBE_EFFECT_REF)
        active    = min(1.0, self.om_active.data[r][c] / OM_ACTIVE_REF)
        fert      = min(1.0, self.fertilite_index(r, c) / 3.0)
        structure = min(1.0, self.om_stable.data[r][c] / 5.0)
        disturb   = self.disturbance.data[r][c]
        v = (micro     * VIT_W_MICRO +
             active    * VIT_W_ACTIVE +
             fert      * VIT_W_FERT +
             structure * VIT_W_STRUCTURE -
             disturb   * VIT_W_DISTURB)
        return max(0.0, min(1.0, v))

    def vitalite_average(self) -> float:
        n = self.rows * self.cols
        if not n:
            return 0.0
        total = sum(self.vitalite(r, c)
                    for r in range(self.rows) for c in range(self.cols))
        return total / n


def signature_microbiome(plante):
    """Lecture du relevé des racines : ce qu'une plante imprime au microbiome d'un plot
    (signature de sa famille), None si elle n'imprime rien."""
    v = SOIL_SIGNATURE.get(plante.plant_class.family, {}).get("microbiome", 0.0) * 0.5
    return v or None


def _signatures_par_plot(eco, plants: list) -> dict[tuple, float]:
    """Plot → somme des signatures des racines vivantes qui y vont, tuiles voisines
    comprises, chacune à la mesure de sa densité."""
    releve = releve_de(eco, plants, signature_microbiome)
    return {plot: math.fsum(v * densite for v, densite in releve[numero])
            for plot, numero in eco.sous_sol.parcelles() if numero in releve}
