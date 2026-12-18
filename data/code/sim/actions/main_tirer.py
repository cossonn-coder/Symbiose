"""
SYMBIOSE — sim/actions/main_tirer.py
LA MAIN QUI TIRE (sprint GESTES DE MAIN ①, D165 sprint B).
Spec : `docs/joueur/outils/conception_bornes_outils.md` §3.

Avant : `deraciner` était BINAIRE et sans borne — un chêne s'arrachait d'un clic. Désormais
le joueur TIRE avec une force F ∈ [0, 1] (la durée de son clic maintenu, ENTRÉE joueur) et
la CIBLE décide de ce qui cède :
  - une BRANCHE (segment hors collet) → elle résiste ∝ diamètre² × lignification ;
  - le COLLET (ou aucun segment) → on tire la PLANTE : deux maillons tiennent en série,
    l'ANCRAGE (racines × taille × cohésion du sol) et la TIGE (diamètre du collet). Le
    plus FAIBLE des deux cède : ancrage → la plante sort déracinée ; tige → elle casse au
    collet, la racine reste en terre (et rejette si son espèce le peut : émergent, via la
    perte de couronne `sim.souche` et le rejet de souche de la croissance).

📖 Toutes les résistances sont exprimées en FRACTION DE LA FORCE MAX DE LA MAIN : une
résistance ≥ 1 est hors de portée, refusée AVANT toute dépense (code `borne`, le même que
les lames du sprint A). Le sol fait le reste : on désherbe après la pluie (sol humide et
meuble = cohésion basse = le pissenlit sort entier), sur sol sec la tige casse et la racine
repart. Aucune règle affichée (philo #6) : le milieu répond.

Issues (`nom` du bilan) : `indemne` (F trop faible), `plie` (zone faible : seam DOUX, la
plante se déforme sans casser), `arrache` (branche), `deracine` (plante), `casse_collet`.
Coût ∝ F (de FAIBLE à ÉLEVÉ), allégé par la maîtrise comme tout geste (`cout_action`).

Déterminisme (philo #3) : F et la cible sont des entrées ; aucun RNG. Le golden tourne sans
joueur → jamais appelé → golden intact. Philo #2 : la force est une limite PHYSIQUE de la
main, l'effet passe par le seam partagé (`atteindre_segment`) et les effets d'`arracher` /
`deraciner` (`gestes.appliquer_arrachage` / `appliquer_deracinage`), sans duplication.
"""
from __future__ import annotations

from sim.vigueur import spend
from sim.growth import f_lignification, atteindre_segment
from sim.souche import noter_perte_couronne
from .couts import cout_action, _objets_action, COUTS, FAIBLE, ELEVE
from .deblocage import marquer_action
from .gestes import appliquer_arrachage, appliquer_deracinage

# --- BORNES DE LA MAIN (l'« outil » que tout le monde a) -------------------------------
# Pas une entrée de `sim.outils.OUTILS` : la main n'a ni marqueur, ni prix, ni usure, ni
# lieu ; et `sim.outils` importe `sim.actions` (cycle). Le pont ② l'exposera telle quelle.
#   - force_max      : plafond de F (unité de toutes les résistances ci-dessous) ;
#   - lignif_tendre  : au-delà de cette lignification, une pointe n'est plus pinçable ;
#   - rayon_aimant_cm: rayon dans lequel le pincement s'aimante sur un apex tendre.
# Valeurs = PLACEHOLDERS de calibrage F5.
BORNES_MAIN = {"force_max": 1.0, "lignif_tendre": 0.15, "rayon_aimant_cm": 15.0}

# --- Résistances (placeholders F5, en fraction de force_max) ---------------------------
# Branche : R = (d / D_BRANCHE_REF)² × (BOIS_VERT + (1 − BOIS_VERT)·lignification).
# Une branche lignifiée de 1,5 cm cède juste à pleine force ; une pousse verte, à ~30 %.
D_BRANCHE_REF_CM = 1.5
BOIS_VERT = 0.3
# Tige (casse au collet) : même loi sur le diamètre du collet, référence 1 cm.
D_TIGE_REF_CM = 1.0
# Ancrage : (rayon racinaire / RACINE_REF) × (1 + hauteur / HAUTEUR_REF) × cohésion.
RACINE_REF_CM = 100.0
HAUTEUR_REF_CM = 100.0
# Cohésion du sol ∈ ]0, 1] : (1 − K_HUMIDE·humidité/3) × (1 − K_MEUBLE·structure_sol).
# Sec et compact (structure 0) tient (≈1) ; humide et grumeleux lâche (≈0,15).
K_HUMIDE = 0.7
K_MEUBLE = 0.5

# --- Issues ----------------------------------------------------------------------------
# Sous SEUIL_EFFET × R : rien ne bouge. Entre SEUIL_EFFET × R et R : la plante PLIE
# (seam DOUX, intensité ∝ F/R plafonnée sous COUPE_NETTE : jamais de retrait).
SEUIL_EFFET = 0.5
PLIE_MAX = 0.6   # < COUPE_NETTE (0,8) : plier ne doit jamais écimer

# Verbe existant sous lequel chaque issue est consignée (carnet, maîtrise, déblocages).
VERBE_CONSIGNE = {"arrache": "arracher", "casse_collet": "arracher", "deracine": "deraciner"}
MESSAGE = {"indemne": "indemne", "plie": "plié", "arrache": "branche arrachée",
           "deracine": "déraciné", "casse_collet": "cassé au collet"}


def _resistance_bois(diam_cm: float, age_weeks: float, d_ref: float) -> float:
    """Résistance d'une section de bois : ∝ diamètre² × lignification (pousse verte
    plus souple). Pure."""
    lign = BOIS_VERT + (1.0 - BOIS_VERT) * f_lignification(age_weeks)
    return (diam_cm / d_ref) ** 2 * lign


def cohesion_sol(eco, plant) -> float:
    """Cohésion du sol au plot-foyer ∈ ]0, 1] : l'eau et les grumeaux la font lâcher."""
    r, c = plant.plot_foyer
    hum = min(1.0, max(0.0, eco.humidite.at_plot(r, c) / 3.0))
    structure = min(1.0, max(0.0, eco.structure_sol.at_plot(r, c)))
    return (1.0 - K_HUMIDE * hum) * (1.0 - K_MEUBLE * structure)


def ancrage(eco, plant) -> float:
    """Résistance de l'ANCRAGE : étendue racinaire × taille × cohésion du sol."""
    return (plant.root_radius / RACINE_REF_CM) \
        * (1.0 + plant.current_height / HAUTEUR_REF_CM) * cohesion_sol(eco, plant)


def tige(plant) -> float:
    """Résistance de la TIGE au collet (segment 0)."""
    s = plant.segments[0]
    return _resistance_bois(s.thickness_cm, s.age_weeks, D_TIGE_REF_CM)


def resistance(eco, plant, segment_id: int | None) -> tuple[str, float, str]:
    """(cible, R, issue_si_cède) : `branche` (R du segment, issue `arrache`) ou `plante`
    (maillon le plus faible : ancrage → `deracine`, tige → `casse_collet`). Pure."""
    if segment_id is not None and plant.segments[segment_id].parent is not None:
        s = plant.segments[segment_id]
        return "branche", _resistance_bois(s.thickness_cm, s.age_weeks, D_BRANCHE_REF_CM), "arrache"
    a, t = ancrage(eco, plant), tige(plant)
    return ("plante", t, "casse_collet") if t < a else ("plante", a, "deracine")


def issue(force: float, r: float, cede: str) -> str:
    """Ce que la force produit contre la résistance `r`. Pure."""
    if force >= r:
        return cede
    return "plie" if force >= SEUIL_EFFET * r else "indemne"


def tirer(game_state: dict, player: str, plant, eco, *, segment_id: int | None = None,
          force: float) -> dict:
    """Tirer à la main avec la force `force` ∈ [0, 1] (bornée). Renvoie un bilan :
    `{fait, nom, refus, cible, force, resistance, cout, segment, message}` :
      - `refus = "cible"`   : segment hors structure ou plante déjà morte — aucune dépense ;
      - `refus = "borne"`   : R > force_max, hors de portée de la main — AUCUNE dépense ;
      - `refus = "vigueur"` : coût non payé en entier (solde drainé, contrat binaire de
                              `spend`) — rien ne bouge ;
      - `nom` ∈ {indemne, plie, arrache, deracine, casse_collet} quand `fait`.
    Collet / pas de segment → on tire la PLANTE ; sinon la BRANCHE `segment_id`."""
    force = min(max(float(force), 0.0), BORNES_MAIN["force_max"])
    bilan = {"fait": False, "nom": None, "refus": None, "cible": None, "force": force,
             "resistance": None, "cout": 0.0, "segment": segment_id, "message": ""}
    if plant.morte or (segment_id is not None
                       and not 0 <= segment_id < len(plant.segments)):
        bilan.update(refus="cible", message="rien à tirer ici")
        return bilan
    cible, r, cede = resistance(eco, plant, segment_id)
    bilan.update(cible=cible, resistance=r)
    if r > BORNES_MAIN["force_max"]:
        bilan.update(refus="borne", message=f"trop solide pour la main : {plant.name}")
        return bilan
    verbe_cout = "arracher" if cible == "branche" else "deraciner"
    cost = (cout_action(game_state, player, verbe_cout, _objets_action(verbe_cout, plant))
            * (FAIBLE + (ELEVE - FAIBLE) * force) / COUTS[verbe_cout])
    bilan["cout"] = cost
    if spend(game_state, player, cost) < 1.0:
        bilan.update(refus="vigueur", message="Vigueur insuffisante — rien ne cède")
        return bilan
    nom = issue(force, r, cede)
    seg = segment_id if cible == "branche" else 0
    if nom == "plie":
        atteindre_segment(plant, seg, PLIE_MAX * force / r)   # DOUX : auxine ↓, aucun retrait
    elif nom == "arrache":
        appliquer_arrachage(game_state, plant, eco, seg)
    elif nom == "casse_collet":
        noter_perte_couronne(plant, appliquer_arrachage(game_state, plant, eco, 0))
    elif nom == "deracine":
        appliquer_deracinage(plant, eco)
    if nom in VERBE_CONSIGNE:
        marquer_action(game_state, player, VERBE_CONSIGNE[nom])
    bilan.update(fait=True, nom=nom, message=f"{MESSAGE[nom]} : {plant.name}")
    return bilan
