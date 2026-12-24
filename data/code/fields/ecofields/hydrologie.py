"""
SYMBIOSE — fields/ecofields/hydrologie.py
Responsabilité : l'EAU dans la terre d'un `EcoFields`, sa semaine (`tick_hydrology`, point
d'entrée unique du tick, étape 3) et l'air qu'elle laisse aux racines (`eau_et_air`). Deux
calculs, selon ce qu'est cette terre :

  - une TUILE a trois étages : la pluie entre par le haut, l'excès descend et sort par le
    fond (`fields/sous_sol/eau.py`, sprint trois profondeurs ②) ;
  - un POT ou un bac n'en a qu'un, vidé par le drainage de son substrat (ci-dessous,
    calcul d'origine, au bit près).

Mixin de comportement de `EcoFields`. Seul état propre : `en_pot`. Le reste opère sur `self`.
"""

from __future__ import annotations

from fields.sous_sol.eau import capacite_champ, eau_et_air, semaine_tuile
from .constants import *          # BASE_RAIN, EVAP_*, SOIL_RETENTION…
from .nutriments import cec_norm_at   # module la rétention d'épaisseur par la composition (①b)


class HydrologieMixin:
    """Une semaine d'eau dans la terre, et l'air qui y reste."""

    en_pot = False      # terre d'un pot ou d'un bac : marqué par `world.container.make_container`

    def eau_et_air(self, r: int, c: int) -> float:
        """L'eau du haut de la parcelle, telle que la lisent les racines qui manquent d'air
        (seuils `HUM_EXCES` et `HUM_NOYE`). Une TUILE : l'échelle commune à toutes les terres
        (`fields/sous_sol/eau.eau_et_air`). Un POT n'a ni étages ni réserve comptée, son
        substrat s'égoutte à sa façon : son humidité brute."""
        h = self.humidite.at_plot(r, c)
        return h if self.en_pot else eau_et_air(h, capacite_champ(self, r, c))

    def tick_hydrology(self, *, semaine: int = 1, evenement: str = "Beau temps",
                       plots_secs: "frozenset | None" = None,
                       apport_plots: "dict | None" = None,
                       drainage_override: float | None = None,
                       soif: "float | None" = None,
                       vent_partout: "float | None" = None) -> list:
        """Une semaine d'eau. Ce que les racines boivent est à part (étape 8).

        `drainage_override` (pots et bacs) : le drainage du substrat (`world.substrat`),
        qui choisit le calcul des pots ; il ne lit rien des autres paramètres.

        `evenement` (le NOM de l'événement météo) donne la pluie d'une tuile, `soif` ce que
        l'air de la semaine y boit, en mm sans vent (`sim/soif_air.py`) ; sans elle, la
        moyenne de la `semaine` de l'année (1-52). `plots_secs` : les parcelles sous un toit
        (`Tile.plots_couverts`), où il ne pleut pas. `apport_plots` : l'égout de ce toit,
        `{(r, c): eau}` dans l'unité de `PLUIE_APPORT`. `vent_partout` : le vent qui sèche
        toutes les parcelles à la place de `eco.vent` (option d'`init` `sans_abri`).

        RETOUR `[(r, c, perte), …]` : l'eau qui quitte le haut par le fond. Une tuile n'en
        fait rien ; un conteneur posé la verse dans la tuile sous lui (`world/container.py`).
        Elle est aussi rangée dans `self.drainage_last`, que `tick_decomposition` lit pour
        amplifier le lessivage."""
        if drainage_override is None:
            return semaine_tuile(self, semaine, evenement, plots_secs, apport_plots, soif,
                                 vent_partout)
        return self._semaine_pot(drainage_override)

    def _semaine_pot(self, drainage: float) -> list:
        """L'eau d'un pot : évaporation, pluie de fond, rétention, drainage du substrat.

        Les lignes en commentaire « tuiles » sont ce que les TUILES faisaient ici avant les
        trois étages (jusqu'au 2026-12-24), gardées pour mémoire. Elles recevaient
        `soil_type`, `pluie_event` (`PLUIE_APPORT`), `nebulosite`, `vent_masse_air`,
        `vent_field`, `plots_secs` et `apport_plots`."""
        # tuiles : drainage = DRAINAGE_PAR_SOL.get(soil_type, DRAINAGE)
        # tuiles : relief_pluie = pluie_event > 0.0
        # tuiles : apport = max(0.0, BASE_RAIN + pluie_event)
        apport = BASE_RAIN
        pertes: list = []
        for r in range(self.rows):
            for c in range(self.cols):
                h = self.humidite.data[r][c]
                # 1. Évaporation : multiplicateur de base diminué quand il fait
                # chaud (au-dessus de EVAP_TEMP_REF), borné par EVAP_MIN. Lit la T_sol
                # microclimatique : un pot au soleil surchauffe et s'assèche.
                temp = self.temperature_sol.data[r][c]
                evap = EVAPORATION - EVAP_TEMP_COEF * max(0.0, temp - EVAP_TEMP_REF)
                # tuiles, ciel clair : evap -= EVAP_RAD_COEF * (1.0 - nebulosite)
                # tuiles, vent : vloc = (vent_field.data[r][c] if vent_field is not None
                # tuiles :               else vent_masse_air)
                # tuiles : evap -= EVAP_WIND_COEF * vloc
                # COUVERTURE et PAILLAGE rapprochent le multiplicateur de 1 (rétention
                # pure) : l'eau reste piégée dessous. La nature du paillis compte (la
                # paille retient plus que le BRF).
                cov = self.couverture_sol.data[r][c]
                evap += (1.0 - evap) * COUVERTURE_EVAP_FRAC * cov
                mulch = self.paillage.data[r][c]
                humidite_w = self.nature_at(r, c)["humidite_w"] if mulch > 0.0 else 1.0
                evap += (1.0 - evap) * PAILLAGE_EVAP_FRAC * mulch * humidite_w
                if evap < EVAP_MIN:
                    evap = EVAP_MIN
                h *= evap
                # 2. Pluie de fond, infiltrée selon la structure.
                # tuiles, l'averse court vers les creux :
                # tuiles : if relief_pluie:
                # tuiles :     topo = (self.altitude.at_plot(r, c) - ALT_BASE) / ALT_AMPLITUDE
                # tuiles :     apport = max(0.0, BASE_RAIN
                # tuiles :                  + pluie_event * (1.0 - RELIEF_APPORT_COEF * topo))
                # tuiles : pluie = 0.0 if plots_secs and (r, c) in plots_secs else apport
                # tuiles : if apport_plots:
                # tuiles :     pluie += apport_plots.get((r, c), 0.0)
                h += apport * self.structure_sol.at_plot(r, c)
                # 3. Rétention par la mémoire du sol, puis par l'épaisseur (nulle dans un
                # pot tant que rien ne la fait pousser), modulée par la composition.
                h += self.soil_memory.at_plot(r, c) * SOIL_RETENTION
                ep_n = min(1.0, self.epaisseur_sol.at_plot(r, c) / EPAISSEUR_NORM_REF)
                om_n = min(1.0, self.om_stable.at_plot(r, c) / 5.0)
                h += ep_n * EPAISSEUR_RETENTION * cec_norm_at("terre", om_n)
                # 4. Drainage du substrat ; la perte est rendue et rangée.
                perte = h * (1.0 - drainage)
                pertes.append((r, c, perte))
                self.drainage_last.set(r, c, perte)
                h *= drainage
                # 5. Ce qui dépasse les pores part en lame de surface.
                if h > HUM_CAP:
                    self.eau_surface.add(r, c, h - HUM_CAP)
                    h = HUM_CAP
                self.humidite.set(r, c, h)
        return pertes
