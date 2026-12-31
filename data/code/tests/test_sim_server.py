"""
SYMBIOSE — tests/test_sim_server.py
Golden du PONT (sprint Intégration Godot ↔ Python, tranche 1).

Lance tools/sim_server.py en vrai sous-process (comme Godot le fera) et joue le
protocole v0 par les pipes. Couvre les contrats du kickoff 01_pont_minimal.md :

  1. forme        — init/step_week/snapshot répondent {"ok": true, ...} bien
                    formés, engine_version présent, monde 2 tuiles + maison ;
  2. avancement   — step_week ×4 → week passe de 1 à 5, des plantes vivantes
                    dans le snapshot ;
  3. robustesse   — ligne malformée / cmd inconnue / step avant init →
                    {"ok": false} et le serveur SURVIT (répond encore après) ;
  4. déterminisme — 2 runs même seed → réponses byte-identiques ;
  5. arrêt propre — EOF sur stdin (Godot mort sans quit) → le process meurt ;
  6. monde full   — init(config="full") (tranche 2) : layout 3×3 de main.py
                    (8 tuiles SECTORS, sols variés, origins distincts, maison
                    [600,600]→[1400,1400], 81 plantes dont la démo paillée sud),
                    config inconnue refusée ;
  7. actions v1   — (tranche 4) bloc `player` au snapshot, régen + refill de
                    saison via le tick moteur, manger/deraciner par POSITION,
                    URGENCE_MULT visible sur ecraser, refus métier
                    (applied:false) sur verbe inconnu / cible introuvable /
                    Vigueur insuffisante AVEC serveur survivant, déterminisme
                    2 runs avec les MÊMES actions. Le golden écolo, lui, ne
                    passe JAMAIS par ce serveur → intact par construction ;
  8. taille au segment — (tranche 5) `tailler` avec `target.segment` explicite
                    (la branche cliquée) : le snapshot JOINT perd exactement le
                    sous-arbre ciblé ; segment hors bornes / collet / non
                    entier → applied:false SANS coût et le serveur survit ;
                    le repli params.cible (t4) reste intact ;
  9. hints organes — (tranche 6·A) chaque plante du snapshot porte
                    foliage_density (0..1, saisonnier), organ (proxy
                    REPRO_BY_SEASON + repli DEFAUT) et organ_site
                    (terminal|lateral) ; caduc en hiver → densité 0 et
                    organ null pour tout le monde. Pur rendu, lecture seule.
 10. vie macro    — (tranche 6·B) bloc `sprites` au snapshot : par tuile et
                    par guilde, tableaux compacts [r, c, x_frac, y_frac,
                    activite] issus de peindre_presence (PUR, déterministe,
                    PERF VUE ② 0.5.45). Forme et bornes (≤ 4 points par espèce
                    et par tuile, grappe ≤ 6, lombric/pollinisateurs jamais
                    peints, fracs ∈ [0,1]),
                    démarrage à zéro (populations vides semaine 1), émergence
                    estivale, positions STABLES d'une semaine à l'autre (un
                    slot vit toujours au même point), lecture sans effet de
                    bord. Le déterminisme byte-à-byte (section 4) couvre
                    aussi ce bloc.
 12. planter·arroser — (sprint éponyme, protocole 0.3.3) gestes de milieu par
                    POSITION (x_cm/y_cm → plot-foyer côté serveur). `planter` :
                    refus espèce inconnue / lot vide / hors tuile / tuile
                    introuvable SANS coût ; banque-joueur exposée au snapshot
                    (`player.seeds`, vide à l'init, remplie à la récolte) ; un
                    dépôt réussi DÉCROÎT le lot de 1 et paie FAIBLE. `arroser` :
                    le champ humidité monte de DOSE au plot visé, coût MODÉRÉ
                    (× URGENCE_MULT en urgence), cumul PLAFONNÉ à 3.0.
                    Déterminisme byte-à-byte des deux gestes.
 11. champs debug — (tranche 6·C) commande `fields` HORS snapshot : registre
                    découvert par introspection (12 GridField d'EcoFields +
                    4 guildes), grilles par tuile row-major (rows×cols
                    cohérents, len(values) exact), guilde interrogeable
                    aussi, champ inconnu → ok:false AVEC serveur survivant,
                    avant init → ok:false, lecture pure (2 appels
                    identiques).

Mesure aussi la taille du snapshot (octets/semaine) — la donnée qui tranchera
« complet vs diffs » (cf. 00_etat.md, pas d'optimisation avant mesure).

> Refactor structurel (Sprint refactor global, SS⑤) : cette entrée orchestre
> désormais le paquet `tests/simserver/` (harness `ServerProc` partagé + un
> module par section : base, actions, taille, organes, macro, fields, planter,
> structures, morts, litiere). Même ordre d'exécution, même compteur
> `harness._results` — zéro
> check retiré. `python3 tools/sim_server.py` reste lancé en vrai sous-process.

Usage (depuis data/code/) :
  python3 -m tests.test_sim_server
"""
import sys

from tests.simserver import harness
from tests.simserver.base import test_v0_contract
from tests.simserver.actions import test_actions_v1
from tests.simserver.taille import test_taille_au_segment, test_hints_taille
from tests.simserver.organes import test_hints_organes
from tests.simserver.macro import test_vie_macro
from tests.simserver.fields import test_champs_debug
from tests.simserver.planter import test_planter_arroser
from tests.simserver.structures import test_structures, test_structure_contenu
from tests.simserver.morts import test_morts, test_pommier_fruite
from tests.simserver.litiere import test_litiere
from tests.simserver.meteo import test_meteo
from tests.simserver.conteneurs import test_conteneurs
from tests.simserver.voix import test_voix
from tests.simserver.bouture import test_bouture_pont
from tests.simserver.greffe import test_greffe_pont
from tests.simserver.palette import test_palette_pont
from tests.simserver.vent import test_vent_pont
from tests.simserver.delta import test_delta_pont
from tests.simserver.supports import test_supports_pont
from tests.simserver.noms import test_noms_francais
from tests.simserver.tiges import test_tiges_herbace
from tests.simserver.emission import test_emission_pont
from tests.simserver.panier import test_panier_offert
from tests.simserver.lames import test_lames_pont
from tests.simserver.main import test_main_pont
from tests.simserver.corps import test_corps_pont
from tests.simserver.racines import test_racines_pont
from tests.simserver.eau import test_eau_pont
from tests.simserver.air import test_air_pont
from tests.simserver.mineraux import test_mineraux_pont
from tests.simserver.reseaux import test_reseaux_pont
from tests.simserver.cycle import test_cycle_pont
from tests.simserver.trou import test_trou_pont


def main() -> int:
    test_v0_contract()       # sections 1–6 : forme, robustesse, déterminisme, arrêt, full
    test_actions_v1()        # section 7
    test_taille_au_segment() # sections 8 + 8b
    test_hints_taille()
    test_hints_organes()     # section 9
    test_vie_macro()         # section 10
    test_champs_debug()      # section 11
    test_planter_arroser()   # section 12
    test_structures()        # section 13
    test_structure_contenu() # section 13b : le bac se remplit (contenu, 0.3.8)
    test_morts()             # section 14 : squelettes exposés (0.3.6)
    test_pommier_fruite()    # section 14b : levier pommier mûr → fruits dès l'été
    test_litiere()           # section 15 : litière typée par plot exposée (0.3.7)
    test_meteo()             # section 16 : météo + carte température exposées (0.5.0)
    test_conteneurs()        # section 17 : conteneurs pots/bacs au pont (0.5.7)
    test_voix()              # section 18 : voix narratives au pont (0.5.11)
    test_bouture_pont()      # section 19 : bouturer au pont (0.5.24)
    test_greffe_pont()       # section 20 : greffer au pont (0.5.25)
    test_palette_pont()      # section 21 : palette de gestes ⑤ au pont (0.5.26)
    test_vent_pont()         # section 22 : vent au pont (jardin vivant T3, 0.5.44)
    test_delta_pont()        # section 23 : pont en delta, opt-in (leviers ④, 0.6.0)
    test_supports_pont()     # section 24 : pressentis, familles, supports, couvertures (0.6.12)
    test_noms_francais()     # section 25 : noms des espèces en français (D141, 0.6.22)
    test_tiges_herbace()     # section 26 : tiges d'herbacée au sol + composter (0.6.23)
    test_emission_pont()     # section 27 : coût d'émission du step (gels ①, 0.6.34)
    test_panier_offert()     # section 28 : option d'init panier offert (finitions ①, 0.6.38)
    test_lames_pont()        # section 29 : couper borné et nommé, lames au snapshot (0.6.39)
    test_main_pont()         # section 30 : la main tire (force) et pince (aimant) (0.6.40)
    test_corps_pont()        # section 31 : le corps du jardinier en mots (0.6.50)
    test_racines_pont()      # section 32 : nourriture, parcelles, sous-sol (0.6.51)
    test_eau_pont()          # section 33 : l'eau en part de réserve, la soif (0.6.52)
    test_air_pont()          # section 34 : genres de temps, sans_abri, drainer, dériver (0.6.54)
    test_mineraux_pont()     # section 35 : N, P, K sous le haut, racines, pourpre (0.6.55)
    test_reseaux_pont()      # section 36 : réseaux de champignons, ce que la bêche coupe (0.6.56)
    test_cycle_pont()        # section 37 : vivace, annuelle ou bisannuelle (0.6.60)
    test_trou_pont()         # section 38 : ce que le trou laisse voir (0.6.64)

    # --- bilan ----------------------------------------------------------------
    n_fail = sum(1 for _, ok in harness._results if not ok)
    print(f"\n[test_sim_server] {'PASS' if n_fail == 0 else 'FAIL'} — "
          f"{len(harness._results) - n_fail}/{len(harness._results)} checks verts")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
