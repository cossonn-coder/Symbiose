# Mener un epic sans Nico
Tu dis oui, tu t'en vas, et le travail arrive jusqu'à l'essai final.

## La nature
- L'epic Sous-sol s'est arrêté 24 fois [un seul epic, tableau « Arrêts de l'epic »].
- La plus grosse part des premiers arrêts : des questions nées d'exigences imprécises, vues en les jouant.
- Trois codeurs et un auditeur se sont figés ; sans surveillance, l'un a coûté 3 h 19.

## Le jeu aujourd'hui
- Déjà acquis : reprise seule après un quota, règle des 30 minutes, contexte bas sans arrêt.
- Un sprint bloqué arrête tous les autres.
- La surveillance des agents figés a marché, mais elle n'est pas au dépôt.
- Rien ne prévient Nico quand il n'est pas devant l'écran.

## Les options
- **Exigences** : le testeur les essaie sur le jeu avant l'accord, pas après.
- **Sprint bloqué** : mis de côté, on prend le suivant qui n'en dépend pas.
- **Alerte** : une application qui affiche un message sur le téléphone.
- **Essais en jeu** : sans limite de nombre, chacun fait en quelques gestes.

## Effets sur les autres thèmes
- Essayer avant l'accord allonge la conception, et raccourcit la suite.
- Les preuves (thème 2) donnent au chef d'orchestre de quoi décider sans Nico.

## Le coût
- Non mesuré. Rien de tout cela ne ralentit le jeu.

## Le conseil
- Tout prendre ; seuls l'alerte et les essais changent quelque chose pour Nico.

## Après la critique
- Ce thème se juge sur de faux epics jetables : un sprint bloqué, un agent figé. Le testeur ne peut pas juger un skill.
- Si la VM redémarre, rien ne relance l'epic : DEC-26.

## Décisions
### DEC-1 — La conception de cet epic se fait avec Nico, en conversation
- **État** : prise le 2027-01-01

### DEC-2 — Nico est prévenu par l'application ntfy
- **État** : prise le 2027-01-01
- **À savoir** : ntfy est déjà sur son téléphone, pour son Proxmox. Serveur public ntfy.sh ; le nom du canal vaut mot de passe : il est sur la VM dans `~/.config/alertes/canal`, jamais dans le dépôt ni dans une conversation. Messages sans rien du projet. Premier envoi accepté par le serveur le 2027-01-01 ; notification reçue par Nico le même jour. Il peut répondre par ntfy : essai réussi le même jour, deux messages reçus, tant que Claude écoute. Limite, précisée par DEC-19 : jamais un accord de cadre, de conception ou de recette, ni une suppression, par ce chemin.
- **Pourquoi** : une question posée la nuit ou en ton absence peut attendre des heures.
- **Ses mots, 2027-01-01** : « idéalement une notification de tmux sur termius sur mon telephone... quelque chose qui pop up » ; il ne garde que Signal et WhatsApp, et se méfie des messages non sollicités de Telegram.
- **Options vues** : A, ntfy ; B, tmux et Termius ; C, un bot Telegram ; D, Signal ou WhatsApp
- **Écarté** : B ne marche pas téléphone en veille, la liaison SSH est alors coupée. D demande un second numéro. Le message ne dirait rien du projet : il passe par un serveur extérieur.

### DEC-3 — Un sprint bloqué est mis de côté, ceux qui n'en dépendent pas continuent ; Nico est prévenu dès le blocage
- **État** : prise le 2027-01-01
- **Pourquoi** : ta réponse peut ensuite obliger à reprendre une partie de ce qui a été fait.

### DEC-4 — Pas de limite au nombre d'essais en jeu, mais chacun doit être facile à faire
- **État** : prise le 2027-01-01
- **À savoir** : l'emporte sur les dix points au plus que demandait D203.
- **Pourquoi** : « il faut tester au mieux les fonctionnalités. le risque est que s'il y en a trop je les ferai pas par flemme ».

### DEC-5 — Une liste d'essais dans le jeu : un clic, une phrase, « bon » ou « pas bon »
- **État** : prise le 2027-01-01
- **Ses mots** : « oui c'est idéal. ces essais faciles peuvent devenir une sorte de tutoriel plus tard ». À construire de sorte que le monde école puisse s'en resservir.
- **Pourquoi** : aujourd'hui il faut lire une liste à part, ouvrir le bon banc, préparer la scène et recopier le résultat.
- **Détail retenu** : une liste d'essais dans le jeu, où un clic ouvre la scène prête, une phrase dit quoi faire et quoi regarder, et deux boutons « bon » et « pas bon » notent la réponse ; une photo prise à chaque « pas bon ». On s'arrête et on reprend quand on veut.

### DEC-19 — Nico répond aux questions de conception par ntfy, en commençant par « j- »
- **État** : prise le 2027-01-01
- **Ses mots** : « j'aimerai pouvoir répondre aux questions de conception sur ntfy ça me parait vraiment pratique et personne d'autre n'aura l'adresse. comme sécurité en plus je devrai commencer le message par j- pour que ça soit pris en compte ».
- **Fait** : `tools/verif/ntfy.py` (`dire`, `ecouter`), essayé le 2027-01-01 sur un canal jetable. Un message sans « j- » est ignoré. Limite : il faut une session ouverte qui écoute ; le serveur garde les messages 12 h.
- **Complété le 2027-01-01, dans la conversation** : « à l'avenir je veux pouvoir le faire depuis ntfy ». L'accord qui fige une conception vaut donc par ntfy. Restent dans la conversation : le cadre, la recette et les suppressions.

### DEC-20 — Le texte des questions part sur ntfy
- **État** : prise le 2027-01-01
- **Ses mots, par ntfy** : « oui mais ne dit pas qu'il faut commencer le message par j- de toute évidence ».
- **Détail** : ni nom du projet, ni information personnelle, ni le signe « j- » : `ntfy.py dire` refuse un message qui le contient.

### DEC-25 — Choix technique pris par Claude : les tests d'exigences peuvent lancer nos outils
- **État** : prise le 2027-01-01
- **Détail** : aujourd'hui `controle.py imports` refuse tout nom de fichier en `.py`, donc un test ne peut pas lancer `verdict.py`. On ouvrira `tools/verif/` et les scripts de capture, rien d'autre : le moteur reste fermé au testeur. À faire avant la ligne de base.

### DEC-26 — Si l'ordinateur redémarre pendant un epic, Claude repart tout seul
- **État** : prise le 2027-01-01
- **Ses mots, par ntfy** : « b »
- **Écarté** : un simple message, conseil de Claude ; rien, comme aujourd'hui.
- **Détail proposé** : au démarrage, seulement si un epic est en cours de déroulement, une session s'ouvre dans `tmux` et reprend avec `/direction` ; un message le dit à Nico. Une seule relance par démarrage, et pas plus de trois par jour, sinon elle s'arrête et prévient. Rien ne repart pendant une conception ou en attente d'un accord.
- **Droits** : les mêmes qu'aujourd'hui, sans demande de permission (Nico, 2027-01-01, dans la conversation : « c'est très bien jusqu'à preuve du contraire »). À revoir au premier ennui.
