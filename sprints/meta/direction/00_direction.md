# Direction — la suite d'epics
Tenu par le skill `/direction` (créé le 2026-12-31 à la demande de Nico : « cette suite d'epics qu'on va faire sera coordonnée par un skill /direction »). Les mots de Nico sur chaque thème : [`BACKLOG.md`](../../../BACKLOG.md) « Epics à venir ». Dettes par thème : [répartition](../../../docs/meta/backlog/repartition_dettes_2026-12-31.md).

**Mandat** : autonome, depuis le 2026-12-31 (« tu es autonome jusqu'à nouvel ordre. fait au mieux dans chaque branche en attendant que je tranche »).

**Version visée : l'alpha** (Nico, 2027-01-01 : « le directeur qui englobe et séquence tous les epics d'une version, les premiers permettant de développer les derniers, ici on essaie de faire l'alpha »). Elle est finie quand tous les chantiers ci-dessous le sont, le 12 compris (DEC-7 de l'epic outils).

## §REPRISE
Epic outils : conception accordée par Nico le 2027-01-01 ; les six sprints sont écrits ; `sprint_outils_preuves` et `sprint_outils_mener_seul` sont conformes ; `sprint_outils_limites` est conforme et fusionné dans `main`, reste son tri. **Arrêt quota jusqu'au 06/01 à 11:02.** Prochain geste : son §REPRISE ; garder une écoute ntfy.

## Les chantiers, dans l'ordre (accepté par Nico, 2026-12-31)
États : `à venir`, `en cours`, `attend Nico`, `fini` (avec « passage fait le … » une fois le §2 du skill déroulé).

| N° | Chantier | Voie | Dettes principales | État |
|---|---|---|---|---|
| 1 | Petits correctifs | `sprint-auto`, [`sprint_petits_correctifs`](../sprint_petits_correctifs/00_etat.md) | D210 a, D201 k, D209 b | `fini` côté code, passage fait le 2026-12-31 ; à essayer |
| 2 | Outils | `epic`, [`epic_outils`](../outillage/epic_outils/00_epic.md) | D203 avec D199, puis D213, D206 | `en cours` : conception accordée le 2027-01-01 |
| 3 | Récolte gardée | `sprint-auto`, `sprint_recolte_gardee` (figé le 2026-12-22) | D137 ; troc et coup de main à figer ensuite | `fini` côté code pour le premier sprint, passage fait le 2027-01-01 ; à essayer. Troc et coup de main : à figer, avant la fin de l'alpha |
| 4 | Ergonomie | `epic` | D54, D136 i, D205, D231 (regarder une plante de près), D232 (Vigueur dans les pièces), D169, D175 | `à venir` |
| 5 | Génétique | `epic` | D215 | `à venir` |
| 6 | Arbres | `epic` | D216, D131, D23 ; semer des arbres | `à venir` |
| 7 | Le temps et l'eau | `epic` | D107, D94, D202, D44, D183 | `à venir` |
| 8 | Équilibre | `epic` | D207, D214, D132, D200, D230 (signes des manques d'azote et de potassium) | `à venir` |
| 9 | Gestes | `epic` | D212, D220, D221, D223, D225 (ortie et bambou en ressources), D168, D164 et D191 (brouette, rangement : Nico, 2027-01-01), D152, D174, D176 ; pergola, vannerie, frêne (D153, figés) | `à venir` |
| 10 | Faune | `epic` | D119, D135, D160, D221 (bêtes du compost), D222 ; nids (D177, figé) | `à venir` |
| 11 | Champignons | `epic` | D211, D197 | `à venir` |
| 11 bis | Sons et musique | `epic` | D224 ; demandé par Nico le 2027-01-01 (« on fera un epic de sons et musique »). Placé par lui « juste avant la sortie de l'alpha » (ntfy, 2027-01-01) : on donne leur son à des choses finies | `à venir` |
| 12 | Sortie de l'alpha | `epic` | demandé par Nico le 2027-01-01 : un installeur, une page pour télécharger, la sauvegarde (DEC-8), et l'avis des joueurs envoyé par courrier dans le jeu, rangé par le skill `/feedback` (DEC-9 ; le courrier et `/feedback` naissent au chantier 2, DEC-10 ; ici, l'envoi par le public) | `à venir` |

## Ce qu'un chantier laisse à un autre
| De | Vers | Quoi |
|---|---|---|
| chacun | 12 Sortie de l'alpha | Ce qu'une sauvegarde devra garder de ce qu'il ajoute : une ligne ici au passage. |
| 3 | 12 Sortie de l'alpha | Sauvegarde : la réserve (`sim/reserve.py`, ses lots) et les places de brins pris sur les plantes. |
| 1 | 6 Arbres | Planter en automne est puni (D216). Six fruitiers restent au palier 2 tant qu'on ne peut pas semer un arbre. |
| 1 | 7 Temps et eau | La mare d'ouverture s'agrandit des trous du joueur (`sim/mare_agrandie.py`) ; la tourbe naît plus lentement. À relire avant de toucher à D202. |
| 1 | 9 Gestes | `creuser` et `porter_terre` existent en deux clics : la base de D212. Maîtrise d'un fruitier = mener sa graine au fruit, à garder quand la maîtrise sera refaite. |
| 1 | 9 Gestes | Avec la brouette à dix places, on porte tous les outils : D168 et D164 ne peuvent plus compter sur le manque de place. |
| 3 | 9 Gestes | Cueillir vise un fruit ou un brin précis ; la maîtrise de `récolte` donne plus de fruits par clic, pas un effort moindre. |
| 3 | 5 Génétique | Le moteur sait combien de fruits et quels brins restent ; rendement et repousse peuvent y lire les gènes. |
| 2 | 7 Temps et eau | F12 commande le temps du vrai jardin (essai), et y fait monter la maîtrise : à revoir quand le joueur pourra l'avoir (DEC-24). À concevoir là : un joueur transcendant dans tout ce qui touche au temps le débloque, sous une forme qui tienne dans le jeu (DEC-18 de l'epic outils). |
| 2 | tous | D203 change la façon de mener un epic : le finir avant d'en ouvrir un autre. |
| 2 | 12 Sortie de l'alpha | Éteindre les réglages d'essai « Commander le temps » et « Vigueur infinie ». Garder dans la sauvegarde la liste des temps commandés. |
| 2 | 8 Équilibre | L'automate arrache les jeunes arbres (D170) : à corriger avant, sinon ses parties d'essai mentent. |
| 5 | 6 Arbres | La taille des branches doit venir des gènes : ne pas figer deux fois la forme d'un arbre. |
| étude du 2027-01-01 (demande de Nico) | 10 Faune, et les autres | [`mecaniques_atlas.md`](mecaniques_atlas.md) : capacité d'un habitat (le besoin le plus rare limite, chaque bête a son territoire) et 17 idées rangées par epic. Propositions. **Dit par Nico le 2027-01-01** : « c'est ok de voir moins de bêtes à l'écran surtout que l'animation prendra des ressources ». Le reste se tranche à l'ouverture de l'epic. |
| étude du 2027-01-01 (lien de Nico, skillleaderboard.com) | nos skills, après le chantier 2 ; 12 | **Propositions, rien d'accordé.** Consigne du codeur : chercher la cause avant de corriger (`diagnosing-bugs`, dépôt mattpocock/skills). Relecture du code par un agent neuf après un tronçon risqué (obra/superpowers). Essai mesuré de « chercher l'existant d'abord » (DietrichGebert/ponytail). `/feedback` : ranger les avis en conception, équilibrage, bug, finition ; liste de sortie où un point non vérifié s'écrit « non évalué » (Donchitos/Claude-Code-Game-Studios). Rien à installer. |
| 9, 10, 11 | 11 bis Sons et musique | La liste des gestes et des animaux, avec le moment où chacun fait du bruit (pas, repas, chasse, reproduction, mort) : chaque epic la laisse à jour. |
| 9 | 8 Équilibre | D225 : récolter l'ortie et le bambou freinera un peu l'envahissement (D214). L'Équilibre passe avant : régler la pousse elle-même, ne pas compter sur la récolte, et laisser assez de touffes à couper. |
| 10 | 11 Champignons | D182 suppose les tiges sèches des nids (D177). |

## En attendant
Travail possible sans Nico, un à la fois.
- **Figés** : aucun ; pergola, vannerie, frêne et nids attendent leur epic.
- **Petits correctifs sans thème** : D201 (a)(c)(e), D142 (d), D134 (myrtille), D193, D194 ; détail dans la répartition, « Petits correctifs orphelins ».

## Sans thème
D218, les restes des petits correctifs : (g) les tests vont au chantier 2, le reste attend un lot de petits correctifs. Quarante-sept morceaux de dettes au tri du 2026-12-31, listés avec une proposition dans la répartition ; huit ont pris place depuis (« Le temps et l'eau »), ainsi que D137 et D153. La mémoire du moteur (D206) va au chantier 2 (Nico, 2027-01-01).

## File de Nico
**À trancher**
1. **Récolte gardée** ([`00_etat.md`](../../joueur/gestes/sprint_recolte_gardee/00_etat.md)) : (a) garder les lots tels quels et ne compter que les contenants vus, 28 au plus ? Conseil : oui (519 lots en LIBRE pour moins de 100 voulus, 68 pour un joueur [2 seeds, 1 an]) ; (b) cueillir tout sans sécher ne perd que 41 à 46 % de la nourriture au lieu de plus de la moitié [2 seeds, 1 an], et la myrtille de mauvaise terre nourrit moins que son effort : accepter ? ; (c) fraises, framboises et brins se gâtent dès la semaine suivante ; sécher un fruit fatigué le revalorise ; carotte et ail ne se cueillent qu'une fois la racine formée, les fleurs en floraison ; (d) choix de la vue : poivron à 4 fruits, mots du menu, « rangés derrière ».
2. Onze choix du chantier 1 encore ouverts (trois tranchés le 2026-12-31 : trous sur une bosse, feuilles, prix de la brouette), tous réversibles et déjà codés : « À trancher par Nico », [`00_etat.md`](../sprint_petits_correctifs/00_etat.md).
3. **Courrier plein** (D227 a) : la lettre qui apprend à tresser l'osier peut ne jamais arriver, et celle du kiwi, absent du catalogue, garde une place pour toujours. Conseil : ne plus compter une lettre impossible à finir, et faire passer devant celles qui naissent d'un geste. Sans réponse : rien ne change, à reprendre à l'epic Gestes.

**À essayer en jeu**
- **Liste unique, donnée à Nico le 2027-01-02** : [`essais_nico_2027-01-02.md`](essais_nico_2027-01-02.md), 26 points numérotés A à D. Il répond par numéro, par ntfy ou dans la conversation.
- Chantier 3 : 8 points, « Recette F5 », [`00_etat.md`](../../joueur/gestes/sprint_recolte_gardee/00_etat.md).
- Chantier 1 : 21 points, « Points F5 pour Nico », [`00_etat.md`](../sprint_petits_correctifs/00_etat.md).
