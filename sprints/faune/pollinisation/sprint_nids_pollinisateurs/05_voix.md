# ⑤ Voix — encyclopédie, carnet, page secrète, ledger (sprint NIDS POLLINISATEURS, D177)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier, `docs/faune/pollinisation/conception_nids_pollinisateurs.md`
§5, et `docs/narration/voix/conception_voix_narratives.md` (les cinq dispositifs, §1 ledger, §5 `CONCEPT_DE`, §6
fiches à 3 niveaux, §7 pages). Moteur (corpus) seul. Golden **INCHANGÉ** (les voix ne lisent que des événements).

## Objectif
Le joueur apprend par les voix ce que font les tiges sèches, sans qu'on le lui dise trop tôt.

## À faire
1. **Ledger (événements)** — `sim/evenements.py` : naissance d'une hampe (espèce), chute, couvain perdu à la coupe
   (osmie / chrysalides), première émergence d'osmies sur un nichoir ou une hampe, nichoir en cannes posé.
   Vérifier au code d'où ces événements doivent partir (sites du ① au ④) et le format existant.
2. **Carnet** — `sim/carnet.py` : concept neuf **`nidification`** dans `CONCEPT_DE`. Voix à la première personne :
   descriptif d'abord (« Moins d'osmies ce printemps du côté que j'ai nettoyé. », « Des bouchons de terre au bout
   des cannes. »), interprétatif au palier de maîtrise du concept (« Leurs larves dormaient dans les tiges que j'ai
   coupées. »). Pas de chiffre.
3. **Encyclopédie** — `fields/faune_encyclo.py` et `sim/encyclopedie_corpus/` : osmie et bourdon niveau 3 (cavités,
   terriers, le nid qui limite) ; mention de la hampe sèche dans les fiches des porteuses (carotte, molène, armoise,
   chanvre, framboisier, bambou — le bambou : ses cannes). Voix du naturaliste qui observe.
4. **Page secrète** — `sim/pages_corpus.py` : un savoir paysan sur les tiges laissées l'hiver (voix ancienne,
   courte, jamais une consigne de jeu).
5. **Tests** : les suites existantes du carnet/encyclopédie/pages restent vertes ; un test ciblé vérifie que chaque
   événement neuf produit son entrée de carnet, et que le mode interprétatif ne sort qu'au palier.

## Ne PAS faire
- Pas de narrateur omniscient, pas de consigne (« laisse les tiges »). Pas d'espèce nouvelle. Pas de C#.

## Vérifier
`python3 -m tests.test_golden` (hash inchangé) ; suites narratives vertes. Mettre à jour `00_etat.md`.
