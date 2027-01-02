---
name: verifier
description: >-
  Vérifie un epic Symbiose à partir de ses EXIGENCES, indépendamment du code : lance l'agent
  `testeur` (qui ne lit ni le moteur ni les kickoffs), passe les contrôles mécaniques, écrit un
  fichier de verdicts daté et rend un résumé court. Deux modes : ligne de base avant le code
  (une nouveauté doit échouer, une non-régression passer), vérification après un sprint
  (ses exigences et toutes les précédentes). Lancé par /epic, utilisable à la main. Ne
  corrige jamais le jeu. Usage : /verifier <epic> [sprint]
---

# /verifier — le jeu fait-il ce qui a été demandé ?

Le golden et les tests internes disent que le code fait ce que son auteur voulait. Ici on vérifie ce
que **Nico** a demandé. Conception : `docs/meta/outillage/conception_epic_scrummaster.md` §4-§5.

## 0. Argument
- `<epic>` : nom ou dossier. Le retrouver : `find sprints -maxdepth 4 -type d -name 'epic_<nom>'`.
- **Sans sprint → ligne de base**, sur le jeu actuel, avant tout code. Étape = `base`, ou `essai` tant que la conception n'est pas
  accordée (ligne « Accords de Nico ») : mêmes gestes, mais un `essai` ne vaut jamais ligne de base.
- **Avec sprint → vérification** de ses exigences et des précédentes. Étape = `sprint_x`.
- Une copie du jeu à la place de `data/code` : la donner au testeur et ajouter `--moteur <dossier>` au §3.

## 1. Avant de lancer
Toutes les commandes partent de la racine, en `python3 -B`.
1. `tools/verif/controle.py exigences <epic>`. Une faute → arrêt : l'exigence n'est pas recevable.
2. Vérification seulement : `tools/verif/controle.py inchange <epic> <commit>`, avec le dernier commit de départ
   écrit pour le sprint (tableau de `00_epic.md`). Une faute → arrêt : quelqu'un d'autre que le testeur a touché aux
   tests. Montrer le diff ; ne pas restaurer soi-même.
   Sortie 2 parce que `verif/` n'a encore jamais été commité (epic sans ligne de base) : rien à comparer, continuer en le disant.
   Ce contrôle passe AVANT le testeur, qui, lui, a le droit de modifier `verif/`.
3. Vérification seulement, sur le vrai dépôt : `tools/verif/preparer.py <epic> <sprint>`. Il rend le dossier du jeu
   de départ (`depart`) et une graine neuve (`graine`), que le codeur n'a pas pu voir. Sortie 2 → arrêt, avec sa raison :
   le plus souvent, du code non commité. Un commit change la graine : garder celle-ci jusqu'au bout de la passe.

## 2. Lancer l'agent `testeur`
Un agent neuf (`subagent_type: testeur`), en arrière-plan et surveillé (`/epic`, « Agents et messages »), attendu jusqu'au bout. Sa consigne contient **seulement** :
le dossier de l'epic, le mode, le sprint, le dossier moteur s'il n'est pas `data/code`, son dossier de travail
(neuf à chaque fois : `mktemp -d /tmp/testeur_XXXXXX`), le dossier de
départ et la graine neuve du §1, et, en cas de désaccord, l'exigence contestée. Jamais ce que le codeur a fait, ni où regarder dans le code.
S'il n'existe pas dans la session : le dire et s'arrêter, ne pas faire son travail à sa place.

## 3. Contrôler soi-même
1. `tools/verif/controle.py imports <epic>`. Une faute → le testeur reprend son test.
2. `tools/verif/verdict.py <epic>`, puis `--base` en ligne de base, ou `--sprint S --graine-neuve N --coupures` en
   vérification : ces tableaux font foi, pas le récit de l'agent. `--coupures` rejoue chaque nouveauté du sprint sans son
   effet, d'après `<epic>/coupures/` : le test doit alors échouer.
   Les parties sont déjà enregistrées : la relecture est rapide, et refaite d'office si le code a changé.
3. `git status --short` : l'agent n'a écrit que dans `verif/` de l'epic.

## 4. Écrire
- `verif/verdicts_<AAAA-MM-JJ>_<etape>.md` : date, commit testé, mode, graine neuve ; les tableaux **collés tels quels** ; les
  verdicts sur image du testeur, avec le chemin de l'image ; ce qui est à reprendre ; les désaccords.
  Le même jour, une nouvelle passe ajoute `_2`, `_3` : un verdict passé ne se réécrit pas.
- `02_exigences.md` : le champ **État** des exigences vérifiées, et rien d'autre. En ligne de base, il
  reste « à tester ».
- Commit de `verif/` et des états. C'est ce commit, ou un suivant, qui sert de départ au sprint d'après.

## 5. Rendre
Un résumé de moins de 150 mots : combien passent, échouent, sont non observables, attendent Nico ; pour
chaque écart, l'exigence, la mesure et les graines ; puis **une** conclusion :
- **conforme** ;
- **à corriger** : le verdict part au codeur, sans conseil de code. Aussi quand une coupure est refusée à cause du
  patch (absent, ne s'applique plus, casse le test, dispense sans raison) ;
- **test à reprendre** : un nouveau testeur, avec l'exigence concernée. Aussi quand une coupure est refusée à cause du
  test (reste vert quand on coupe), ou un verdict `refusé` (conditions absentes, graine neuve pas jouée) ;
- **exigence en cause** : arrêt, question précise à Nico (ce qui bloque, les options, le conseil).

## Interdits
Corriger le jeu ; changer une exigence ou son seuil ; écrire « passe » sans mesure ; compter « non
observable » ou « à jouer par Nico » comme réussi ; résumer un échec en réussite partielle.
