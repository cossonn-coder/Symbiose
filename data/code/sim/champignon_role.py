"""
SYMBIOSE — sim/champignon_role.py
Le RÔLE d'un champignon visible, les RACINES d'hôtes et les PLUIES dont dépend sa sortie.
Spec : `docs/narration/semiologie/conception_infobulle_vivant.md` §2 décision 4 (D110 b) ;
quatre réseaux : `docs/champs/sol/conception_reseaux_fongiques.md`, point 8.

Un champignon dit ce que fait LE RÉSEAU qu'il montre (réseaux fongiques ③, DEC-19) :
  - bois     → `b` « décompose le bois mort » ;
  - racines  → `r` « relie les racines » ;
  - humus    → `h` « lie l'humus » ;
  - parasite → `p` « ronge les arbres affaiblis ».
Avant, il disait ce qu'on trouvait sous lui (du bois ? des racines ? sinon l'humus) : un cèpe
posé près d'une branche morte se disait mangeur de bois.
Codes courts = clés de `signes_corpus.CHAMPIGNON_ROLE` (texte côté corpus).

Lectures PURES. Le tick s'en sert pour décider des sorties (`sim/engine/reseaux.py`) : les
racines se relèvent UNE fois pour tout le jardin (`racines_du_jardin`). Les plantes sont lues
par duck-typing ; la météo est recalculée, jamais gardée.
"""
from __future__ import annotations

from fields.ecofields.constants import PLUIE_APPORT
from fields.fongique import REGISTRE_FONGIQUE
from fields.sous_sol import jardin_du_monde, relever, sous_sol_du_monde
from sim.temps_impose import temps_force
from sim.weather import weather_state

ROLES = {"bois": "b", "racines": "r", "humus": "h", "parasite": "p"}


def plots_racines(plants) -> set:
    """Ensemble des plots `(r, c)` exploités par les racines d'au moins une plante
    VIVANTE, pour des plantes SANS jardin autour (essai). En jeu : `racines_du_jardin`."""
    plots: set = set()
    for p in plants:
        if p.is_alive:
            plots.update(p.root_plots)
    return plots


def _labels(p) -> list:
    """Labels d'une plante pour la niche des champignons (D111 ③) : sa FAMILLE et son NOM
    d'espèce (les hôtes du registre fongique s'écrivent dans l'un ou l'autre) ; une plante
    affaiblie ajoute aussi ces labels préfixés `"!"` (niche des parasites,
    `fields/fongique.py`)."""
    cls = p.plant_class
    labels = [lab for lab in (getattr(cls, "family", None), cls.name) if lab]
    if p.etat != "sain":
        labels += ["!" + lab for lab in labels]
    return labels


def racines_par_plot(plants) -> dict:
    """Plot `(r, c)` → labels des racines VIVANTES qui l'exploitent, pour des plantes SANS
    jardin autour (essai, plantes factices). En jeu : `racines_du_jardin`."""
    out: dict = {}
    for p in plants:
        if p.is_alive:
            for plot in p.root_plots:
                out.setdefault(plot, set()).update(_labels(p))
    return out


def racines_du_jardin(game_state: dict) -> dict:
    """Tuile → {plot → labels des racines vivantes qui l'exploitent}, celles des tuiles
    voisines comprises. Un seul relevé pour tout le jardin : à partager entre tuiles."""
    releve = relever(jardin_du_monde(game_state), _labels)
    fenetres = sous_sol_du_monde(game_state).fenetres
    return {tile.tile_id: {plot: {lab for labels, _ in releve[numero] for lab in labels}
                           for plot, numero in fen.parcelles() if numero in releve}
            for tile, fen in zip(game_state["tiles"], fenetres)}


def role_carpophore(espece: str) -> str:
    """Code du rôle du réseau que montre l'espèce (clé de `REGISTRE_FONGIQUE`)."""
    return ROLES[REGISTRE_FONGIQUE[espece].reseau]


# Pluie qui fait sortir les carpophores (SOL QUI RESPIRE ③, D111) : un épisode dont
# l'apport d'eau du moteur (`PLUIE_APPORT`, même table que l'hydrologie) est une
# VRAIE pluie (Pluie prolongée 0,14, Orage 0,10) — pas la bruine d'une tempête.
PLUIE_FRUCTIFIANTE = 0.05


def semaine_pluvieuse(gs, semaine: int) -> bool:
    """La semaine `semaine` a-t-elle été une VRAIE pluie (pluie ordinaire D111 ou
    aléa `Pluie prolongée`/`Orage`) ? Même prédicat que la sortie des champignons, sorti
    ici pour être partagé (FENÊTRE MÉTÉO ③ : le palier 1 `météo` se mérite en observant
    la pluie). Météo PURE recalculée → golden NEUTRE. Semaine < 1 → non."""
    if semaine < 1:
        return False
    ev = weather_state(gs["seed"], semaine, temps_force(gs, semaine))[0]
    return PLUIE_APPORT.get(ev.kind, 0.0) >= PLUIE_FRUCTIFIANTE
