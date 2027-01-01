"""EX-10, EX-11, EX-12, EX-28, EX-33 : mener un epic sans Nico, sur de faux epics jetables."""
import json
import re
import shutil
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from commun import Ecriture, bilan, json_de, juger, outil, resume
from depot_jetable import depot_jetable
from verdict import graines_visees

GRAINES = graines_visees(42)
SANS_MONDE = "sans monde, faux epics jetables"
UN, DEUX, TROIS = SPRINTS = ["sprint_un", "sprint_deux", "sprint_trois"]
SUIVANT, RELANCE = "tools/verif/suivant.py", "tools/verif/relance.py"
# Le début secret des réponses de Nico ne doit jamais partir dans un message.
SECRET = re.compile(r"\bj\s*[-–—]", re.I)


def chaque_graine(essai):
    """Le même essai pour chaque graine, chacun dans son dossier."""
    def tous():
        rendus = []
        for g in GRAINES:
            with tempfile.TemporaryDirectory() as d:
                rendus.append(essai(Path(d), g))
        rates = [m for ok, m in rendus if not ok]
        return not rates, rates[0] if rates else rendus[0][1]
    return tous


def faux_epic(depot):
    return depot_jetable(depot, SPRINTS, [{"id": f"EX-{i}", "phrase": f"Exigence {i}", "sprint": s}
                                          for i, s in enumerate(SPRINTS, 1)], {})


def etat(epic, etats, questions=(), etape="3. Dérouler",
         accords="cadre le 2026-01-05 ; conception figée le 2026-01-07 ; recette : en attente."):
    """Réécrit `00_epic.md` au format du gabarit : le 2 dépend du 1, le 3 de rien."""
    depend = {UN: "rien", DEUX: f"`{UN}`", TROIS: "rien"}
    lignes = "".join(f"| `{s}` | `sprints/meta/essai/{s}/` | {depend[s]} | {etats[s]} | |\n"
                     for s in SPRINTS)
    posees = "".join(f"| `{s}` | {q} | {c} | 2027-01-02 | |\n" for s, q, c in questions)
    (epic / "00_epic.md").write_text(
        f"# EPIC ESSAI — état\n**Étape** : {etape} (1 Cadrer · 2 Concevoir · 3 Dérouler · 4 Recette)\n"
        f"**Accords de Nico** : {accords}\n**Départ** : `abc1234`\n\n"
        "## Sprints, dans l'ordre\n| Sprint | Dossier | Dépend de | État | Commit de départ |\n"
        f"|---|---|---|---|---|\n{lignes}\n## Questions à Nico\n"
        f"| Sprint | Question | Conseil | Posée le | Réponse |\n|---|---|---|---|---|\n{posees}\n"
        "## §REPRISE\nEssai.\n", "utf-8")


BLOQUE = {UN: "bloqué (en cours)", DEUX: "à faire", TROIS: "à faire"}
TROIS_FINI = {**BLOQUE, TROIS: "conforme"}


def ex10(d, g):
    epic = faux_epic(d / "depot")
    etat(epic, BLOQUE, [(UN, f"Quelle hauteur pour {g} ?", "Prendre 2 m")])
    code, s = outil(SUIVANT, epic, racine=d / "depot")
    r1 = json_de(s)
    if not r1:
        return False, resume(s)
    etat(epic, TROIS_FINI, [(UN, f"Quelle hauteur pour {g} ?", "Prendre 2 m")])
    code2, s2 = outil(SUIVANT, epic, racine=d / "depot")
    r2 = json_de(s2)
    etat(epic, {s: "conforme" for s in SPRINTS})
    code3, s3 = outil(SUIVANT, epic, racine=d / "depot")
    ok, mesure = bilan({
        "le 1 bloqué : il rend le 3": r1.get("action") == "lancer" and r1.get("sprint") == TROIS,
        "le 3 fini : Nico nécessaire": r2.get("action") == "nico",
        "tout fini : il le dit": json_de(s3).get("action") == "fini",
        "sorties 0": code == code2 == code3 == 0})
    return ok, f"{mesure} ; il rend {r1.get('sprint')}, puis « {r2.get('action')} »"


# ── EX-11 : un agent figé ──────────────────────────────────────────────────
SEUIL = 20          # le délai réduit ; en service 1200 s, et 300 de plus tolérées
TOLERANCE = SEUIL * 300 / 1200


def echange(quand, fin=False):
    heure = datetime.fromtimestamp(quand, timezone.utc).isoformat()
    return json.dumps({"type": "assistant", "timestamp": heure,
                       "message": {"stop_reason": "end_turn" if fin else "tool_use"}})


def ex11(d, g):
    muet, vivant, fini = d / f"muet_{g}.jsonl", d / f"vivant_{g}.jsonl", d / f"fini_{g}.jsonl"
    guette = "tools/verif/guette.py"
    for f in (muet, vivant, fini):
        f.write_text(echange(time.time(), f == fini) + "\n")
    plume = Ecriture(vivant, echange)
    plume.start()

    def lancer(*journaux):
        t = time.time()
        code, s = outil(guette, *journaux, "--seuil", SEUIL, "--duree", 2 * SEUIL, attente=4 * SEUIL)
        return code, s, time.time() - t

    try:
        with ThreadPoolExecutor() as fils:
            a, b = fils.submit(lancer, vivant, muet, fini), fils.submit(lancer, vivant, fini)
            (code, s, delai), (code2, s2, duree2) = a.result(), b.result()
    finally:
        plume.fin.set()
    if code is None:
        return False, s
    dit = re.search(r"muet : (.*), (\d+) s", s)
    ok, mesure = bilan({
        "le muet est signalé, sortie 1": code == 1 and bool(dit) and muet.name in dit[1],
        "lui seul": vivant.name not in s and fini.name not in s,
        "pas avant le délai, ni plus d'un quart après":
            SEUIL - 2 <= delai <= SEUIL + TOLERANCE + 1,      # 1 s pour lancer Python
        "ni celui qui avance ni celui qui a fini ne sont signalés, sortie 0":
            code2 == 0 and "rien de figé" in s2 and "muet :" not in s2,
        "il surveille jusqu'au bout": duree2 >= 2 * SEUIL - 2})
    return ok, f"{mesure} ; signalé en {delai:.0f} s pour un délai de {SEUIL} s [n=1]"


# ── EX-12 : un message par blocage ─────────────────────────────────────────
class Boite(BaseHTTPRequestHandler):
    def do_POST(self):
        corps = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        self.server.recus.append((self.path, corps, " ".join(map(str, self.headers.values()))))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"{}")

    do_PUT = do_POST

    def log_message(self, *_):
        pass


def ex12(d, g):
    epic, alertes = faux_epic(d / "depot"), d / "alertes"
    alertes.mkdir()
    (alertes / "canal").write_text(f"essai_jetable_{g}\n")
    serveur = HTTPServer(("127.0.0.1", 0), Boite)
    serveur.recus = recus = []
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    env = {"NTFY_SERVEUR": f"http://127.0.0.1:{serveur.server_port}", "ALERTES_DOSSIER": str(alertes)}
    q1 = (UN, f"Faut-il une haie de {g} pieds ?", "Oui, une haie basse")
    q2 = (TROIS, f"Le puits {g} reste-t-il au nord ?", "Non, le mettre au sud")

    def prevenir(etats, *questions):
        etat(epic, etats, questions)
        code, s = outil(SUIVANT, epic, "--prevenir", racine=d / "depot", **env)
        return code, s, len(recus)

    try:
        code, s, n1 = prevenir(BLOQUE, q1)
        if code is None:
            return False, s
        n2 = prevenir(BLOQUE, q1)[2]
        n3 = prevenir(TROIS_FINI, q1)[2]
        n4 = prevenir({**BLOQUE, TROIS: "bloqué (en cours)"}, q1, q2)[2]
    finally:
        serveur.shutdown()
    tout = " ".join(corps + " " + tetes for _, corps, tetes in recus)
    ok, mesure = bilan({
        "1 message au blocage": n1 == 1,
        "aucun de plus aux deux appels suivants": n3 == n2 == n1,
        "1 de plus au second blocage": n4 == n3 + 1,
        "avec question et conseil": len(recus) >= 2 and all(x in recus[0][1] for x in q1[1:])
            and all(x in recus[-1][1] for x in q2[1:]),
        "sur le canal d'essai": all(f"essai_jetable_{g}" in p for p, _, _ in recus) and bool(recus),
        "aucun nom du projet": "symbiose" not in tout.lower(),
        "aucun signe secret": not SECRET.search(tout)})
    return ok, f"{mesure} ; {n4} message(s) pour 2 blocages" + ("" if ok else f" ; {resume(s)}")


# ── EX-28 : après un redémarrage ───────────────────────────────────────────
def ex28(d, g):
    depot = d / "depot"
    epic = faux_epic(depot)
    conception, attente = (epic.parent / n for n in ("epic_conception", "epic_attente"))
    for autre in (conception, attente):
        shutil.copytree(epic, autre)
    en_cours = {UN: "en cours", DEUX: "à faire", TROIS: "à faire"}
    a_faire = {s: "à faire" for s in SPRINTS}
    etat(epic, en_cours)
    etat(conception, a_faire, etape="2. Concevoir",
         accords="cadre le 2026-01-05 ; conception : en attente ; recette : en attente.")
    etat(attente, a_faire, etape="3. Dérouler",
         accords="cadre le 2026-01-05 ; conception : en attente ; recette : en attente.")

    def relancer(racine, compteur):
        code, s = outil(RELANCE, "--essai", "--racine", racine, RELANCE_ETAT=str(d / compteur))
        return code, json_de(s), s

    quatre = [relancer(depot, "compteur") for _ in range(4)]
    code, r, s = quatre[0]
    if not r:
        return False, resume(s)
    shutil.rmtree(epic)
    seuls = relancer(depot, "autre_compteur")[1]
    ok, mesure = bilan({
        "sorties 0": all(c == 0 for c, _, _ in quatre),
        "l'epic en déroulement repart, lui seul":
            r.get("relance") is True and [Path(e).name for e in r.get("epics", [])] == [epic.name],
        "trois relances dans la journée": [x.get("relance") for _, x, _ in quatre[:3]] == [True] * 3,
        "la quatrième refusée, avec sa raison":
            quatre[3][1].get("relance") is False and bool(quatre[3][1].get("raison")),
        "un message à chaque fois": all(x.get("message") for _, x, _ in quatre),
        "aucune relance sans epic en déroulement":
            seuls.get("relance") is False and not seuls.get("epics")})
    return ok, f"{mesure} ; relances {[x.get('relance') for _, x, _ in quatre]}"


# ── EX-33 : essayée avant l'accord ─────────────────────────────────────────
def ex33(d, g):
    def epic(nom, essais):
        return depot_jetable(d / nom, ["sprint_un"], [
            {"id": f"EX-{i}", "phrase": f"Exigence {i}", "sprint": "sprint_un",
             **({"Essayé": e} if e is not None else {})} for i, e in enumerate(essais, 1)], {})

    fait = f"le 2027-01-02, effet lu à 1 sur la graine {g}"
    bon, mauvais = epic("bon", [fait] * 3), epic("mauvais", [fait, None, ""])
    controle = "tools/verif/controle.py"
    code, s = outil(controle, "essais", bon, racine=d / "bon")
    code2, s2 = outil(controle, "essais", mauvais, racine=d / "mauvais")
    nommees = {m for li in s2.splitlines() for m in re.findall(r"EX-\d+", li)}
    ok, mesure = bilan({
        "les essayées passent, sortie 0": code == 0,
        "les autres sont refusées, sortie 1": code2 == 1,
        "celles sans essai nommées, elles seules": nommees == {"EX-2", "EX-3"}})
    return ok, mesure + ("" if ok else f" ; sortie {code} : {resume(s)}")


if __name__ == "__main__":
    for ex, essai, forces in (("EX-10", ex10, "aucune"), ("EX-11", ex11, f"délai réduit à {SEUIL} s"),
                              ("EX-12", ex12, "canal d'essai local"), ("EX-28", ex28, "essai à blanc"),
                              ("EX-33", ex33, "aucune")):
        juger(ex, GRAINES, SANS_MONDE, forces, chaque_graine(essai))
