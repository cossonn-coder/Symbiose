# 01 — Une fiche, une scène prête (EX-25)
Lire `00_etat.md` et la conception.

1. **Les fiches** : un fichier JSON par essai dans `data/code/essais/`, nom = identifiant. Champs : `titre`, `theme`, `sprint`, `monde` (un `config` d'`init`), `graine`, `semaine`, `options` (celles d'`init`), `temps` (commandes, même forme que `temps_commandes`), `lieu` (`tuile`, `r`, `c`, `zoom`), `fais`, `regarde`. JSON et pas Python : un sprint en écrit une sans toucher au code, et le monde école pourra les lire. `theme` : un des huit types de `docs/ARBORESCENCE.md`.
2. **Commande `essai`**, mixin neuf : `liste` (avant tout `init`, comme `list_bancs`) et `ouvrir`. Formes exactes dans « Interfaces des outils ». `ouvrir` fait l'`init` par `cmd_init`, joue les semaines jusqu'à celle de la fiche, et rend le premier snapshot. Ne pas dupliquer `cmd_init`.
3. **Attente** : une semaine coûte 0,5 s environ [VM, `full`, semaine 17]. Une fiche ne joue pas plus de 20 semaines ; au-delà, écrire un banc. Le contrôle le refuse.
4. **Contrôle** : une suite ouvre toutes les fiches, vérifie monde, graine, semaine, temps et que `lieu` existe ; « fais » et « regarde » ont 140 signes au plus. Une fiche fausse est nommée.
5. Une première fiche, sur F12. Les autres viennent au 04.
6. Version du pont et sa note.

## Critères
EX-25. Golden inchangé. Une fiche mal écrite n'empêche pas la liste de s'afficher : elle y est, avec son défaut.
