# ⑤ Le frêne au catalogue, avec ses 5 voix (moteur)

**Lire d'abord** : `CLAUDE.md` (règles « le catalogue grandit avec les idées » et « toute plante ajoutée = toutes
ses voix »), `00_etat.md`, `docs/joueur/outils/conception_outils_incarnes.md` §6,
`docs/narration/voix/conception_voix_narratives.md` (§1, §2.4, §5, §6, §7), et un ajout d'espèce récent comme
patron (ex. `docs/vegetal/catalogue/conception_trefle_dominant.md`, ou l'historique git du noisetier/aulne).
Pas de DeepSeek. Ne jamais lancer `test_epaisseur_500ans`.

## Objectif
*Fraxinus excelsior* (frêne commun, Oleaceae) : ligneux de lisière et de haie, bois de manche par excellence.

## À faire
1. Espèce dans `plants/perennials/` (fichier où vivent les ligneux forestiers ou de lisière ; garde-fou taille) :
   paramètres réalistes (grand arbre héliophile jeune puis de demi-ombre, sol frais et riche, feuillaison
   TARDIVE et chute précoce des feuilles — vérifier ce que le tempo/phénologie du moteur permet, sans gène
   neuf ; samares dispersées par le vent : vérifier le canal de dispersion existant). Famille Oleaceae déclarée
   comme le saule l'a fait pour Salicaceae (vérifier la forme au code). Enregistrement au catalogue
   (`plants/catalogue.py`), qualités du bois déjà dans la table du ③ (vérifier la clé).
2. **5 voix** : encyclopédie 3 niveaux ; carnet (`CONCEPT_DE`) ; page secrète (le frêne des manches, des
   charrons et des fourches) ; magazine (rattachement famille/offre) ; marqueurs de cycle de vie au ledger.
   Les tests d'alignement du corpus doivent passer.
3. **Monde full** : au moins un frêne MATURE à l'ouverture (règle 2026-11-18, `sim/monde_complet.py`).
4. **Rendu** : si la vue a besoin d'une palette/forme par espèce (vérifier au code ce que demande une espèce
   neuve côté pont : forme, couleurs, splats de plante), consigner pour le ⑥/⑦ — ne pas écrire de C# ici.

## Golden
**Re-figeage POSSIBLE, prévu et annoncé** : une espèce de plus dans le catalogue peut changer la succession du
smoke test (`niche_index`, banque de graines). Procédure : lancer `python3 -m tests.test_golden` ; s'il bouge,
**expliquer la dérive** (le frêne apparaît-il dans les 2 tuiles × 4 ans ? quelles espèces déplacées ?), vérifier
qu'elle est localisée et due à cette seule espèce, puis re-figer et consigner l'ancien et le nouveau hash dans
`00_etat.md` et le message de commit. Si le hash ne bouge pas : le consigner. Aucune autre cause de dérive
n'est acceptable.

## NE PAS
Pas de gène neuf (le tempo de vie `phenologie_florale` existe déjà), pas de C#.

## Fin
`00_etat.md` : tableau + §⑤ (hash, explication, besoins de rendu notés).
