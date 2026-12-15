# ① Pont — chrono de sérialisation + octets du snapshot (D154 D5)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/meta/outillage/conception_rapport_gels.md`.

## Objectif
Le serveur mesure aujourd'hui le tick moteur seul (`tools/simserver/commands.py` `cmd_step_week`,
`self._last_ms_tick`). Ajouter la **durée de construction/sérialisation du snapshot** renvoyé par le step
et sa **taille en octets**, et les exposer pour que la vue ventile le tick client (③).

## Intention (placement à vérifier au code)
- Chronométrer (horloge `time.perf_counter`) la construction du snapshot ET la mise en JSON de la réponse
  du step. Le JSON est sans doute écrit par la boucle du serveur (`tools/simserver/server.py`), pas par
  `cmd_step_week` : trouve où la ligne est réellement produite et mesure là.
- Une mesure ne peut pas figurer dans le message qu'elle chronomètre : exposer la valeur du **step
  précédent** dans le bloc `perf` du snapshot (là où `perf_block` lit `_last_ms_tick`,
  `serialize.py`) ET la valeur courante dans `cmd_perf_report` (rapport C). Dis clairement « step
  précédent » dans le nom de clé.
- Clés neuves au pont → bump de version (`tools/simserver/version.py`, 0.6.33 → 0.6.34) + tests de version
  dans `tests/simserver` si besoin.
- Test ciblé : la clé existe, est ≥ 0, et les octets correspondent à la longueur de la ligne émise.

## NE PAS
- Rien dans `tick_semaine` ni dans le moteur : **golden `bce813af…` inchangé** obligatoire.
- Pas de vue C# à ce tronçon (le ③ lit les clés).
- Ne pas sérialiser deux fois juste pour mesurer.

## Golden : inchangé. F5 : aucun.
