"""
SYMBIOSE — tests/test_croissance.py
Golden de la DYNAMIQUE INERTE de croissance procédurale (D29 réorienté,
tronçon 1). Distinct du golden ÉCOLOGIQUE (`tests/test_golden.py`) : ici on
vérifie le COMPORTEMENT de la structure de segments (sim/growth.py), pas un
hash de trajectoire.

À ce tronçon la structure est INERTE : elle pousse à côté, personne ne la lit
(height_at vient des stades) → le golden écologique doit rester INTACT. Ce test
exerce directement `grow_plant` sur des plantes isolées (pas besoin de l'engine)
et couvre les 5 contrats du kickoff §C :

  1. naissance     — 1 segment apex au collet ;
  2. croissance    — la structure grandit, l'apex DOMINE (peu de latéraux) ;
  3. débourrement  — décapité, des latéraux naissent puis la dominance tient ;
  4. bornage       — sur un long horizon, len sature ≤ MAX_SEGMENTS, du bois
                     tombe, jamais 0 (run éternel) ;
  5. déterminisme  — même seed + même position → structures identiques.

> Scindé (D97) : cette entrée orchestre le paquet `tests/croissance/`, un module par mécanique,
> même ordre, même compteur `harness._results`, aucun cas retiré.

Usage (depuis data/code/) :
  python3 -m tests.test_croissance
"""
from tests.croissance import harness
from tests.croissance.structure import (test_naissance, test_croissance_dominance,
                                        test_debourrement, test_bornage, test_determinisme,
                                        test_serialisation_structure)
from tests.croissance.empreinte import (test_allure_tomate, test_allure_determinisme,
                                        test_temoin_non_migre, test_allure_pommier,
                                        test_allure_pommier_determinisme)
from tests.croissance.seam import (test_seam_ecimage, test_seam_doux, test_seam_collet_protege,
                                   test_seam_determinisme)
from tests.croissance.epaisseur import (test_taper_amincissement_monotone, test_taper_tronc_borne,
                                        test_taper_determinisme)
from tests.croissance.arbres import (test_bouleau_d91_migre, test_gravitropic_droop_helper,
                                     test_feuillus_d91_migres, test_feuillus_d91_determinisme,
                                     test_atypiques_d91_migres, test_atypiques_d91_determinisme,
                                     test_sapin_fleche_etroit, test_aulne_role_hydro_preserve)


if __name__ == "__main__":
    print("=" * 60)
    print("SYMBIOSE — Croissance procédurale (D29 réorienté, tronçons 1-6)")
    print("=" * 60)
    test_naissance()
    test_croissance_dominance()
    test_debourrement()
    test_bornage()
    test_determinisme()
    test_allure_tomate()
    test_allure_determinisme()
    test_seam_ecimage()
    test_seam_doux()
    test_seam_collet_protege()
    test_seam_determinisme()
    test_temoin_non_migre()
    test_allure_pommier()
    test_allure_pommier_determinisme()
    test_taper_amincissement_monotone()
    test_taper_tronc_borne()
    test_taper_determinisme()
    test_bouleau_d91_migre()
    test_gravitropic_droop_helper()
    test_feuillus_d91_migres()
    test_feuillus_d91_determinisme()
    test_atypiques_d91_migres()
    test_atypiques_d91_determinisme()
    test_sapin_fleche_etroit()
    test_aulne_role_hydro_preserve()
    test_serialisation_structure()

    print("\n" + "=" * 60)
    passed = sum(1 for _, ok in harness._results if ok)
    total = len(harness._results)
    print(f"RÉSULTAT : {passed}/{total} vérifications passées")
    print("=" * 60)
    raise SystemExit(0 if passed == total else 1)
