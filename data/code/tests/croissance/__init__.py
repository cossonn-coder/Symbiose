"""
SYMBIOSE — tests/croissance/
Paquet des suites CROISSANCE (D29), éclaté de l'ex-monolithe `tests/test_croissance.py`
(424 LDC, zone rouge, D97) sur le modèle de `tests/peripherie/`. L'entrée reste
`tests/test_croissance.py`, qui joue les mêmes cas dans le MÊME ordre : aucun cas retiré.

Un module par mécanique :
  - `harness.py`   — compteur de résultats, graine, place, mesures de structure ;
  - `structure.py` — naissance, dominance, débourrement, bornage, déterminisme, JSON ;
  - `empreinte.py` — hauteur et couronne dérivées de la structure (tomate, pommier, témoin) ;
  - `seam.py`      — `atteindre_segment`, l'unique porte des coupes ;
  - `epaisseur.py` — amincissement et borne du bois ;
  - `arbres.py`    — les arbres migrés (D91).
"""
