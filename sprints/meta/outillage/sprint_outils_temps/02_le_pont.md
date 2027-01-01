# 02 — Commander, noter, rejouer (EX-20, EX-30)
Lire `00_etat.md`, la conception et le compte rendu du 01.

1. **Commande `temps`**, mixin neuf dans `tools/simserver/` : `commander`, `rendre`, `lire`. Formes exactes dans « Interfaces des outils ». Une commande prend effet à la prochaine semaine simulée (`gs["week"]`) ; une nouvelle ferme la précédente ; deux commandes la même semaine, la dernière remplace. Une valeur hors bornes ou mal nommée : `ok: false`, rien ne bouge.
   Bornes : air −25 à 45 °C, humidité 0 à 1, vent 0 à 1,5, pluie 0 à 120 mm.
2. **Mode d'essai** (DEC-27) : option d'`init` `essai_temps`, vraie ou fausse, absente = fausse. Sans elle, `commander` et `rendre` sont refusées avec leur raison.
3. **Le ciel tout de suite** : la réponse porte `weather` et `ciel`, calculés pour la semaine qui vient, dans le format du snapshot. Partager le code de `serialize.py`, ne pas le recopier.
4. **Snapshot** : `weather` gagne `humidite_air` et `pluie_mm` ; clé `temps_commande`, absente sans commande en cours.
5. **Rejouer** : option d'`init` `temps_commandes`, la liste rendue par `lire`. Elle redonne la partie. Elle demande aussi `essai_temps`.
6. **Maîtrise** (DEC-24) : un temps commandé compte comme un naturel. La maîtrise du temps vient des lignes du journal (`CONCEPT_PAR_STAGNATION`, `sim/maitrise_detection.py`) : vérifier qu'aucun filtre ne s'interpose, ne rien ajouter si ça marche.
7. Annonces : tant que la commande dure, la fenêtre du ciel l'annonce pour les semaines à venir. C'est vrai, donc voulu. Une fois le temps rendu, elle annonce la nature.
8. Numéro de version du pont, et sa note dans `version.py`.

## Critères
EX-18, EX-19, EX-20, EX-29, EX-30. Golden inchangé. Un test interne : refus sans mode d'essai, commande remplacée, rendue, rejouée ; le passé d'une partie ne change pas quand on commande la suite.
