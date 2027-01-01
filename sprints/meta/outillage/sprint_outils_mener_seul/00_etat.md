# Sprint OUTILS, MENER SEUL
**Figé le 2027-01-01** avec l'[epic Outils](../epic_outils/00_epic.md). Conception : [`conception_mener_seul.md`](../../../../docs/meta/outillage/conception_mener_seul.md). Exigences : EX-10, EX-11, EX-12, EX-28, EX-33. Dette : D203. Outillage seul : golden et pont intouchés, rien à essayer en jeu, pas de tronçon vue.

| Tronçon | Quoi | État |
|---|---|---|
| `01_sprint_suivant_et_alerte.md` | choisir le sprint suivant, prévenir une fois (EX-10, EX-12) | à faire |
| `02_surveillance.md` | repérer un agent figé (EX-11) | à faire |
| `03_essais_avant_accord.md` | refuser une conception non essayée (EX-33) | à faire |
| `04_reprise_au_demarrage.md` | repartir après un redémarrage (EX-28) | à faire |
| `05_skills.md` | brancher le tout dans `/epic`, `/direction`, `/verifier`, et les leçons des audits | à faire |

## Règles communes
- Interfaces : « Interfaces des outils » de `epic_outils/02_exigences.md`. Options, clés et codes de sortie ne changent pas.
- **Jamais un vrai message à Nico pendant un essai.** Essais sur un serveur local, par `ALERTES_DOSSIER` et `NTFY_SERVEUR`. Ne jamais afficher le contenu de `~/.config/alertes/canal`.
- Essais sur faux epics jetables (`tools/verif/depot_jetable.py`, sprint des preuves 01), jamais sur un vrai.
- Chaque exigence a son patch dans `epic_outils/coupures/` (sprint des preuves 02).

## §REPRISE
Rien n'est codé. Prochain geste : tronçon 01.
