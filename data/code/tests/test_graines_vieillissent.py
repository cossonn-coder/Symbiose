"""
SYMBIOSE — tests/test_graines_vieillissent.py
Les graines gardées en banque faiblissent, disparaissent, et le carnet prévient avant
(sprint_outils_limites ②, DEC-21, EX-16 et EX-17).

Usage (depuis data/code/) :
  python3 -m tests.test_graines_vieillissent
"""
import sys
import time

from fields import init_eco
from plants import PERENNIAL_CATALOGUE, PLANT_CATALOGUE
from sim import actions as ACT
from sim import conservation as C
from sim import maitrise as M
from sim import vigueur as V
from sim.carnet import carnet_lire
from sim.encyclopedie_types import CONCEPTS
from sim.journal import JOURNAL_MAX, consigner
from sim.seeds import PlayerSeedBank, Seed
from sim.succession import succession
from tools.simserver.server import SimServer
from world import Tile

AN = 52
J = "joueur_1"
DEPART = 1000          # semaine absolue, loin de 0 : les vieilles graines gardent une date positive
_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    print(f"  {'✅' if cond else '❌'} {name}" + (f" — {detail}" if detail else ""))


def _banque(*ages, espece="tomate") -> PlayerSeedBank:
    """Des graines de ces âges en semaines, à DEPART ; None = pas encore datée."""
    bank = PlayerSeedBank()
    for age in ages:
        bank.add(Seed(espece, semaine=None if age is None else DEPART - age))
    return bank


def _dates(bank, espece="tomate"):
    return [g.semaine for g in bank.lots[espece]]


def test_force():
    print("\n[force : pleine pendant D ans, nulle à 2 × D]")
    lu = [round(C.force(Seed("tomate", semaine=DEPART - a * AN), DEPART), 3) for a in (0, 7, 11, 14, 20)]
    check("tomate à 0, 7, 11, 14 et 20 ans", lu == [1.0, 1.0, 0.429, 0.0, 0.0], lu)
    check("graine sans date : neuve", C.force(Seed("tomate"), DEPART) == 1.0)
    check("graine d'arbre : ne vieillit pas", all(
        C.force(Seed(cle, semaine=0), 10**6) == 1.0 for cle in PERENNIAL_CATALOGUE))
    check("les autres espèces ont une durée, en années entières", all(
        type(cls.conservation_ans) is int and cls.conservation_ans > 0
        for cls in PLANT_CATALOGUE.values()))


def test_semaine():
    print("\n[le passage de la semaine]")
    bank = _banque(15 * AN, 14 * AN, 14 * AN - 1, 8 * AN, 3, None, None)
    C.passer_semaine(bank, DEPART, {})
    check("les mortes sortent, les neuves sont datées de la semaine jouée, l'ordre est gardé",
          _dates(bank) == [DEPART - 14 * AN + 1, DEPART - 8 * AN, DEPART - 3, DEPART - 1, DEPART - 1],
          _dates(bank))
    check("deux ont commencé à faiblir", C.faibles(bank, DEPART) == {"tomate": 2})
    check("la plus vieille sort la première", bank.take("tomate").semaine == DEPART - 14 * AN + 1)
    check("sans banque : rien", C.passer_semaine(None, DEPART, {}) == [])


def test_sauvegarde():
    print("\n[sauvegarde]")
    bank = _banque(8 * AN, None)
    check("aller-retour : les dates restent",
          _dates(PlayerSeedBank.from_json(bank.to_json())) == [DEPART - 8 * AN, None])
    vieille = PlayerSeedBank.from_dict({"tomate": [{"species": "tomate", "genes": {}}]})
    C.passer_semaine(vieille, DEPART, {})
    check("vieille sauvegarde : datée au premier passage", _dates(vieille) == [DEPART - 1])


def _levees(age_ans: int) -> list:
    """Semaine de levée de trente tomates semées ensemble, par parcelle (None = pas levée)."""
    tile, eco = Tile(tile_id="T0", soil_type="terre"), init_eco(
        "T0", 6, 8, humidite=1.5, fertilite=1.0, microbiome=0.3)
    eco.lumiere.fill(1.0)
    eco.disturbance.fill(0.3)
    eco.temperature_sol.fill(20.0)
    places = [(r, c) for r in range(6) for c in range(5)]
    gs = {"tiles": [tile], "eco": {"T0": eco}, "current_player": J, "week": DEPART, "log": [],
          "seed": 42, "feral_off": True, "options": {J: {"vigueur_infinie": True}},
          "player_seed_bank": _banque(*[age_ans * AN] * len(places))}
    V.ensure_player(gs, J)
    for r, c in places:
        ACT.planter(gs, J, tile, eco, "tomate", r, c)
    vues = {}
    for semaine in range(DEPART, DEPART + 8):
        gs["week"] = semaine
        succession(gs, tile, eco, semaine)
        for p in tile.plants:
            vues.setdefault(p.position, semaine)
    return [vues.get(place) for place in places]


def test_levee():
    print("\n[la levée]")
    neuves, sept, onze, quatorze = (_levees(a) for a in (0, 7, 11, 14))
    n = [sum(s is not None for s in v) for v in (neuves, sept, onze, quatorze)]
    check("à 7 ans : mêmes levées, mêmes semaines", sept == neuves and n[0] > 5, n)
    check("à 11 ans : moins ou plus tard, jamais plus tôt", onze != neuves and all(
        b is None or (a is not None and a <= b) for a, b in zip(neuves, onze)), n)
    check("à 14 ans : aucune", n[3] == 0, n)


def test_carnet():
    print("\n[le carnet prévient]")
    bank, prevenues, lignes = _banque(7 * AN - 3, 7 * AN - 3 - AN, None), {}, {}
    for semaine in range(DEPART, DEPART + 15 * AN):
        for ligne in C.passer_semaine(bank, semaine, prevenues):
            lignes[semaine] = ligne
    # Les deux premières se suivent à un an : une seule note. La troisième ne faiblit qu'à
    # DEPART + 7 ans et demi environ, pendant que la deuxième vit encore.
    check("une seule note tant qu'il reste des graines faibles", list(lignes) == [DEPART + 4], lignes)
    check("plus rien en banque : l'espèce n'est plus signalée",
          bank.count() == 0 and prevenues == {}, prevenues)
    bank.add(Seed("tomate", semaine=0))
    check("un lot neuf qui faiblit est signalé à son tour",
          len(C.passer_semaine(bank, 8 * AN, prevenues)) == 1)

    gs = {"current_player": J}
    consigner(gs, J, ["[T0]", C.ligne_faibles("tomate")], DEPART)
    note, = carnet_lire(gs, J)
    check("descriptif au début, nomme l'espèce, sans chiffre",
          note["texte"] == C.CARNET["descriptif"].format(e="tomate")
          and not any(ch.isdigit() for t in C.CARNET.values() for ch in t), note["texte"])
    for i in range(JOURNAL_MAX + 50):
        consigner(gs, J, ["[T0]", "  🐛 ravageur"], DEPART + 1 + i)
    survit = gs["journal"][J]["entries"][0]["kind"] == C.KIND
    consigner(gs, J, [C.ligne_faibles("ail"), C.ligne_faibles("tomate")], DEPART + 400)
    gardees = [(e["semaine"], e["espece"]) for e in gs["journal"][J]["entries"] if e["kind"] == C.KIND]
    check("la note ne se replie pas ; la suivante de la même espèce la remplace",
          survit and gardees == [(DEPART + 400, "ail"), (DEPART + 400, "tomate")]
          and len(gs["journal"][J]["entries"]) == JOURNAL_MAX, gardees)
    M.ensure_player_maitrise(gs, J)
    gs["options"] = {J: {"carnet_anticipe": True}}
    M.decouvrir(gs, J, C.CONCEPT)
    note = carnet_lire(gs, J)[-1]
    check("interprétatif une fois le concept compris, et l'encyclopédie le connaît",
          note["texte"] == C.CARNET["interprétatif"].format(e="tomate") and C.CONCEPT in CONCEPTS)


def test_pont():
    print("\n[le pont]")
    srv = SimServer()
    refus = 0
    for mauvais in ("7", 7.0, True, False, -1, [], {}):
        try:
            srv.cmd_init({"config": "smoke", "vieillir_graines": mauvais})
        except ValueError as e:
            refus += "vieillir_graines" in str(e)
    check("option mal écrite : refusée, l'erreur la nomme", refus == 7, refus)

    def ouvrir(**options):
        srv.cmd_init({"config": "full", "seed": 42, **options})
        return srv.cmd_snapshot({})["snapshot"]["player"]
    neuf, zero, sept, quatorze = (ouvrir(), ouvrir(vieillir_graines=0),
                                  ouvrir(vieillir_graines=7), ouvrir(vieillir_graines=14))
    check("sans l'option ou à 0 : mêmes graines, aucune faible",
          neuf["seeds"] == zero["seeds"] and "seeds_faibles" not in neuf | zero, neuf["seeds"])
    check("à 7 ans : la tomate est encore forte, le chanvre a disparu",
          "tomate" in sept["seeds"] and "tomate" not in sept["seeds_faibles"]
          and sept["seeds_faibles"]["ble"] == 1 and "chanvre" not in sept["seeds"], sept["seeds_faibles"])
    check("à 14 ans : banque vide", quatorze["seeds"] == {}, quatorze["seeds"])

    ouvrir(vieillir_graines=7)
    for _ in range(3):
        snap = srv.cmd_step_week({})["snapshot"]
    notes = [e["texte"] for e in srv.cmd_carnet({})["entrees"] if "raines gardées" in e["texte"]]
    check("trois semaines plus tard : tomate faible, une note par espèce",
          snap["player"]["seeds_faibles"]["tomate"] == 1
          and sum("tomate" in t for t in notes) == 1 and len(notes) == len(set(notes)) == 4, notes)


class _Comptee(Seed):
    """Une graine qui compte combien de fois on lit une date."""
    lectures = 0

    def __getattribute__(self, nom):
        if nom == "semaine":
            _Comptee.lectures += 1
        return super().__getattribute__(nom)


def _an_de_passages(classe) -> tuple[float, int]:
    """(ms par semaine, graines restantes) : 20000 graines, dix ans de récoltes de tout le
    catalogue, puis un an de passages."""
    especes, bank, prevenues = list(PLANT_CATALOGUE), PlayerSeedBank(), {}
    for i in range(20000):
        bank.add(classe(especes[i % len(especes)], semaine=DEPART - 520 + i * 520 // 20000))
    C.passer_semaine(bank, DEPART, prevenues)           # le tri de départ, une fois
    _Comptee.lectures = 0
    debut = time.process_time()
    for semaine in range(DEPART + 1, DEPART + 1 + AN):
        C.passer_semaine(bank, semaine, prevenues)
    return (time.process_time() - debut) * 1000 / AN, bank.count()


def test_cout():
    """On compte les lectures, pas les millisecondes : lancée avec sept autres suites, la même
    boucle prend deux fois et demie plus de temps. Le temps n'est qu'affiché."""
    print("\n[le coût]")
    ms, _ = _an_de_passages(Seed)
    _, restent = _an_de_passages(_Comptee)
    check("une semaine ne relit pas la banque : moins d'une graine sur cinquante",
          _Comptee.lectures / AN < restent / 50,
          f"{_Comptee.lectures / AN:.0f} lectures par semaine, {restent} graines ; {ms:.3f} ms")


def main() -> int:
    for test in (test_force, test_semaine, test_sauvegarde, test_levee, test_carnet, test_pont, test_cout):
        test()
    rates = sum(not ok for _, ok in _results)
    print(f"\n[test_graines_vieillissent] {'FAIL' if rates else 'PASS'} — "
          f"{len(_results) - rates}/{len(_results)}")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
