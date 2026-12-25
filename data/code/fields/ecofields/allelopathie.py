"""
SYMBIOSE — fields/ecofields/allelopathie.py
Allélopathie racinaire : calcul PUR de la DÉCROISSANCE du champ de sol
`allelopathie ∈ [0, ALLELO_MAX]` (concentration agrégée d'allélochimiques par plot).

Acteur du sprint ALLÉLOPATHIE (CONCEPTION_ALLELOPATHIE §A). Isolé de `container.py`
(le fichier le plus dense du dépôt) sur le modèle de `mycelium.py`/`ph.py` : le
conteneur n'expose qu'une fine méthode `tick_allelopathie` qui délègue ici.
Fonction pure, zéro RNG, zéro log — déterminisme philo #3. S'y ajoute la lecture
qu'en fait une plante sous ses racines (`allelopathie_sentie`).

Le champ est ALIMENTÉ ailleurs (par `inject_field variable="allelopathie"`, routé
générique via `get_field` — même chemin que l'azote de l'ortie) : ce module ne fait
QUE le décliner. Décroissance LABILE (tronçon ① — l'accumulation autotoxique est le
tronçon ④, un autre champ) :

    detox      = ALLELO_DECAY_MICROBE · min(1, microbiome[r,c] / MICROBE_RHYTHM_REF)  (sol vivant)
    a         *= (1 − ALLELO_DECAY_BASE − detox)                      (perte fractionnelle)
    a          = 0  si a < ALLELO_FLOOR                               (snap fin de traîne)

La molécule s'estompe spontanément (hydrolyse/lessivage, ALLELO_DECAY_BASE) et PLUS
VITE là où le sol est vivant (microbiome élevé le dégrade — interconnexion). Au
tronçon ① PERSONNE ne lit `allelopathie` (germination ②, croissance ③ branchées plus
tard) → aucun effet écologique en retour ; comme `allelopathie = 0` au repos et
qu'aucune espèce n'a encore `allelopathie_emission > 0` (tronçon ⑤), le golden vise
BIT-IDENTIQUE.
"""

from __future__ import annotations

from fields.sous_sol import moyenne_racines
from .constants import (ALLELO_DECAY_BASE, ALLELO_DECAY_MICROBE, ALLELO_FLOOR,
                        MICROBE_RHYTHM_REF)

# Âge à partir duquel un pied est « installé » pour la terre lasse, en années.
ADULTE_ANS = 1.0


def tick_allelopathie(eco) -> None:
    """Décline `eco.allelopathie` (perte spontanée + détox microbienne). Borné ≥ 0
    par le GridField ; snap à 0 sous ALLELO_FLOOR. À appeler dans la zone décompo/sol
    de la boucle (avant la diffusion). Champ nul au repos ⇒ no-op ⇒ golden NEUTRE."""
    allelo = eco.allelopathie
    for r in range(eco.rows):
        for c in range(eco.cols):
            a = allelo.at_plot(r, c)
            if a <= 0.0:
                continue
            detox = ALLELO_DECAY_MICROBE * min(1.0, eco.microbiome.at_plot(r, c) / MICROBE_RHYTHM_REF)
            a *= max(0.0, 1.0 - ALLELO_DECAY_BASE - detox)
            allelo.set(r, c, 0.0 if a < ALLELO_FLOOR else a)


def allelopathie_sentie(plante, eco) -> float:
    """Allélopathie EFFECTIVE (ambiante + fatigue du sol si l'espèce est l'émettrice
    récurrente) que `plante` rencontre sous ses racines, denses au pied, tuiles voisines
    comprises. Rien sous une allée. Lue par la croissance et par la voix.

    La TERRE LASSE (`autotox`, ce que l'espèce laisse derrière elle) gêne les jeunes : c'est elle
    qui empêche de replanter au même endroit. Un pied installé de thym, de lavande, de menthe ou
    d'armoise ne la sent plus (`lasse_adulte` faux dans la fiche) : ces plantes tiennent des années
    à leur place. Il sent toujours le reste, noyer et voisines compris (relève des vivaces)."""
    espece = plante.plant_class
    if not espece.lasse_adulte and plante.age_years >= ADULTE_ANS:
        return moyenne_racines(plante, eco, lambda chez, r, c: chez.allelopathie.at_plot(r, c))
    return moyenne_racines(plante, eco, lambda chez, r, c: chez.allelo_effectif(r, c, espece))
