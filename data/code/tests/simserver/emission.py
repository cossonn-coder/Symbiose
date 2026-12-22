"""
SYMBIOSE — tests/simserver/emission.py
Section 27 : coût d'ÉMISSION de la réponse `step_week` (rapport des gels ①, D154 D5,
protocole 0.6.34).

Le serveur chronomètre la construction du snapshot et sa mise en JSON, et compte les
octets de la ligne émise. Une mesure ne pouvant figurer dans le message qu'elle
chronomètre, le bloc `perf` du step N porte les valeurs du step N−1 (clés
`*_step_prec`) ; `perf_report.emission` porte celles du dernier step émis. On vérifie :
présence, valeurs ≥ 0, et que les octets annoncés = longueur de la ligne réellement
émise au step précédent.
"""
import json

from .harness import check, ServerProc

_CLES = ("ms_snapshot_step_prec", "ms_json_step_prec", "octets_step_prec")


def test_emission_pont():
    print("[émission du step — rapport des gels ①, 0.6.34]")
    s = ServerProc()
    init = s.send(cmd="init", seed=42)
    check("engine_version 0.6.48", init.get("engine_version") == "0.6.48",
          init.get("engine_version"))

    ligne1 = s.send_raw(json.dumps({"cmd": "step_week"}))
    perf1 = json.loads(ligne1)["snapshot"]["perf"]
    check("1er step : clés d'émission présentes, None (aucun step précédent)",
          all(k in perf1 and perf1[k] is None for k in _CLES), perf1)

    ligne2 = s.send_raw(json.dumps({"cmd": "step_week"}))
    perf2 = json.loads(ligne2)["snapshot"]["perf"]
    check("2e step : durées d'émission du step précédent ≥ 0",
          all(isinstance(perf2[k], (int, float)) and perf2[k] >= 0 for k in _CLES),
          {k: perf2[k] for k in _CLES})
    check("2e step : octets_step_prec = longueur de la ligne émise au 1er step",
          perf2["octets_step_prec"] == len(ligne1.encode("utf-8")),
          f"{perf2['octets_step_prec']} vs {len(ligne1.encode('utf-8'))}")

    rep = s.send(cmd="perf_report")
    em = rep.get("emission", {})
    check("perf_report.emission = coût du dernier step émis (octets = 2e ligne)",
          em.get("octets") == len(ligne2.encode("utf-8"))
          and all(isinstance(em.get(k), (int, float)) and em[k] >= 0
                  for k in ("ms_snapshot", "ms_json")), em)

    # Un `snapshot` hors step n'écrase pas la mesure du step.
    s.send(cmd="snapshot")
    em2 = s.send(cmd="perf_report").get("emission", {})
    check("un snapshot hors step ne touche pas la mesure du step", em2 == em, em2)
    s.send(cmd="quit")
    s.close()
