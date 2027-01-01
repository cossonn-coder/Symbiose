# 01 — Des voix justes (EX-23)
Lire `00_etat.md` et la conception. Code : `sim/voix_etres.py`, `sim/voix_etres_corpus.py`.

1. **Soif** : `besoins_plante` lit `drought_memory`, une mémoire lente. Le port lit `semiologie.secheresse`, l'eau reçue dans la semaine. Prendre ce signe ; garder la mémoire seulement si elle dit plus fort. Une plante que la vue montre flétrie dit « soif », même si trois autres besoins la dépassent (`MAX_PHRASES`). Trouver au code le seuil où la vue la dessine flétrie, et s'y accrocher.
2. **Noyade, ombre, et les autres** : comparer chaque besoin au signe de `semiologie` du même nom. Un écart du même genre se corrige ; sinon une ligne dans le compte rendu.
3. **Faim des bêtes** : « nourriture rare » vient d'`activite` du sprite, sous `NOURRITURE_SUFFISANTE` (`sim/signes_corpus.py`). `besoins_bete` lit `field.faim`. Une bête dite « rare » ne doit jamais tomber sur la phrase « bien ». Les butineurs lisent presque toujours « rare » (médiane 0,07) : ils diront donc presque toujours leur faim. C'est cohérent ; ne pas changer les bornes.
4. **Articles** : le corpus insère les noms sans article. Ajouter une table espèce → article défini, à côté du corpus, élision comprise (« l'ortie »). `{voisin}` reçoit « le chêne » en milieu de phrase, `_majuscule` fait le reste. Un test parcourt tout le catalogue : une espèce neuve sans article échoue. Les bêtes ont déjà le leur (`NOMS_BETES`) ; le vérifier. Attention au nom avec majuscule dans le catalogue.
5. Mettre à jour l'en-tête du corpus, qui dit encore « SANS article ».

## Critères
EX-23. Golden inchangé. `test_vision`, `test_voix_attente`, `test_infobulle_vivant` verts ; une attente changée se dit.
Ne pas toucher à `drought_memory` : le moteur s'en sert.
