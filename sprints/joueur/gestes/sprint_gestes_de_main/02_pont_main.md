# ② Pont — la main au protocole (force, cible, refus)

Conception : `docs/joueur/outils/conception_bornes_outils.md` §3. Python (`tools/simserver/`).
Golden **intact** ; le golden ne voit pas le pont → comparer un snapshot JSON avant/après.
Pas de DeepSeek. Ne JAMAIS lancer `test_epaisseur_500ans`. Prérequis : ① (signatures dans
`00_etat.md`).

## Contexte
- Route plante : `tools/simserver/plante_route.py` (verbes `pincer`/`arracher`/`deraciner`
  actuels, validations de segment) ; réponse `bilan(...)` (`tools/simserver/actions.py:116`) et
  champ de refus `borne` ajouté au sprint A (② de `sprint_lames_bornees`).
- Version : `tools/simserver/version.py` (`ENGINE_VERSION`, historique commenté).

## À faire (intention)
1. Verbe `tirer` : `target` = plante (x_cm, y_cm) + `segment` optionnel (absent/collet = la
   plante) ; `params.force` ∈ [0,1] (validé, borné). Réponse = nom du résultat + refus `borne`.
2. `pincer` : accepter une cible position seule (l'aimant est moteur).
3. Palette : la main propose `pincer` et `tirer` ; `arracher`/`deraciner` restent routables
   (compat bancs, automate) mais ne sont plus des choix de palette.
4. Exposer au snapshot ce dont la vue a besoin pour l'aperçu de tension SANS chiffre affiché :
   au plus un indicateur de résistance relatif par plante survolée si nécessaire (sinon rien —
   la tension se lit à l'effort). Décider et consigner.
5. Version +1 et historique ; tests de pont adaptés/ajoutés.

## Ne PAS faire
Toucher au C#. Modifier le moteur au-delà d'un correctif signalé.

## Fin de tronçon
Snapshot comparé, suites vertes, `00_etat.md` (protocole exact pour ③), commit.
