# ③ Hôtes d'hiver, contre-coûts, couper une hampe (sprint NIDS POLLINISATEURS, D177)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier, `docs/faune/pollinisation/conception_nids_pollinisateurs.md`
§4.3 (chrysalides) et §4.4. Moteur seul. Golden : **re-figé si dérive**, et seulement sur les canaux ci-dessous
(papillon/chenille, coccinelle, chrysope, limace, inoculum) — sinon s'arrêter et comprendre.

## Objectif
Laisser les hampes a des bénéfices (chrysalides, auxiliaires qui hivernent) ET un prix (maladies, limaces).
Couper une hampe donne de la matière et tue ce qu'elle abrite.

## À faire
1. **Chrysalides du papillon** : réutiliser la mécanique de couvain du ② pour le pont chenille → papillon existant
   (`fields/lifecycle.py`, vérifier) : en fin de saison, une part des chenilles nourries des **Apiacées** (carotte)
   hiverne en chrysalide sur les hampes d'Apiacées voisines (`hampe.couvain["papillon"]`) ; au printemps elles
   émergent en papillons sur place. Hampe retirée → chrysalides perdues.
2. **Hivernage coccinelle / chrysope** : léger bonus d'habitat (décorateur sur leur `habitat_fn`, patron
   `avec_nichoirs`) près des hampes, **seulement au sortir de l'hiver** (premières semaines de leur fenêtre).
3. **Contre-coûts** :
   - **inoculum** : une hampe née d'une plante infectée (`infection_memory`) garde une part de l'inoculum (au lieu de
     tout déposer à la mort) et la rend au printemps au plot, dans le bucket **famille** de `eco.inoculum` (vérifier
     l'API `deposit`). Lecture déjà branchée par la mémoire d'inoculum existante ;
   - **limaces** : léger bonus d'habitat `limace` au pied des hampes (même décorateur).
4. **Couper une hampe** : étendre le geste `couper` (`sim/actions/coupe.py`) à une hampe ciblée (par position, la
   vue enverra la cible). Coût Vigueur FAIBLE (`sim/actions/couts.py`). Effet : la hampe disparaît, sa matière va
   en litière/paillage au plot (carbone), son couvain et ses chrysalides sont **perdus**. Le bilan renvoyé le dit en
   mots. Pont : cible `hampe` relayée (+1 patch sur la version COURANTE, cf. ①).
5. **Tests** : `tests/test_hampes_hiver.py` — chrysalides sur hampe de carotte → papillons au printemps, coupée → non ;
   bonus coccinelle/chrysope au printemps seulement ; hampe infectée → inoculum de famille au printemps ; couper
   une hampe → litière + couvain perdu, Vigueur payée ; autres guildes intactes.

## Ne PAS faire
- Pas d'espèce nouvelle (machaon, guêpes, mésange… sont en dette). Pas de C#. Pas de nichoir en cannes (④).
- Ne pas lancer `test_epaisseur_500ans`.

## Vérifier
`python3 -m tests.test_golden` (hash inchangé ou re-figé avec dérive expliquée) ; suites population/gestes vertes ;
perf `[VM, n=…]` ; `tools/compte_ldc.py`. Mettre à jour `00_etat.md`.
