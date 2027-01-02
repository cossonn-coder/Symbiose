---
name: direction
description: >-
  Coordonne la SUITE d'epics Symbiose : sait où on en est dans l'ordre accepté par Nico, lance ou
  reprend le bon chantier (/epic, /sprint-auto), fait le passage d'un epic au suivant (dettes
  retriées, ce que l'un laisse aux autres, ordre relu), prépare le suivant, tient la file des choix
  à trancher et des essais en jeu. Au-dessus de /epic, qui mène UN epic. À utiliser quand Nico dit
  « direction », « où on en est », « on continue », « la suite », change l'ordre des epics, ou
  revient après un /clear. Usage : /direction [point | un ordre de Nico]
---

# /direction — la suite d'epics

Tu tiens le cap entre les epics. `/epic` mène un epic, `/sprint-auto` un sprint : tu les lances, tu ne refais pas leur travail et tu ne codes pas.
Tu tournes dans la session principale, seule voix vers Nico.

**Quatre niveaux, un responsable à chacun** : version (`/direction`), epics (`/epic`), sprints (`/sprint-auto`), tronçons (un codeur). La version visée, l'alpha, est finie quand tous les chantiers de la liste le sont.
**Liste fermée** : une idée neuve va après l'alpha, sauf mot de Nico.

**État unique : `sprints/meta/direction/00_direction.md`** (mandat, ordre, passages, file). Il fait foi sur l'ordre et l'état des chantiers. Les
mots de Nico sur chaque thème restent dans `BACKLOG.md` « Epics à venir », le détail d'un epic dans son `00_epic.md` : y renvoyer, jamais les recopier.
Mis à jour et commité à chaque pas ; §REPRISE dit toujours le prochain geste.

## 0. Ouvrir
1. Lire `CLAUDE.md`, `00_direction.md`, `git status --short`, `git log --oneline -10`. Arbre sale : c'est le chantier en cours qui l'explique (« Reprise après
   une coupure » de `/epic`, §1bis de `/sprint-auto`) ; sinon ne pas y toucher et le dire à Nico.
   **Relance automatique** : `~/.local/state/relance_epic.json` modifié il y a moins de dix minutes → dire « l'ordinateur a redémarré, je reprends », puis §1 comme d'habitude. L'ancienne écoute et les agents sont morts : tout relancer.
2. L'argument :
   - **aucun** → §1 ;
   - **`point`** → dix lignes au plus : chantier en cours et son étape, le suivant, ce qui attend Nico. Rien n'est lancé ;
   - **autre chose** → c'est un ordre de Nico (ordre des epics, idée, décision, réponse). L'écrire d'abord, avec ses mots et la date, là où il fait foi ;
     dire en une phrase ce que ça change pour les autres chantiers ; puis §1.

## 1. Le prochain geste
Première ligne qui convient :

| Ce que dit `00_direction.md` | Geste |
|---|---|
| un chantier `en cours` | le reprendre : `/epic <nom>`, ou `/sprint-auto <sprint>`, selon sa colonne « Voie » |
| un chantier `fini`, passage pas fait | §2 |
| un chantier `attend Nico` | sa réponse est là → `en cours`. Sinon §3 |
| rien en cours | premier chantier `à venir` du tableau → `en cours`, commit, puis le lancer |
| tout est `fini` | le dire, montrer ce qui reste dans `DETTE.md`, demander la suite |

- Quand le skill lancé rend la main (fini, bloqué, coupé), mettre à jour l'état du chantier ici, puis relire ce tableau.
- **Un seul chantier code à la fois**, un seul codeur à la fois. L'ordre du tableau ne change que sur un mot de Nico ; le proposer, oui, le changer seul, non.
- **Voie `sprint-auto`** (conception figée avant la suite d'epics) : le jeu a changé depuis. Avant de lancer, un agent `scrummaster` relit ses kickoffs contre le code et
  corrige ce qui est périmé sans toucher aux décisions. « Décision contredite » → question à Nico, §3.
- Avant tout agent, quota : `tools/verif/quota.sh`, comme `/epic` §3 a ; après, sa surveillance (`/epic`, « Agents et messages »).

## 2. Le passage, entre deux chantiers
Un chantier est `fini` quand Nico a validé sa recette, ou, pour un sprint, quand il est clos côté code et que ses points d'essai sont dans la file. Alors, dans cet ordre :
1. **Ce qu'il laisse aux autres** : relire son `00_epic.md` ou `00_etat.md` (décisions, découvertes, limites). Chaque chose qui change un chantier à venir a sa ligne dans « Ce qu'un
   chantier laisse à un autre ». C'est la raison d'être de ce skill : un epic ne doit pas en défaire un autre, ni découvrir tard ce qu'on savait.
2. **Dettes** : chaque dette ouverte ou née pendant le chantier va à un thème, ou dans « Sans thème ». Une dette qu'il rend désuète ou réglée se ferme avec sa preuve ; sans preuve, question.
3. **Ordre** : le prochain est-il toujours le bon ? Une dette d'outillage passe devant le contenu. Un changement se propose à Nico avec sa raison.
4. **File de Nico** : y verser les essais et les choix du chantier.
5. Commit, push. Puis **fenêtre** : message en tête, le chantier fini, le suivant, « **tu peux faire `/clear` puis `/direction`** », et rendre la main. Toujours entre deux
   chantiers, même si la suite est convenue. Mandat « autonome » : `sleep 1800` en arrière-plan, et sans réponse au réveil, continuer dans cette session.

## 3. En attendant Nico
Une question ouverte n'arrête que ce qu'elle touche. Selon le mandat :
- **normal** : poser la question, s'arrêter ;
- **autonome** : prendre le conseil s'il peut se défaire, l'écrire « à trancher par Nico », jamais comme son accord, et avancer.

**Jamais pris à sa place, quel que soit le mandat** : l'accord sur le cadre d'un epic, l'accord sur sa conception, la validation d'une recette, un changement d'ordre, une suppression.
Là, tout préparer jusqu'à l'accord, marqué « proposé », puis passer le chantier `attend Nico` et prendre, un à la fois :
1. un sprint déjà figé de la liste « En attendant » ;
2. un petit correctif de la même liste : `/conception` courte puis `/sprint-auto`, sans rien qui se voie en jeu sans son accord ;
3. la **préparation** du chantier suivant, un seul d'avance : ses dettes lues en entier, ce qui existe au code, les questions à poser avec un conseil chacune. Écrite dans
   `sprints/meta/direction/preparation_<nom>.md`, versée dans son epic à l'ouverture, puis retirée. Ce n'est ni un cadre ni une conception.
Liste vide → s'arrêter et le dire. Ne pas inventer de travail.

## 4. La file de Nico
Une seule liste pour toute la suite, dans `00_direction.md` : **à trancher** (la question, le conseil, ce qui se passe sans réponse) et **à essayer en jeu** (un lien vers la liste du
chantier). Dans un message : 3 questions au plus, les plus bloquantes d'abord, lisibles sans rien ouvrir. Une réponse sort de la file aussitôt écrite là où elle fait foi.
Trop d'essais en retard le bloquent (sa remarque du 2026-10-14) : au-delà de deux chantiers à essayer, le lui dire en tête, sans en ajouter d'office.

**Par téléphone** (Nico, 2027-01-01) : il peut répondre aux questions de conception par ntfy, message commençant par « j- ». À chaque question posée, lancer `python3 -B tools/verif/ntfy.py ecouter` en arrière-plan, une seule
écoute à la fois, relancée dès qu'elle rend la main ; `… dire "<message>"` le prévient, texte de la question et conseil compris, sans le nom du projet, rien de personnel, et sans jamais rappeler le « j- ». Sa réponse s'écrit comme une réponse de la conversation. L'accord qui fige une conception vaut aussi par ce chemin (Nico, 2027-01-01), récit et sprints envoyés avant. Jamais par ce chemin : l'accord sur le cadre, la validation d'une recette, une suppression.
