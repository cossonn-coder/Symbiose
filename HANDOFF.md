# HANDOFF — 2027-01-01, fin d'après-midi
**Objectif** : suite d'epics tenue par `/direction` ; chantier en cours : epic Outils, étape 2 (concevoir AVEC Nico). Reprise : `/direction`.

**Fait** : « Récolte gardée » close côté code et poussée (journal 272, D219), essai en jeu attendu. Cadre de l'epic Outils accordé. Ses sept dossiers sont écrits, DEC-1 à DEC-18 toutes prises (`sprints/meta/outillage/epic_outils/dossiers/`). Alpha définie, chantier 12 ajouté. Page de présentation jugée « très bien, claire » : `page/presentation.html`, à publier comme `index.html`, jamais la sortie de `page_epic.py`.

**Prochaine étape**, sans rien demander à Nico d'abord :
1. Sourcer la durée de vie des graines par espèce (WebSearch), noms dans `plants/catalogue.py`, 40 herbacées ; règle « pas trop sévère » (DEC-13). La montrer à Nico avant de figer. Vérifier que le semeur prend les plus vieilles d'abord (`PlayerSeedBank.take`, déjà premier entré, premier sorti).
2. Critique des conceptions (`/conception` §1 et §2), puis `02_exigences.md` (gabarit `.claude/skills/epic/gabarits/02_exigences.md`, contrôle `tools/verif/controle.py exigences`) et tableau des sprints. Exigences ESSAYÉES sur le jeu avant de demander l'accord : c'est la leçon du sous-sol.
3. Scrummaster (cohérence, ordre), récit à Nico, puis la question « d'accord pour tout figer ? ». Rien ne se code avant.

**ntfy** : canal dans `~/.config/alertes/canal`, à ne jamais afficher ni mettre au dépôt. La notification arrive sur le téléphone de Nico. Il demande si Claude voit ses réponses : une écoute d'une heure a été lancée vers 16 h 50 ; sinon relire avec `curl -s "https://ntfy.sh/<canal>/json?poll=1&since=12h"`. Lui dire si son message est arrivé. Une réponse par ce chemin ne vaut jamais un grand accord.
