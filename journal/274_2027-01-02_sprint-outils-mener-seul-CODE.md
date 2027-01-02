# 2027-01-02 — Sprint « outils, mener seul » clos côté code
Cinq tronçons, deuxième sprint de l'epic Outils, `sprints/meta/outillage/sprint_outils_mener_seul/`. Golden `5c8dec87…` intact, pont inchangé. Vérification par le testeur à venir.
- **①** `suivant.py` choisit le sprint et met de côté un sprint bloqué ; `--prevenir` envoie chaque question une seule fois.
- **②** `guette.py` signale un agent muet depuis 20 minutes. **③** `controle.py essais` refuse une conception non essayée.
- **④** `relance.py` rouvre une session après un redémarrage : préparé, **pas installé**, attend le oui de Nico.
- **⑤** `/epic`, `/direction`, `/verifier`, `/sprint-auto`, `/audit-epic` et les trois agents s'en servent.
## Appris
Deux codeurs du ④ se sont figés, 2 h 34 puis 21 min. Cause probable [2 cas sur 2, pas vue à l'écran] : un `rm` avec variable ou `*` demande confirmation même avec tous les droits, et attend sans fin en arrière-plan. Interdit aux agents.
## Ce que le joueur perd
Rien.
