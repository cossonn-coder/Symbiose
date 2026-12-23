# 2026-12-23 — Sprint EPIC + SCRUMMASTER, CLOS côté code (D196)

`/sprint-auto`, 5 tronçons, golden `bce813af…` inchangé : outillage seul, ni moteur ni C#.

## Livré
- ① `/verifier` et l'agent `testeur` : il juge le jeu par le pont, un crochet lui refuse les sources du moteur. Outils : `tools/verif/`.
- ② `/epic` (cadrer, concevoir, dérouler, recette) et l'agent `scrummaster`. `/conception` et `/sprint-auto` ne changent que dans un epic.
- ③ Quota : relevé écrit par la barre d'état, `tools/verif/quota.sh`, avertissement une fois par agent, arrêt et reprise dans `/epic`.
- ④ Page pour téléphone, produite depuis les fichiers de l'epic : carte, thèmes, décisions, suivi.
- ⑤ Essai à blanc : l'exigence fausse et le défaut glissé dans une copie du moteur trouvés sans indice (`sprints/_clos/epic_essai_a_blanc/`).

## Appris
- La barre d'état ne bouge pas pendant qu'un sous-agent travaille [une session] : la protection est la marge prise AVANT de lancer, pas l'avertissement.
- Claude Code ne repart pas seul après un arrêt voulu : `/epic` pose un réveil par `sleep` [non mesuré].
- Un agent créé par un sous-agent est visible dans la session principale dès qu'il a fini.

## Reste
Marges de quota supposées, à calibrer sur les premiers tronçons. Scrummaster, boucle complète et preuve « image » : jamais joués en vrai. Suite : `/epic sous-sol`.
