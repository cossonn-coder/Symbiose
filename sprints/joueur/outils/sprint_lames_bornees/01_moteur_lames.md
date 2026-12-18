# ① Moteur — les lames ont des bornes, le moteur nomme la coupe

Conception : `docs/joueur/outils/conception_bornes_outils.md` §1-§2. Python seul (`data/code/`).
Golden **intact** (`bce813af…`, `python3 -m tests.test_golden` depuis `data/code/`) — le golden
tourne sans joueur, rien ici ne doit le toucher. Pas de DeepSeek. Ne JAMAIS lancer
`test_epaisseur_500ans`. Ne rien supprimer (tests et bancs s'ADAPTENT, ne se jettent pas).

## Contexte vérifié au code (2026-12-18)
- Registre `OUTILS` (`sim/outils.py`) : `secateur.gestes = ("couper","tailler","bouturer")`.
  `OUTIL_DU_GESTE` (l.201) = verbe → UN outil, dérivé du registre. Lecteurs :
  `sim/outils_objets.py` (`armer`, `refus_outil`, `noter_usage`, `ramasser_pour`),
  `sim/outils_usure.py` (`_objet_du_geste`, `facteur_vigueur`, usure par verbe l.57),
  `tools/simserver/serialize.py:617` (exposé au pont — tronçon ②, ne pas casser le snapshot ici :
  si le type change, garder la sérialisation fonctionnelle, ② la finalise).
- Façade `tailler(gs, player, plant, eco, *, cible, segment_id, garder_bois)`
  (`sim/actions/gestes.py:350`) : coût `cout_action(...,"tailler",...)`, `atteindre_segment`,
  `noter_perte_couronne`, bois en litière ou fagot. Le pont `couper` brut
  (`tools/simserver/plante_route.py:101`) appelle `tailler(cible="apex")`.
- Diamètre : `segment.thickness_cm`. Chaîne : `sim/actions/deblocage.py:91-92`
  (`couper ← posseder_secateur`, `tailler ← couper`). Coûts : `sim/actions/couts.py`
  (`FAIBLE 5 / MODERE 15 / ELEVE 30 / TRES_ELEVE 60`, l.58-59 et 123-124).
- Catalogue (`sim/catalogue.py`) : un outil `offre: True` est commandable (colis).
- Automate : `tools/jardinier_auto/execution.py:117` appelle `ACT.tailler(..., cible="apex")`.

## À faire (intention ; le placement fin est à toi, vérifié au code)
1. **Registre** : ajouter `coupe_branches` et `scie` (catalogue, `offre: True`, `en_main: True`,
   pièces `lame/manche/metal`, coûts placeholders ~40 et ~45). Ajouter une clé générique
   `bornes` aux outils de coupe : sécateur `diam_max_cm 2.0`, coupe-branches `4.5`, scie sans
   plafond (+ un diamètre de référence d'effort, placeholder 15 cm). Structure GÉNÉRIQUE (les
   autres outils l'adopteront plus tard — ne pas les remplir).
   Sécateur : `gestes = ("couper", "bouturer")`.
2. **Un verbe, plusieurs outils** : `couper` doit pouvoir être servi par n'importe quelle lame.
   L'outil qui sert = la lame EN MAIN ; à défaut, `armer`/`refus_outil` prennent une lame portée
   (ordre du registre). Généraliser l'index verbe → outils sans casser les verbes mono-outil
   (tous les lecteurs ci-dessus, usure comprise : c'est la lame utilisée qui s'use).
3. **Façade de coupe** (nouvelle, dans le module des gestes, ou adaptation de `tailler`) :
   `couper(gs, player, plant, eco, *, segment_id, garder_bois)` :
   - outil = la lame qui sert (monde sans outils incarnés / dispense : se comporter comme le
     sécateur d'aujourd'hui SANS borne, pour ne rien casser des bancs et façades opt-in) ;
   - **borne** : `thickness_cm` du segment > `diam_max_cm` → refus AVANT toute dépense, avec une
     raison lisible (« trop gros pour le sécateur ») et un code de refus `borne` exploitable au
     pont ;
   - **coût** = coût de base × facteur de travail `diam / capacité` borné [FAIBLE, TRES_ELEVE],
     puis les allègements existants (maîtrise, usure) ;
   - effet = celui de `tailler` (seam, souche, bois/fagot) — réutiliser, ne pas dupliquer ;
   - **nom** : `DIAM_TAILLE_CM = 2.0` → « taillé » si ≤, « coupé » sinon ; consigner le nom comme
     action (`marquer_action` de `tailler` ou `couper`) et créditer la maîtrise « taille » dans les
     deux cas (vérifier où la maîtrise est créditée par verbe et s'y brancher sans doublon).
   `tailler` reste une façade interne valide (automate, bancs) ; décide s'il délègue à `couper`
   avec le sécateur — mais l'automate qui taille des apex fins ne doit pas régresser.
4. **Déblocage** : `couper` su dès qu'une lame est possédée (`posseder_secateur` OU
   `posseder_coupe_branches` OU `posseder_scie`). `tailler` ne gate plus rien côté joueur ;
   garder une entrée cohérente si d'autres modules la lisent (grep).
5. **Textes** : `sim/geste_corpus.py` « couper » n'est plus le « geste brut ancêtre de la
   taille » : réécrire (couper = trancher avec la lame adaptée ; taille = le résultat fin).
   Fiches/voix des deux outils neufs si le registre d'objets d'encyclopédie l'exige (grep
   `fiche`, `greffoir`). Commentaires `couts.py` alignés.
6. **Tests** : nouvelle suite `tests/test_lames_bornees.py` — sécateur refuse un segment > 2 cm
   sans dépense ; coupe-branches l'accepte ; scie coupe le tronc d'un pommier mûr ; nom taillé/
   coupé ; coût croît avec le diamètre et baisse avec un outil plus capable ; usure sur la lame
   utilisée ; `couper` débloqué par chacune des trois lames. Adapter les tests existants qui
   supposaient `sécateur → couper → tailler` (`test_deblocage`, `test_outils_objets`,
   `test_acquisition_outils`, `test_catalogue_objets`, bancs `gestes_lisibles`/`acces_gestes`).

## Ne PAS faire
- Toucher aux gestes de main (`pincer`, `arracher`, `deraciner`) : sprint B.
- Remplir les bornes d'autres outils. Toucher au C#. Monter la version de pont (②).

## Fin de tronçon
Golden identique, suites ciblées vertes, `tools/compte_ldc.py` sur les fichiers touchés,
`00_etat.md` mis à jour (constat + écarts éventuels pour ②), commit.
