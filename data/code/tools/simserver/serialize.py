"""
SYMBIOSE — tools/simserver/serialize.py
Sérialisation lecture-seule du moteur vers JSON : `_world_static` (partie figée,
renvoyée au init) et `_snapshot` (état hebdo). Mixin de `SimServer` (Sprint
refactor global, SS⑤). Aucune écriture dans le moteur : on LIT l'état et on le
met en forme — c'est ce qui garantit que le golden reste intact.
"""
from __future__ import annotations

from sim.engine import saison_de
from .perf import perf_block   # banc d'observation perf (④) : RSS + assemblage
from sim import vigueur as V      # état Vigueur joueur (ensure/spend/gain, D11)
# Météo PURE (sprint thermique ⑧) : helper consolidé partagé avec l'engine
# (boucle.py étape 1) + signes diégétiques + cas calme. Recalculés ici car le
# snapshot LIT l'état sans accès aux locaux du tick — fonctions pures, golden NEUTRE.
from sim.weather import weather_state, weather_signs, CALME, T_MOY
# Ciel de la semaine (effondrement météo ②) : agrégat PUR read-only du ciel
# lisible (état courant + signes en avance + convergence du composé). Le pont
# le SÉRIALISE tel quel (④) — la couche d'affichage (encart Godot) rend, ne
# calcule rien. Zéro RNG, aucun champ de sim touché → golden NEUTRE.
from sim.ciel import ciel_semaine
from sim.temps_impose import annonce, temps_force   # option d'init `temps_impose` (0.6.52)
# Palier de maîtrise « météo/climat » (D12) : c'est le MASQUE DE NOMMAGE de
# l'encart (§4.2). Le pont le lit côté serveur et le passe à `ciel_semaine`
# → le nom du composé n'est joint que si le palier suffit. Lecture pure d'un
# état joueur (opt-in) → golden NEUTRE (le golden tourne hors serveur).
from sim import maitrise as M
# Échantillonneur de vie macro (tranche 6·B) : fonction PURE et déterministe
# densité → entités (fields/population.py §3). L'échantillonnage se fait CÔTÉ
# SERVEUR — la vue n'a pas besoin de _hash_noise (kickoff t6 §4).
from fields.population import peindre_presence
from .champignon_route import carpophores_compacts   # format compact (D112 ② : partagé avec le debug)
from .vision_cmds import bloc_vision, bloc_voix   # vision du jardinier (sol qui respire ⑥)
from .fenetre_meteo_pont import bloc_instruments   # fenêtre météo ③ (0.6.28)
from sim.outils import OUTIL_DU_GESTE             # outils incarnés ① (0.6.30)
from .lames_pont import BLOC_LAMES   # LAMES BORNÉES ② (0.6.39)
from .main_pont import BLOC_MAIN, FAMILLES_MAIN, gestes_joueur   # GESTES DE MAIN ② (0.6.40)
from sim.outils_objets import bloc_outils, capacite   # outils incarnés ① (0.6.30)
from sim.outils_objets import possedes_sans_objet     # intérieur appentis ① (0.6.43)
from .appentis_pont import bloc_appentis           # outils incarnés ③ (0.6.32)
from .etabli_pont import bloc_etabli, bloc_mains   # intérieur atelier ① (0.6.45), mini-jeux ① (0.6.46)
from .atelier_pont import bloc_atelier             # atelier bâti ① (0.6.41)
from .tonne_pont import bloc_tonnes                # tonne à eau ① (0.6.49)
from .corps_pont import bloc_corps                 # économie de la Vigueur ④ (0.6.50)
from sim import boite_aux_lettres as BAL             # outils incarnés ④ (0.6.33)
from sim.appentis_lieu import lire as appentis_lieu  # appentis visible ① (0.6.37)
from sim.abri_lieu import lire as abri_lieu          # abri de jardin ① (0.6.44)
from sim.puits import lire as puits_lieu             # eau de l'arrosoir ① (0.6.48)
# LOD des émetteurs d'ombre (D67, sprint perf-lod-ombre ③) : on relit le SEUIL de
# pouvoir ombrageant pour DÉRIVER, par plante, si elle émet une ombre (miroir exact
# de la métrique de fields/light.py:compute). Lecture pure d'une constante de module
# → golden NEUTRE. La vue teinte les NON-émettrices sous le toggle debug.
from fields import light
from fields.ecofields.constants import AUTOMNE_RAMP
# Cartes de sol par tuile (litière, relief, eau, paillage…) : module à part (/refactor 2026-11-13).
from .cartes_sol_pont import CLES_CARTES_SOL, cartes_sol
# Semaine d'abscission PROPRE à un caduc (sprint DÉSYNC PHÉNOLOGIE ①, factorisée
# dans l'engine) : le pont la RÉUTILISE — pas de duplication de formule — pour
# tracer la rampe `automne` par-plante vers son largage. Fonction PURE.
from sim.engine.decompo import semaine_abscission
from sim.engine.transpiration import feuillage_visible
# Sémiologie foliaire (D33) : détecteurs PURS des stresseurs chroniques, miroirs
# fidèles des seuils des mécaniques qui blessent. Remplace le bool `chlorose` du ⑨
# par la liste `leaf_symptoms`. Recalcul pur côté serveur (moteur = source de
# vérité, zéro recalcul C#) → golden NEUTRE.
from sim import semiologie
from sim.causes_bilan import voix_cause   # « desséchée », « gelée »… (stress au bilan ⑤)
# Posture thermique par paliers (niche thermique ④, D139) : froid → confort → chaud,
# lue sur les limites et pentes de dégât du moteur. Lecture pure → golden NEUTRE.
from sim.engine.posture_thermique import etat_thermique, limites
# Légende des signes (PLANTE ASSEMBLÉE ⑥, 0.5.46) : ce que le joueur a APPRIS
# (signes, bêtes), lecture pure → l'info-bulle à deux niveaux de la vue (⑦).
from sim.signes import appris as signes_appris
from sim import conservation                       # graines qui faiblissent (0.6.73)
# Déblocage des gestes (palette de gestes ①) : expo au snapshot des gestes ouverts
# pour l'avatar courant. Lecture pure d'un état joueur (opt-in) → golden NEUTRE.
from sim.actions import deblocage as DEBL
# Palette de gestes ⑤ (0.5.26) : expo au snapshot du LAYOUT curé + MACROS de
# l'avatar courant. Lecture pure d'un état joueur (opt-in) → golden NEUTRE.
from sim.actions import palette as PAL
from sim.pressentis import bloc_pressentis        # accès aux gestes ③ : gestes entrevus
from fields.ecofields import PAILLAGE_DOSE        # palette & tiroir ② : un geste `pailler` en consomme une dose
from plants.catalogue import PLANT_CATALOGUE      # palette & tiroir ② : clé de graine → espèce
# Table « stade reproducteur visible par saison » du prototype SVG (tranche 6,
# volet A) : import OUTIL → OUTIL (render_structure est un outil, pas le
# moteur), zéro duplication — la table validée visuellement au sprint
# Croissance reste la source unique du proxy saisonnier.
from tools.render_structure import REPRO_BY_SEASON

from .version import DEFAULT_REPRO
# Ceinture périphérique au pont (PÉRIPHÉRIE ⑦, D73) : le bloc `ceinture` du
# snapshot, opt-in (None sans ceinture). Vit dans `peripherie_route` avec le
# routage des gestes de paysage — un module = « la périphérie au pont ».
from .peripherie_route import ceinture_block
# Sol-canvas (GESTES LISIBLES ①, 0.6.14) : traces de gestes, plots secs, faune volante.
from .sol_canvas_pont import habitats_auxiliaires, sol_sec_par_tuile, volants
from world.interieur import est_interieur   # pot dans la maison (départ du jardin ④)
from sim.traces_sol import traces_par_tuile
# Vent au pont (JARDIN VIVANT T3, 0.5.44) : masse d'air `weather.wind` + facteur
# d'abri par plante (lu SEULEMENT si le champ d'abri est déjà calculé). Pur.
from .vent_pont import wind_block, abri_facteur
from .quatre_feuilles_pont import marquer_quatre_feuilles
from .taille_pont import marquer_taille
from .recolte_pont import PLACES_DE_BRIN   # récolte gardée ④ (0.6.71)
from .reserve_pont import bloc_reserve     # récolte gardée ④ (0.6.71), en mots
from .accroche_pont import marquer_accroche
from .eau_pont import marquer_eau, marquer_eau_pot   # trois profondeurs ⑤ (0.6.52)
from .mineraux_pont import marquer_pourpre   # nourriture et racines ④ (0.6.55)
from .racines_pont import bloc_sous_sol, marquer_racines, nourriture_pot, veut_sous_sol   # 0.6.51
from .trou_pont import tas_du_snapshot, trous_du_snapshot   # trous ouverts, tas de terre (0.6.67-69)
from .cycle_pont import cycle_pont   # relève des vivaces ⑤ (0.6.60)
from .genes_pont import TABLE_CARACTERES   # D139 ④ : unités des caractères + seuils de F
from .genes_pont import plage_thermique   # D139 ⑤ : plage vivable en °C (survol G)
from .genes_pont import fecondation_pont  # D139 caractères ⑤ : lignée vécue (survol G)
from sim.signes_caracteres import signes_constants, rejets   # D139 caractères ⑤ : signes visibles
from sim.fanaison import sans_graines                        # D139 caractères ⑤ : fleurs sans graines


def _activite_butineur(eco, agent) -> float:
    """Nourriture d'un butineur (D110) = `activite` de SON champ pollinisateur au plot
    de fin de tournée (ressource nectarifère déjà calculée par le tick). 0 si champ
    absent. Lecture pure, arrondie à 2 déc. comme les sprites."""
    field = eco.populations.get(agent.guild) if eco.populations else None
    return round(field.activite(agent.row, agent.col), 2) if field else 0.0


class SerializeMixin:
    """Mise en forme JSON du monde statique et du snapshot hebdomadaire."""

    # ------------------------------------------------------- sérialisation

    def _world_static(self) -> dict:
        """Partie STATIQUE du monde (renvoyée une fois, au init) : layout des
        tuiles + maison. Tout ce qui bouge chaque semaine va dans le snapshot."""
        gs = self.engine.game_state
        house = gs["house"]
        hx0, hy0, hx1, hy1 = house.footprint_bounds
        return {
            "tiles": [
                {"id": t.tile_id, "soil": t.soil_type,
                 # Trois profondeurs ⑤ (0.6.52) : la terre du haut, du milieu et du fond.
                 "profil": list(gs["eco"][t.tile_id].profil),
                 "rows": t.grid_rows, "cols": t.grid_cols,
                 "origin_x_cm": t.origin_x_cm, "origin_y_cm": t.origin_y_cm}
                for t in gs["tiles"]
            ],
            "house": {"footprint_cm": [hx0, hy0, hx1, hy1],
                      "height_cm": house.height_cm},
            # ④ (0.6.33) : boîte + chemin en terre, MONDE, non simulés (None hors jeu).
            "boite_aux_lettres": BAL.geometrie(gs),
            # Appentis visible ① (0.6.37) : rectangle au pignon, MONDE (None hors jeu).
            "appentis": appentis_lieu(gs),
            # Abri de jardin ① (0.6.44) : même forme, pignon opposé (None hors jeu).
            "abri": abri_lieu(gs),
            # Eau de l'arrosoir ① (0.6.48) : {x_cm, y_cm, rayon_cm} MONDE (None hors jeu).
            "puits": puits_lieu(gs),
        }

    def _snapshot(self, delta=None) -> dict:
        """Snapshot v0 minimal (kickoff tranche 1) : horloge + plantes vivantes.
        `week` = compteur moteur (prochaine semaine à simuler, 1 = rien simulé) ;
        year/season en sont dérivés. Par plante : position continue LOCALE à sa
        tuile (x_cm/y_cm + tile pour replacer en monde via origin_*_cm) et la
        structure de segments via structure_to_dict() (format Croissance·6, le
        même que tools/export_structure.py → PlantStructure.cs sait déjà lire)."""
        gs = self.engine.game_state
        week = gs["week"]
        week_in_year = ((week - 1) % 52) + 1
        saison = saison_de(week_in_year)
        # Segments allégés + cache de vecteurs arrondis (③, cf. segments_pont).
        segv = self._segments_vue
        segv.nouvelle_passe()
        # Pont en DELTA (FLUIDITÉ PC LEVIERS ④, 0.6.0) : OPT-IN de la requête
        # (`delta` = DeltaPont, cf. pont_delta). None → format complet historique.
        if delta is not None:
            delta.debut(week)
        plants = []
        sous_sol = veut_sous_sol(gs)   # option d'init (sous-sol commun ⑤, 0.6.51)
        for tile in gs["tiles"]:
            eco = gs["eco"][tile.tile_id]
            for p in tile.plants:
                cls = p.plant_class
                # Socle commun vivant/mort : l'identité (clé de diff côté vue =
                # tile|species|x|y), la position et la STRUCTURE — le bois à
                # dessiner, silhouette nue pour un squelette comme branchage pour
                # un vif. Tout le reste (organes, fruits) ne vaut que pour un vivant.
                hauteur = p.current_height
                base = {
                    "tile": tile.tile_id,
                    "species": cls.__name__,   # IDENTIFIANT (ports, sprites, tables C#)
                    "name": p.name,            # nom AFFICHÉ, français (`cls.name`, D141)
                    "x_cm": p.x_cm, "y_cm": p.y_cm,
                    "stage": p.current_stage,
                    "stage_name": p.stage.name,
                    # 0,1 cm : silhouette LOD, la vue ne fait que dessiner (③, 0.5.57).
                    "height_cm": round(hauteur, 1),
                    # Luxuriance par stratification (D65, sprint LUXURIANCE ⑥) —
                    # trois descripteurs PUR RENDU, lecture seule (hors _PLANT_ATTRS
                    # du golden → golden INTACT). Tous dérivés d'un état déjà calculé :
                    #  · `strate` = strate du stade COURANT (sol/basse/moyenne/haute/
                    #    grimpante) — pilote l'ORDRE DE DESSIN par strate côté vue
                    #    (couvre-sol SOUS potagère SOUS grimpante). Source de vérité
                    #    Python : la vue ne la recalcule pas, elle la LIT.
                    #  · `silhouette` = descripteur data d'espèce (tronçon ③,
                    #    silhouette_base : tapis/rosette/touffe/étalée/dressée/buisson) —
                    #    la vue choisit la FORME à dessiner.
                    #  · `clonal_mode` = mode de multiplication végétative
                    #    (none/stolon/rhizome/drageon) — indice de colonie clonale.
                    "strate": p.stage.strate,
                    "silhouette": cls.silhouette_base(),
                    "clonal_mode": cls.clonal_mode,
                    "cycle": cycle_pont(cls),   # vivace, annuelle, bisannuelle (0.6.60)
                }
                # Segments : liste complète, ou `pid` + `segd` en delta (0.6.0) ;
                # `neuve` = premier envoi de la plante → seul cas où partent les gènes.
                if delta is None:
                    base["segments"] = segv.segments(p.segments)
                    neuve = True
                else:
                    neuve = delta.plante(base, p, segv)
                # SQUELETTES post-mortem (décompo·compost ②B) : la mort ne retire
                # plus la plante — `engine._tick_skeletons` la garde TANT QU'il
                # reste du bois (seules les vivaces LIGNEUSES persistent ici ; les
                # herbacées, bois=0, sont retirées au tick même de leur mort, donc
                # jamais visibles dans un snapshot). On les EXPOSE en LECTURE pour
                # que la vue dessine la silhouette sèche/couchée. C'est de la pure
                # sérialisation (`tile.plants` contient déjà les morts) : aucune
                # écriture moteur → golden NEUTRE. `dead` est aussi posé (false) sur
                # les vivantes = drapeau explicite, lecture tolérante côté vue.
                if not p.is_alive:
                    base["dead"] = True
                    base["stade_mort"] = p.stade_mort          # "seche" | "couchee"
                    base["bois_restant"] = round(p.bois_restant, 4)
                    base["semaines_mort"] = p.semaines_mort
                    plants.append(base)
                    continue
                # Hints d'organes (tranche 6·A, kickoff §1) : les organes ne
                # sont PAS un état moteur (§J : reconstructibles à la volée) —
                # on expose le proxy SAISONNIER du prototype SVG, la vue
                # dessine. Les FLEURS restent sur ce proxy ; les FRUITS, eux,
                # ont désormais un vrai état moteur (`fruits`, ③).
                repro = REPRO_BY_SEASON.get(cls.__name__, DEFAULT_REPRO)
                base["dead"] = False
                # Vitalité continue (sprint SANTÉ & RÉSILIENCE ④, 0.5.28) :
                # `vitalite` ∈ [0,1] (1.0 = sain neuf) + `etat` discrétisé
                # ("sain"/"affaibli"/"malade"/"mort"). C'est un DESCRIPTEUR GLOBAL de
                # l'usure de la plante (érosion des stresseurs, convalescence) qui
                # COMPLÈTE les `leaf_symptoms` localisés : la vue teinte/désature le
                # feuillage ∝ vitalité (fond continu, philo #5) et compose avec les
                # marques de symptômes. PURE lecture d'un état déjà porté par
                # l'instance (`p.vitalite`/`p.etat`, portés par ①) — hors _PLANT_ATTRS
                # du golden → golden INTACT. Champs OPTIONNELS côté vue (tolérance
                # pré-0.5.28 → la vue retombe sur le mapping par symptômes seul).
                base["vitalite"] = round(p.vitalite, 3)
                base["etat"] = p.etat
                # Bilan carbone (PLANTE VIVANTE ⑥, 0.6.21) : les deux états dont
                # `vitalite` est la lecture. `feuillage_bilan` = part des feuilles que la
                # plante PORTE (broutée, gelée → moins ; refaite en saison) — distincte de
                # `feuillage` (phénologie de la couronne, 0.6.3) ; `reserves` ∈ [0,1] de sa
                # capacité. La vue dessine moins de feuilles et ternit à réserves basses,
                # sans chiffre (philo #5). Lecture pure → golden neutre.
                base["feuillage_bilan"] = round(p.feuillage, 3)
                base["reserves"] = round(p.reserves, 3)
                # Stress au bilan ⑤ (0.6.24) : ce qui MINE la plante, en clé de
                # `voix_cause` (desséchée / gelée / racines / âge), null sinon — la vue
                # l'écrit sous la voix du bilan. Lecture pure → golden neutre.
                base["cause_bilan"] = voix_cause(p)
                # Dossier de plante DEBUG (sprint retours UI/HUD T3, outil de test) :
                # l'état physiologique COURANT lu par le panneau au clic d'inspection
                # (WorldView.Dossier.cs → DossierPlantePanel). Trois ajouts LECTURE
                # SEULE d'un état DÉJÀ porté par l'instance (`plants/base/instance.py`)
                # — hors _PLANT_ATTRS du golden → golden INTACT (le golden tourne hors
                # serveur, ces clés ne naissent jamais pour lui).
                #  · `memoires` = les 8 intégrateurs lents de stress vécu (shade/
                #    drought/asphyxie/cold/infection/wind/root_herbivory/stress). C'est
                #    l'« histoire compressée » de la plante : shade_memory=0.8 = longtemps
                #    à l'ombre. Regroupés sous une clé pour ne pas polluer le socle.
                #  · `expression` = facteurs de plasticité ≠ 1.0 (durcissement acquis,
                #    sprint plasticité) ; dict FILTRÉ (une plante non acclimatée a tout à
                #    1.0 → dict vide, pas de bruit).
                #  · `age_weeks` (âge dans le stade) / `age_years` (âge total).
                base["memoires"] = {
                    "shade_memory": round(p.shade_memory, 3),
                    "drought_memory": round(p.drought_memory, 3),
                    "asphyxie_memory": round(p.asphyxie_memory, 3),
                    "cold_memory": round(p.cold_memory, 3),
                    "infection_memory": round(p.infection_memory, 3),
                    "wind_memory": round(p.wind_memory, 3),
                    "root_herbivory_memory": round(p.root_herbivory_memory, 3),
                    "pourriture_memory": round(p.pourriture_memory, 3),
                    "stress_memory": round(p.stress_memory, 3),
                    # Stress au bilan ⑤ (0.6.24) : vaisseaux embolisés (①) et feutrage
                    # d'oïdium (③), lus par le dossier debug.
                    "embolie": round(p.embolie, 3),
                    "oidium": round(p.oidium, 3),
                    # Départ du jardin ④ (0.6.25) : chevelu laissé au repiquage, pas
                    # encore refait (`sim/repiquage.py`) — dossier debug / info-bulle ⑥.
                    "racines_coupees": round(p.racines_coupees, 3),
                }
                base["expression"] = {g: round(f, 3)
                                      for g, f in p.expression.items() if f != 1.0}
                base["age_weeks"] = p.age_weeks
                base["age_years"] = round(p.age_years, 2)
                # Patrimoine génétique (sprint DIVERSITÉ FONDATRICE ③) : le vecteur
                # de gènes de l'individu, exposé en DEBUG pour le survol (WorldView
                # affiche les gènes de rythme de la plante pointée → corréler « ce
                # pied est en avance » ↔ « ses gènes »). Dict clé→valeur, arrondi 3
                # déc. (déterministe, léger). PURE lecture d'un état déjà porté par
                # l'instance (`p.genes`, tiré au founder ①/hérité) : aucune écriture
                # moteur → golden NEUTRE (le snapshot n'est pas figé par test_golden).
                # `p.genes` est {} pour une plante neutre (pré-①) → dict vide toléré.
                # `F` (D139 ④) = consanguinité de la plante, constante comme ses gènes
                # → part avec eux (le cache delta de la vue la garde au même titre).
                # `signes_car` (D139 caractères ⑤) = signes visibles DÉRIVÉS des gènes
                # (teinte et taille des fleurs, guides, fruit, matité, port) : constants
                # comme eux → même règle d'envoi (1er envoi seulement en delta).
                if neuve:
                    base["genes"] = {g: round(v, 3) for g, v in p.genes.items()}
                    base["F"] = round(p.F, 3)
                    base["signes_car"] = signes_constants(p)
                # Signes VARIABLES (⑤) : rejets au pied (colonie mûre) et fleurs fanées
                # sans graines (fécondation faible, de la fanaison à la récolte
                # d'automne) ; `fecondation` = lignée vécue pour le survol G (debug).
                base["rejets"] = rejets(p)
                base["sans_graines"] = sans_graines(p)
                base["fecondation"] = fecondation_pont(p)
                # Sémiologie foliaire (D33, tronçon ①) : LISTE triée de symptômes
                # `[{cause, intensity}]` — généralise le bool `chlorose` du ⑨ à TOUS
                # les stresseurs chroniques (chlorose/sécheresse/asphyxie/ravageurs/
                # sénescence). Détecteurs PURS de sim/semiologie : chacun miroir du
                # SEUIL de la mécanique qui blesse (le signe ne ment pas, §2.4). La vue
                # teinte/déforme le feuillage ; elle ne relit aucun champ moteur. Liste
                # vide = plante saine. Lecture pure → golden NEUTRE (espèces neutres du
                # smoke, sols drainants : aucun symptôme).
                base["leaf_symptoms"] = semiologie.leaf_symptoms(p, eco, saison)
                # Posture thermique ∈ [−1, 1] (froid < 0 < chaud) + palier nommé
                # (None = feuilles étalées) — la vue la dessine en port de feuille (⑤).
                lims = limites(p)
                base["posture_thermique"], base["palier_thermique"] = etat_thermique(p, eco, lims)
                base["plage_thermique"] = plage_thermique(p, lims)   # survol G (debug, ⑤)
                foliage_density = cls.foliage_density_at(p, saison)
                base["foliage_density"] = round(foliage_density, 3)   # jauge [0,1] (③)
                # ÉMETTEUR d'ombre (LOD D67, ③) : miroir EXACT de la métrique de
                # fields/light.py:compute — pouvoir = hauteur × rayon canopée ×
                # densité foliaire, émettrice ssi ≥ SHADING_POWER_MIN. On réutilise la
                # densité déjà calculée (pas de recalcul). Lecture pure d'un DÉRIVÉ
                # (pas un état moteur neuf) → golden NEUTRE. La vue teinte les
                # NON-émettrices sous le toggle debug (semis sous-seuil que le LOD
                # écarte des boucles géométriques).
                pouvoir = hauteur * cls.canopy_radius_at(p) * foliage_density
                base["emitteur"] = pouvoir >= light.SHADING_POWER_MIN
                base["organ"] = repro.get(saison)
                base["organ_site"] = cls.organ_site
                # Signaux phénologiques PAR-PLANTE (sprint DÉSYNC PHÉNOLOGIE ②) :
                # deux hints PUR RENDU qui débranchent fleurs et teinte automnale de
                # la SAISON GLOBALE (③ recale la vue sur eux). Hors _PLANT_ATTRS du
                # golden (comme organ/fruits/leaf_symptoms) → golden INTACT.
                #  · `floraison` = scalaire moteur `p.floraison ∈ [0,1]` (déjà porté
                #    par l'instance, écrit par engine._tick_floraison) : ③ dessine les
                #    fleurs ∝ ce scalaire, chaque pied fleurissant à SON tempo gène,
                #    au lieu du proxy saisonnier `base["organ"]`. Lecture pure.
                #  · `automne` = phénophase de coloration ∈ [0,1] : rampe montante sur
                #    les AUTOMNE_RAMP semaines qui précèdent la semaine d'abscission
                #    PROPRE du caduc (semaine_abscission, même tempo gène que ① — pas
                #    de duplication). 0 tout l'été (vert), 1 juste avant le largage ;
                #    ensuite foliage_density chute et la feuille disparaît. Ne concerne
                #    QUE les caducs (un persistant ne rougit pas → 0). DÉTERMINISTE
                #    (gène + week_in_year, zéro RNG). On NE touche PAS foliage_density_at
                #    (il sert la sim / fields/light.py) : on ne fait qu'ajouter un hint.
                base["floraison"] = round(p.floraison, 3)
                marquer_quatre_feuilles(base, p, gs.get("seed", 0))   # trèfle rare (0.6.5)
                # Abri local au vent (T3, 0.5.44) : clé OMISE si le champ d'abri
                # n'a jamais été calculé (la vue prend alors 1.0, pleine exposition).
                abri = abri_facteur(eco, p)
                if abri is not None:
                    base["abri"] = abri
                if cls.deciduous:
                    w = semaine_abscission(p)
                    automne = (week_in_year - (w - AUTOMNE_RAMP)) / AUTOMNE_RAMP
                    base["automne"] = round(max(0.0, min(1.0, automne)), 3)
                else:
                    base["automne"] = 0.0
                # Part de la couronne encore en place (AUTOMNE VISIBLE ③, 0.6.3) : la vue
                # éclaircit la couronne au rythme du largage. Lecture pure → golden neutre.
                base["feuillage"] = round(feuillage_visible(p, saison, week_in_year), 3)
                marquer_taille(base, p, week)   # coupe et pincement montrés (FORMES ②, 0.6.7)
                # Fruits traçables (③, D19) : VRAI état moteur (≠ proxy `organ`).
                # Index implicite = position dans la liste (clé du geste `manger`
                # ciblé). `segment` = ancrage structurel pour que la vue place le
                # sprite ; `maturite` pilote le rendu (vert→mûr→sur-mûr) et le gain
                # à la consommation ; `masse` la taille du sprite (masse d'UN fruit) ;
                # `nombre` les fruits de la cohorte (VERGER VIVANT ③, 0.6.9).
                base["fruits"] = [
                    {"segment": f.segment_id,
                     "maturite": f.maturite,
                     "masse": f.masse,
                     "nombre": f.nombre}
                    for f in p.fruits
                ]
                # Accroche de grimpe (D49 volet A, 0.5.18 ; point d'appui 0.6.8) : clé absente si
                # la plante est libre, cf. `tools/simserver/accroche_pont.py`. Lecture pure.
                marquer_accroche(base, p)
                # Part de N, P, K trouvée par les racines, et leurs parcelles sur option
                # (sous-sol commun ⑤, 0.6.51), cf. `racines_pont.py`. Lecture pure.
                marquer_racines(base, p, eco, sous_sol)
                marquer_eau(base, p, eco)   # eau reçue, gain de la semaine (0.6.52)
                marquer_pourpre(base, p)    # terre froide ou terre pauvre (0.6.55)
                plants.append(base)
        # Vie macro (tranche 6·B, kickoff §4) : sprites échantillonnés depuis
        # les champs de population — PURE lecture (sample_sprites ne modifie
        # rien, positions par hash indépendantes de la semaine : un slot vit
        # toujours au même point, il apparaît/disparaît quand la densité
        # franchit son seuil).
        # SÉRIALISATION PAR ESPÈCE (faune ④e/⑥) : la clé est `f.spec.name` → depuis
        # la scission ④b/c/d le snapshot émet 10 clés d'espèce (puceron…cloporte) au
        # lieu des 3 anciennes guildes. Le pont accepte désormais `target.espece`
        # (⑥a, simserver/actions.py:ecraser ; `guilde` reste en repli pour la bascule
        # client). RESTE en ⑥b (vue Godot) : la TABLE sprite par espèce côté client.
        # Arrondis : x/y_frac 3 déc. (= 0,05 cm dans le plot), activite 2 —
        # et round() est déterministe, la clé de diff côté vue reste stable.
        # PERF VUE ② (0.5.45) : peintre « présence + points chauds »
        # (peindre_presence) à la place de sample_sprites + cap global — 1 individu
        # par espèce présente et par tuile, quelques-uns de plus aux pullulations,
        # en grappe pour les coloniales ; lombric et pollinisateurs jamais peints.
        # Le CHAMP reste intact (les gestes y retirent toujours un quantum).
        sprites = {}
        carpophores = {}
        foragers = {}
        structures = {}
        supports = {}
        cartes = {cle: {} for cle in CLES_CARTES_SOL}
        for tile in gs["tiles"]:
            eco = gs["eco"][tile.tile_id]
            # Toutes les espèces TOUJOURS présentes (listes vides comprises) —
            # invariant du protocole (une clé par espèce et par tuile).
            sprites[tile.tile_id] = {
                f.spec.name: [[s.row, s.col, round(s.x_frac, 3), round(s.y_frac, 3),
                               round(s.activite, 2)]
                              for s in peindre_presence(f, gs["seed"])]
                for f in eco.populations.values()}
            # Carpophores (sprint mycélium ④, §1.1) : champignons VISIBLES — PERCEPTION
            # PURE. Format COMPACT par tuile : `[r, c, x_frac, y_frac, densite, rôle,
            # espèce, slot]`. RÉSEAUX FONGIQUES ③ : qui sort, où et quand se décide dans
            # le tick (`fields/sous_sol/sorties.py`) ; ici on ne fait que LIRE, autant de
            # fois qu'on veut. 5ᵉ champ = densité du réseau de l'espèce, 6ᵉ = ce que fait
            # ce réseau (`b`/`r`/`h`/`p`, `sim/champignon_role`), 7ᵉ = clé d'espèce
            # (`fields/fongique.REGISTRE_FONGIQUE`, sol qui respire ③, 0.5.52).
            # SOL QUI RESPIRE ⑥ : échantillonnage factorisé (`sim/champignon_manger`,
            # même source que le geste `manger`) — moins les carpophores MANGÉS cette
            # semaine (mémoire de perception, jamais lue par le tick).
            # SOL QUI RESPIRE ⑧ (0.5.56) : 8ᵉ champ = SLOT (rang du quantum dans le
            # plot, `Carpophore.slot`) — clé `target.carpophore [r, c, slot]` du geste
            # `manger` ; le rang dans la liste ne le donne plus dès qu'un est mangé.
            carpophores[tile.tile_id] = carpophores_compacts(gs, tile)
            # Butineurs déterministes (arc pollinisation §F, 0.3.9) : agents
            # échantillonnés/marchés par engine._tick_butineurs (eco.foragers, déjà
            # rempli par le tick). Format COMPACT (cf. `sprites`) par tuile :
            # [guild, r, c, x_frac, y_frac, espèce-cible, charge(0/1)]. PURE lecture
            # → golden NEUTRE. La vue dessine l'insecte de fleur en fleur.
            # INFO-BULLE DU VIVANT ① (0.5.47) : 8ᵉ champ = NOURRITURE (ressource
            # florale locale, `activite` du champ pollinisateur déjà calculée au
            # tick — même sens que l'`activite` des sprites).
            foragers[tile.tile_id] = [
                [a.guild, a.row, a.col, round(a.x_frac, 3), round(a.y_frac, 3),
                 a.target, int(a.carrying), _activite_butineur(eco, a)]
                for a in (eco.foragers or [])]
            # Structures posables (⑤, 0.3.5) : index implicite = position dans la
            # liste = `target.structure` des gestes. `compost_mur` = jauge mûre
            # épandable ; `contenu` = masse BRUTE en cours de maturation (Σ des
            # parcelles du contenu, 0.3.8). La vue remplit le bac/pile ∝
            # (contenu + compost_mur) → on VOIT la structure se remplir au
            # compostage (avant maturation) et se vider à l'épandage. PURE lecture.
            # Ruche (⑥, 0.4.0) : `essaim`/`miel` (0 pour bac/pile) → la vue dessine le
            # peuplement et la réserve de miel. PURE ajout de sérialisation.
            # Colonisation fongique (mycélium ⑤/⑥, 0.5.9) : `colonisation` ∈ [0,1]
            # = degré d'habitation du tas par le réseau (0 = tas neuf, 1 = pleinement
            # colonisé), 0 pour la ruche. La vue ⑥ en tire le VOILE FONGIQUE sur le
            # bac/pile (§3.3). État DÉJÀ tické par `tick_structures` (⑤) → simple
            # TRANSPORT, golden NEUTRE (le smoke ne pose aucune structure).
            structures[tile.tile_id] = [
                {"kind": st.kind, "plot": list(st.plot),
                 "compost_mur": round(st.compost_mur, 4),
                 "contenu": round(sum(p.masse for p in st.contenu), 4),
                 "colonisation": round(st.colonisation, 4),
                 "essaim": round(st.essaim, 4), "miel": round(st.miel, 4)}
                for st in eco.structures]
            # Supports de grimpe posés dans la tuile (D49 volet A, 0.5.18) :
            # structures NEUVES (tuteur/treillis/pergola, world/support.py) auxquelles
            # une grimpante compatible s'accroche pour monter (§4). Format par support
            # `{type, x_cm, y_cm, height_cm, finesse}`, repère TUILE-local (cm) comme
            # les plantes. La vue en dessine le placeholder procédural (pieu/grille/
            # portique, ⑥). PURE lecture (`tile.supports`, rempli par les gestes
            # poser_tuteur/treillis/pergola ④) → golden NEUTRE : le smoke n'en pose
            # aucun → liste vide. Le MUR maison n'est PAS ici (il vit dans le bloc
            # `house` statique) ; seuls les supports POSABLES transitent par le snapshot.
            supports[tile.tile_id] = [
                {"type": s.support_type, "x_cm": round(s.x_cm, 2),
                 "y_cm": round(s.y_cm, 2), "height_cm": round(s.height_cm, 2),
                 "finesse": s.finesse}
                for s in tile.supports]
            # Cartes de sol de la tuile (litière … couvertures posées) : déplacées
            # dans `cartes_sol_pont` (passe /refactor 2026-11-13, découpage pur).
            for cle, carte in cartes_sol(eco).items():
                cartes[cle][tile.tile_id] = carte
        # Météo scalaire GLOBALE du tick (sprint thermique ⑧, §A) : la météo qui a
        # produit l'état COURANT est celle de la semaine DÉJÀ simulée = `week − 1`
        # (`week` = prochaine à simuler). `weather_state` étant PURE, on la RECALCULE
        # (rien à stocker côté moteur) → golden NEUTRE. `signs` = préavis diégétique
        # des événements à venir (1-2 sem, philo #5) ; on expose le flag `signed`,
        # le filtrage par palier de maîtrise (D12) reste à la charge de la VUE.
        # À l'init (rien simulé, `last < 1`) : temps calme, normale, pas de signe.
        # Temps imposé à la partie (`sim/temps_impose.py`) : la même porte pour la semaine
        # montrée, son vent et les semaines annoncées.
        last = gs["week"] - 1
        impose = annonce(gs)
        if last >= 1:
            # `pluie_forcee` : banc de test `pluie_continue` (D111 ①e) — même météo
            # que le tick l'a vécue ; absent en jeu → False.
            ev, t_air, nebul = weather_state(gs["seed"], last, temps_force(gs, last))
            signs = weather_signs(gs["seed"], last, horizon=2, impose=impose)
        else:
            ev, t_air, nebul, signs = CALME, T_MOY, 0.10, []
        weather = {
            "kind": ev.kind,
            "intensity": round(ev.intensity, 3),
            "scope": ev.scope,
            "nebulosite": round(nebul, 3),
            "t_air": round(t_air, 2),
            "signs": [
                {"kind": s.kind, "in_weeks": s.in_weeks,
                 "signs": list(s.signs), "signed": s.signed}
                for s in signs
            ],
            # Masse d'air (JARDIN VIVANT T3, 0.5.44) : {force, direction, gusts},
            # même semaine `last` ; la vue en tire l'onde de vent sur les plantes.
            "wind": wind_block(gs["seed"], last, impose(last)),
        }
        # « Ciel de la semaine » (effondrement météo ②→④, sim/ciel.py) : agrégat
        # PUR de tout ce que le joueur peut LIRE du ciel — état de fond, signes
        # 1-2 sem en avant, et surtout la CONVERGENCE du composé catastrophe (le
        # ciel qui va « virer au plomb » à l'approche de « l'hiver de tous les
        # dangers »). L'encart Godot (④) le rend en fenêtre diégétique (couleur/
        # nuages/halo/brume qui s'assombrit ∝ convergence), sans chiffre ni icône
        # calendrier (philo #5). Le NOMMAGE est masqué CÔTÉ MOTEUR : `ciel_semaine`
        # ne joint `nom_compose` que si le palier maîtrise météo suffit (§4.2) —
        # la vue reçoit un nom déjà gaté, elle ne décide rien (« Godot bête »).
        # Même gate pour la LECTURE en mots (D151, 0.6.29) : `lisible` vrai au palier
        # météo ≥ 3 ; dessous l'encart reste muet (seule l'image et le liseré parlent —
        # `signe_compose` reste donc transmis à tous pour allumer le liseré).
        # Évalué au front courant `last` (= dernière semaine simulée, même repère
        # que `weather`) → les signes portent sur les semaines À VENIR. PURE lecture
        # (fonctions météo pures, zéro RNG) → golden NEUTRE. À l'init (rien simulé)
        # on évalue en semaine 1 (le ciel du tout début).
        palier_meteo = M.palier(gs, gs["current_player"], "météo")
        cs = ciel_semaine(gs["seed"], last if last >= 1 else 1,
                          palier_climat=palier_meteo, impose=impose)
        ciel = {
            "evenement_courant": cs.evenement_courant,
            "nebulosite": round(cs.nebulosite, 3),
            "convergence": cs.convergence,
            "signes": [
                {"kind": s.kind, "in_weeks": s.in_weeks,
                 "signs": list(s.signs), "signed": s.signed}
                for s in cs.signes
            ],
            "signe_compose": list(cs.signe_compose),
            "nom_compose": cs.nom_compose,
            "lisible": cs.lisible,
        }
        # Bloc joueur (tranche 4, lecture seule) : la vue affiche la Vigueur
        # au HUD. vigueur_max passe par la façade (bonus maîtrise compris).
        # `seeds` (0.3.3) = lots PLANTABLES de la banque-joueur, {clé catalogue:
        # nombre} (lots vides masqués) — la vue propose les graines disponibles à
        # `planter`. Pur compteur : la génétique reste côté moteur (D17/D22).
        player = gs["current_player"]
        st = V.ensure_player(gs, player)
        bank = gs.get("player_seed_bank")
        seeds = {sp: len(lot) for sp, lot in bank.lots.items()
                 if lot} if bank is not None else {}
        vieilles = conservation.faibles(bank, week) if bank is not None else {}   # 0.6.73
        # Palette de gestes ① (0.5.23) : la liste TRIÉE des gestes OUVERTS pour
        # l'avatar courant (BASE ∪ débloqués) — la palette Godot n'affiche QUE
        # l'ouvert (colonne gauche, D11). `debloques_recents` = verbes ouverts au
        # DERNIER tick (voie savoir), pour la notification diégétique ; consommé à
        # la lecture (on le vide pour ne le signaler qu'une fois). Lecture d'un
        # état joueur (opt-in) → golden NEUTRE (le golden tourne hors serveur).
        gestes_ouverts = DEBL.gestes_debloques(gs, player)
        recents = gs.get("gestes_debloques_recents", {}).pop(player, [])
        # Palette de gestes ⑤ (0.5.26) : le LAYOUT de l'avatar courant — `slots`
        # curés (ordre/sélection des gestes à portée, vide = « tout ouvert » côté
        # vue) + `macros` (séquences ordonnées rejouées sur la MÊME cible cliquée,
        # D1/D5). Persisté PAR AVATAR (D10) dans la save. Lecture PURE (opt-in) :
        # un avatar sans palette retombe sur le défaut SANS écrire → golden NEUTRE.
        palette_layout = PAL.palette_layout(gs, player)
        # Accès aux gestes ③ (0.6.12) : deux blocs pour le futur tiroir de la palette.
        # `gestes_pressentis` = gestes FERMÉS dont le joueur a entrevu l'existence,
        # chacun avec sa phrase d'ambiance (`sim/pressentis.py`) — CALCULÉ ici à
        # chaque snapshot (dans le dict plus bas), jamais stocké. `familles` = rangement des gestes par usage
        # (`sim/actions/familles.py`), statique : quelques centaines d'octets, envoyés
        # à chaque snapshot plutôt qu'à l'init (la vue ne garde que `world` de l'init).
        # Lectures pures d'un état joueur → golden NEUTRE.
        # Banc d'observation perf (sprint « run éternel » ④) : bloc LECTURE SEULE
        # pour l'overlay debug F4 côté Godot — `ms_tick` (durée du dernier tick,
        # mesurée AUTOUR de tick_semaine() dans commands.py, None si rien encore
        # simulé), `n_plants` (VIVANTES du snapshot, l'axe qui doit plafonner),
        # `rss_mo` (RSS du process serveur, la mémoire qui doit se stabiliser
        # avec N). Le tout dérive d'un état déjà calculé → golden NEUTRE : le
        # golden tourne hors serveur, ce bloc n'existe jamais pour lui.
        n_plants = sum(1 for p in plants if not p.get("dead"))
        perf = perf_block(getattr(self, "_last_ms_tick", None), n_plants,
                          getattr(self, "_emission", None))
        snap = {"week": week, "week_in_year": week_in_year,
                "year": (week - 1) // 52 + 1, "season": saison,
                "player": {"vigueur": st["courante"],
                           "vigueur_max": V.vigueur_max(gs, player),
                           "corps": bloc_corps(gs, player),   # en mots (0.6.50)
                           "seeds": seeds,
                           **({"seeds_faibles": vieilles} if vieilles else {}),
                           # LAMES BORNÉES ② (0.6.39) : verbes INTERNES (`tailler`)
                           # retirés des 4 listes joueur — il n'a plus que `couper`.
                           # GESTES DE MAIN ② (0.6.40) : idem `arracher`/`deraciner`,
                           # servis par `tirer` ; `pincer`+`tirer` en famille `main`.
                           "gestes_debloques": gestes_joueur(gestes_ouverts),
                           "debloques_recents": gestes_joueur(recents),
                           "gestes_pressentis": gestes_joueur(
                               bloc_pressentis(gs, player)),
                           "familles": FAMILLES_MAIN,
                           # Palette & tiroir ② (0.6.13) : natures de mulch dont le stock
                           # couvre AU MOINS un geste `pailler`. Une LISTE DE NOMS, jamais
                           # la quantité (philo #5 : pas de chiffre) — la vue estompe les
                           # autres. `gs.get` et non `mulch_stock(gs)` : lecture PURE, on ne
                           # crée pas la jauge en la regardant (golden neutre).
                           # … et, pour chaque graine en banque, le NOM D'ESPÈCE (celui
                           # des plantes du snapshot) : la vue y retrouve la teinte de
                           # l'espèce pour dessiner la graine. Clé hors catalogue → omise.
                           "graines_espece": {sp: PLANT_CATALOGUE[sp].__name__
                                              for sp in seeds if sp in PLANT_CATALOGUE},
                           "paillis_dispo": sorted(
                               nat for nat, q in (gs.get("mulch_stock") or {}).items()
                               if q >= PAILLAGE_DOSE),
                           "palette": palette_layout,
                           "appris": signes_appris(gs, player),
                           "vision": bloc_vision(gs, player),
                           # Fenêtre météo ③ (0.6.28) : `fenetre_meteo`, `girouette`,
                           # `anemometre` — booléens, lecture pure des marqueurs.
                           # Outils incarnés ① (0.6.30) : `outils` = les outils possédés
                           # (id, lieu, position MONDE, provenance, gestes) ; `gestes_outil`
                           # = {verbe: outil tenu exigé}, statique. Savoir (gestes_debloques)
                           # et outil en main restent deux informations distinctes.
                           "outils": bloc_outils(gs, player),
                           # Inventaire ① (0.6.36) : cases d'inventaire à dessiner.
                           "capacite_outils": capacite(gs, player),
                           # Intérieur appentis ① (0.6.43) : possédé SANS objet incarné
                           # (tuteurs, girouette), en NOMS — la pièce de face les dessine.
                           "materiel_possede": possedes_sans_objet(gs, player),
                           "gestes_outil": OUTIL_DU_GESTE,
                           # LAMES BORNÉES ② (0.6.39) : `gestes_outils` = {verbe:
                           # [outils…]} et `bornes_outils` = {outil: bornes}, statiques.
                           # `gestes_outil` GARDÉ (verbe → 1ᵉʳ outil) pour la vue d'avant ③.
                           **BLOC_LAMES,
                           **BLOC_MAIN,   # GESTES DE MAIN ② : `bornes_main` (0.6.40)
                           "appentis": bloc_appentis(gs, player),   # ③ (0.6.32), en mots
                           "atelier": bloc_atelier(gs, player),     # atelier bâti ① (0.6.41)
                           "etabli": bloc_etabli(gs, player),       # intérieur atelier ① (0.6.45)
                           "mains": bloc_mains(gs, player),         # mini-jeux ① (0.6.46)
                           "tonnes": bloc_tonnes(gs, player),       # tonne à eau ① (0.6.49)
                           "reserve": bloc_reserve(gs, player), "places_de_brin": PLACES_DE_BRIN,
                           "boite": BAL.bloc_boite(gs, player),     # ④ (0.6.33)
                           **bloc_instruments(gs, player)},
                "perf": perf,
                "plants": plants, "sprites": sprites, "foragers": foragers,
                "carpophores": carpophores,
                "structures": structures, "supports": supports,
                "litiere": cartes["litiere"], "alarme": cartes["alarme"],
                "weather": weather, "temperature": cartes["temperature"],
                "condensation": cartes["condensation"],
                "epaisseur": cartes["epaisseur"],
                "altitude": cartes["altitude"],
                "eau_surface": cartes["eau_surface"],
                "marais": cartes["marais"],
                "couverture": cartes["couverture"],
                "paillage": cartes["paillage"],
                "allelopathie": cartes["allelopathie"],
                "inoculum": cartes["inoculum"],
                "eau_haut": cartes["eau_haut"],   # couleur de la terre (0.6.52)
                "couvert_pose": cartes["couvert_pose"],
                "ombre_pose": cartes["ombre_pose"],
                "ciel": ciel,
                "traces_sol": traces_par_tuile(gs), "sol_sec": sol_sec_par_tuile(cartes["eau_haut"]),
                "volants": volants(gs), "habitats_auxiliaires": habitats_auxiliaires(gs),
                "containers": self._containers_snapshot(gs, saison)}
        # OVERDOSE (sol qui respire ⑥) : les phrases de TOUS les êtres, à chaque
        # snapshot, le temps de l'effet. Clé ABSENTE sinon (coût nul hors overdose).
        voix = bloc_voix(gs, player, sprites, foragers, carpophores)
        if voix is not None:
            snap["voix"] = voix
        # Ceinture périphérique (PÉRIPHÉRIE ⑦, D73) : bloc OPT-IN de 4 secteurs
        # (`ceinture_block`, cf. peripherie_route). Présent UNIQUEMENT quand le
        # monde porte une ceinture → un monde sans périphérie (smoke, bancs
        # thématiques) émet un snapshot bit-pour-bit inchangé et la vue retombe sur
        # `DecorLayer.BuildProfile(seed)`. C'est ce bloc qui fait de `DecorLayer` un
        # CONSOMMATEUR au lieu d'un générateur (D92 refermée par le haut). PURE
        # lecture d'un état déjà tické (repousse/ouvrages/érosion) → golden NEUTRE.
        ceinture = ceinture_block(gs)
        if ceinture is not None:
            snap["ceinture"] = ceinture
        if "trous" in gs:   # où l'on peut demander une `coupe` (lire sous terre ③, 0.6.64)
            snap["trous"] = trous_du_snapshot(gs)
        if "tas_de_terre" in gs:   # où `porter_terre` peut puiser (0.6.69)
            snap["tas_de_terre"] = tas_du_snapshot(gs)
        if sous_sol:   # après les plantes : leurs racines font naître les cellules
            snap["sous_sol"] = bloc_sous_sol(gs)
        # Jardinier automate (sprint jardinier_auto ⑥) : bloc OPT-IN. Présent UNIQUEMENT
        # quand un automate est actif → un snapshot F5 ordinaire (sans automate) est
        # bit-pour-bit inchangé (la vue existante ne voit jamais la clé). PURE lecture
        # de la trace/objectifs déjà écrits par la boucle (hors tick) → golden NEUTRE.
        if getattr(self, "_automate", None) is not None:
            snap["automate"] = self.automate_block(gs)
        snap["caracteres"] = TABLE_CARACTERES   # D139 ④ : table constante, une fois par snapshot
        if delta is not None:
            snap["delta"] = delta.fin()   # {complet, disparues} (pont_delta)
        return snap

    def _containers_snapshot(self, gs: dict, saison: str) -> list:
        """Conteneurs posés par le joueur (pots/bacs ④, 0.5.7). Index implicite =
        position dans la liste = `target.container` des gestes. Format par conteneur :
        identité (id/kind/substrat/mobile/fond_ouvert), position monde (x_cm/y_cm,
        que `deplacer_pot` change → la vue replace le pot), géométrie (rows/cols,
        volume — pilote l'effet nain) ; `plants` = la/les plante(s) du mini-sol en
        forme COMPACTE (espèce/position/structure/fruits/symptômes — assez pour la
        future vue ⑥) ; `eco_summary` = scalaires HUD au plot (0,0) du mini-sol
        (humidité/NPK/pH/microbiome/structure). PURE lecture (`gs["containers"]` déjà
        tické par la boucle 17b) → golden NEUTRE : le smoke ne pose aucun conteneur,
        la liste est VIDE → bloc `[]`. Index = `target.container` (cf. routeur)."""
        out = []
        for ctn in gs.get("containers", []):
            eco = ctn.eco
            cplants = []
            for p in ctn.plants:
                pd = {"species": p.plant_class.__name__, "name": p.name,
                      "x_cm": p.x_cm, "y_cm": p.y_cm,
                      "stage": p.current_stage, "stage_name": p.stage.name,
                      "height_cm": p.current_height,
                      "dead": not p.is_alive,
                      "segments": self._segments_vue.segments(p.segments)}
                if p.is_alive:
                    # Vitalité continue (0.5.28, miroir du vivant en pleine terre) :
                    # même descripteur global d'usure pour la plante d'un conteneur.
                    pd["vitalite"] = round(p.vitalite, 3)
                    pd["etat"] = p.etat
                    pd["feuillage_bilan"] = round(p.feuillage, 3)   # bilan (⑥, 0.6.21)
                    pd["reserves"] = round(p.reserves, 3)
                    pd["cause_bilan"] = voix_cause(p)   # stress au bilan ⑤ (0.6.24)
                    pd["nourriture"] = nourriture_pot(p, eco)   # sous-sol commun ⑤ (0.6.51)
                    marquer_eau_pot(pd, p)   # trois profondeurs ⑤ (0.6.52)
                    pd["leaf_symptoms"] = semiologie.leaf_symptoms(p, eco, saison)
                    pd["posture_thermique"], pd["palier_thermique"] = etat_thermique(p, eco)
                    pd["plage_thermique"] = plage_thermique(p)   # survol G (debug, ⑤)
                    # Caractères vivants ⑤ : mêmes signes qu'en pleine terre (format complet).
                    pd["signes_car"] = signes_constants(p)
                    pd["rejets"] = rejets(p)
                    pd["sans_graines"] = sans_graines(p)
                    pd["fecondation"] = fecondation_pont(p)
                    pd["fruits"] = [{"segment": f.segment_id, "maturite": f.maturite,
                                     "masse": f.masse, "nombre": f.nombre}
                                    for f in p.fruits]
                cplants.append(pd)
            out.append({
                "id": ctn.container_id, "kind": ctn.kind,
                "substrat": ctn.substrat, "volume": ctn.volume_litres,
                "x_cm": ctn.x_cm, "y_cm": ctn.y_cm,
                "mobile": ctn.mobile, "fond_ouvert": ctn.fond_ouvert,
                # Départ du jardin ④ (0.6.25) : pot DANS la maison (semis d'intérieur,
                # lumière de fenêtre, pièce tempérée — `world/interieur.py`).
                "interieur": est_interieur(ctn.x_cm, ctn.y_cm, gs.get("house")),
                "rows": ctn.rows, "cols": ctn.cols,
                "plants": cplants,
                "eco_summary": {
                    "humidite": round(eco.humidite.at_plot(0, 0), 4),
                    "n": round(eco.n.at_plot(0, 0), 4),
                    "p": round(eco.p.at_plot(0, 0), 4),
                    "k": round(eco.k.at_plot(0, 0), 4),
                    "ph": round(eco.ph.at_plot(0, 0), 4),
                    "microbiome": round(eco.microbiome.at_plot(0, 0), 4),
                    "structure": round(eco.structure_sol.at_plot(0, 0), 4)},
            })
        return out
