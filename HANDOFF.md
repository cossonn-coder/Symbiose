# HANDOFF — 2027-01-01, nuit
**Objectif** : `/sprint-auto sprint_recolte_gardee`, lancé en autonomie pendant que Nico dort (il reprend le 2027-01-01 après-midi). Cadre général : skill `/direction`, `sprints/meta/direction/00_direction.md`.

**Fait** : tronçons ① à ⑤ commités sur `main`, NON poussés (la réserve est invisible en jeu tant que ⑥ n'est pas fait). Golden `5c8dec87…` intact, pont 0.6.71. Feuilles au fond du trou : fait et poussé. Epic outils : cadre proposé, attend l'accord de Nico.

**Prochaine étape** : tronçon ⑥, `sprints/joueur/gestes/sprint_recolte_gardee/06_vue_f5.md`, par un sous-agent neuf (consigne du skill `/sprint-auto` §2a). À lui préciser :
- contrat du pont, noms des pièces et règle de regroupement : `00_etat.md` du sprint ;
- choisir la famille de contenant par `espece`, pas par `organe` ; sortir `img.GetData()` de la boucle d'`InterieurSplats.Charger` ;
- point 8 de la recette en automate LIBRE : BRIDE mange tout ;
- captures dans un dossier neuf (`mktemp -d`), une seule à la fois ; ni `pkill`, ni `ps aux`, ni `pgrep -f` ; un Godot étranger tourne (PID 3220919), ne pas y toucher.
Puis clôture `/sprint-auto` §3 : refactor, journal, `DETTE.md` (D137), `BACKLOG.md`, coût, push, rapport à Nico. Supprimer ce fichier.

**À dire à Nico dans le rapport** : cueillir ne rend plus de Vigueur ; des plantes ne se cueillent plus ; manger une feuille prend un brin ; carotte, ail, blé et seigle partent à la récolte ; plus de rabais de maîtrise ; l'automate BRIDE perd le revenu de Vigueur de ses récoltes. Critères non tenus et questions : « File de Nico » de `00_direction.md`. Défaut ancien non corrigé : en LIBRE, la Vigueur sans limite de l'automate se perd en cours de passage, 426 tailles échouent [1 seed, 60 semaines] (voir D81 c).
