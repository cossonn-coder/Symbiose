# ④ Bambou → cannes → nichoir en cannes (sprint NIDS POLLINISATEURS, D177)

Lire d'abord : `CLAUDE.md`, `00_etat.md` de ce dossier, `docs/faune/pollinisation/conception_nids_pollinisateurs.md`
§4.5, et `docs/joueur/outils/conception_outils_incarnes.md` §4.3 (Atelier qui construit). Moteur + pont, pas de C#.
Golden **INCHANGÉ** (le golden n'appelle aucun geste ni aucune construction).

## Objectif
Le joueur coupe du bambou, rapporte des cannes, construit à l'Atelier un nichoir en cannes et le pose au jardin.
Le nichoir offre des cavités à l'osmie et garde son couvain, comme une hampe, sans jamais tomber.

## À faire
1. **Cannes** : couper un chaume de bambou vivant (`sim/actions/coupe.py`, la lame borne déjà le diamètre) ajoute
   des **cannes** au stock de l'appentis (`sim/appentis.py`, patron du bois et de l'osier ; vérifier comment le
   stock est tenu et lu par le pont). Le chaume coupé ne laisse pas de hampe (il est emporté).
2. **Recette `nichoir_cannes`** dans `sim/atelier_construire.py` (`RECETTES`) : assez de cannes + Vigueur (payée en
   entier ou refus sans coût, patron existant) → un nichoir **possédé**, à poser. Mêmes portes de refus que les
   autres recettes (pas d'atelier bâti, matière insuffisante).
3. **Pose** : geste de pose sur un plot (patron `poser_perchoir` de `sim/actions/supports.py`, ou structure
   `Structure(kind="nichoir_cannes")` dans `eco.structures` — choisir selon ce qui se lit déjà dans le NID du ②).
   Le nichoir porte des cavités et un `couvain` ; le NID de l'osmie (`fields/population/nid.py`) le compte ; le
   couvain du ② le remplit et le vide comme une hampe. Retirer le nichoir l'hiver = couvain perdu.
4. **Pont** : `construire` accepte `nichoir_cannes` ; commande de pose ; snapshot : nichoirs posés avec
   `occupee: bool` (pour dessiner les **bouchons de terre**). Cannes visibles dans le stock de l'appentis.
   Version : +1 patch sur la version COURANTE (cf. ①).
5. **Tests** : `tests/test_nichoir_cannes.py` — couper du bambou → cannes ; construire sans atelier → refus sans coût ;
   construire → nichoir ; poser → NID local monte ; couvain d'hiver gardé, retiré → perdu ; pont relayé.

## Ne PAS faire
- Pas de parasites des nids (dette). Ne pas toucher aux bûches percées de l'Atelier. Pas de C#.
- Ne pas lancer `test_epaisseur_500ans`.

## Vérifier
`python3 -m tests.test_golden` (hash inchangé) ; suites outils/atelier/pont vertes ; `tools/compte_ldc.py`.
Mettre à jour `00_etat.md`.
