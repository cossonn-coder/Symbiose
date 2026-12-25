"""
SYMBIOSE — tests/test_sorties.py
Les SORTIES de champignons et la BÊCHE (réseaux fongiques ③) : quand un réseau montre ses
champignons, et ce que l'outil lui fait. Conception : `docs/champs/sol/
conception_reseaux_fongiques.md`, points 7 et 8.

  A. Conditions : pluie, chaleur, eau, densité, saison, niche — chacune manque, rien ne sort.
  B. Réserve    : une sortie la vide, puis repos ; rien à montrer ne la vide pas.
  C. Coins      : quatre parcelles au plus ; trois côtés du jardin, chacun sa semaine ;
                  le tick regarde les trois pluies d'avant, et n'écrit rien au journal.
  D. Espèces    : chaque espèce montre SON réseau, et peut sortir un jour de l'année.
  E. Lecture    : regarder deux fois ne change rien ; l'état passe au JSON.
  F. Bêche      : elle vide les quatre réseaux, la grelinette aucun ; et leur réserve : un
                  réseau revenu ne montre rien avant de l'avoir refaite (EX-23).

Lancement (depuis data/code/) :  python3 -m tests.test_sorties
"""
import json
import sys
from math import cos, radians, sin

from fields import init_eco, sample_carpophores
from fields.ecofields.litiere import Parcelle
from fields.fongique import REGISTRE_FONGIQUE, especes_de_saison
from fields.sous_sol.fiches_reseaux import FICHES
from fields.sous_sol.reseaux import couper, part_coupee
from fields.sous_sol import sorties as SO
from fields.sous_sol.sorties import COIN, COTES, PARCELLES, cote, sortir
from main import build_world_full
from sim import actions, vigueur
from sim.champignon_role import ROLES, role_carpophore
from sim.engine import reseaux as RX
from sim.engine.reseaux import _centre
from tests import test_sous_sol as base
from tests.test_sous_sol import _monde, check

SEED = 0x5AB1057E
AUTOMNE = 30


def _terrain(rows=COIN, cols=COIN, humus=0.5, eau=2.0, nom="coin"):
    """Un terrain où seul l'humus est installé, riche partout : la niche du coprin."""
    eco = init_eco(nom, rows, cols, humidite=eau)
    for r in range(rows):
        for c in range(cols):
            couper(eco, r, c)
            eco.reseaux["humus"][r][c] = humus
    eco.coupes = None                    # vidé par le test, pas par une bêche
    eco.om_active.fill(1.0)
    return eco


def _semaine(eco, plu=True, semaine=AUTOMNE, t=12, racines=None, seed=SEED):
    """Trois semaines de suite : chaque côté a eu son tour. Rend tout ce qui est
    sorti, et le laisse affiché."""
    eco.temperature_sol.fill(t)
    vus = []
    for w in range(semaine, semaine + COTES):
        sortir(eco, seed, w, plu, lambda: racines or {}, (-eco.cols * 25, -eco.rows * 25))
        vus += eco.sorties
    eco.sorties = vus
    return vus


def test_conditions():
    print("\n[A] conditions")
    check("tout y est : des coprins sortent",
          {k for _, _, k in _semaine(_terrain())} == {"coprin"})
    check("pas de pluie depuis trois semaines : rien", not _semaine(_terrain(), plu=False))
    check("terre trop froide ou trop chaude : rien",
          not _semaine(_terrain(), t=FICHES["humus"].sortie.chaleur[0] - 0.5)
          and not _semaine(_terrain(), t=FICHES["humus"].sortie.chaleur[1] + 0.5))
    check("terre sèche : rien", not _semaine(_terrain(eau=0.2)))
    seuil = FICHES["humus"].sortie.densite
    check("réseau trop ténu : rien, juste assez dense : oui",
          not _semaine(_terrain(humus=seuil - 0.01)) and _semaine(_terrain(humus=seuil + 0.01)))
    check("hors saison du coprin : rien", not _semaine(_terrain(), semaine=50))
    pauvre = _terrain()
    pauvre.om_active.fill(0.0)
    check("sans niche : rien", not _semaine(pauvre))
    bois = _terrain(humus=0.0)
    bois.litiere[0][0].append(Parcelle("bois", 1.0))
    check("du bois mort sans son réseau : rien", not _semaine(bois))
    bois.mycelium.set(0, 0, 0.8)
    bois.reserves = None
    sortir(bois, SEED, 36, False, dict, (0, 0))
    bois.reserves["bois"] = [0]
    sortis = _semaine(bois, semaine=36, t=2)
    check("du bois mort et son réseau : un champignon du bois",
          sortis and REGISTRE_FONGIQUE[sortis[0][2]].reseau == "bois")


def _une(eco, semaine=AUTOMNE, plu=True):
    """UNE semaine, celle du côté où tombe ce petit terrain."""
    ici = (500, 500)
    while (semaine + cote(SEED, 650, 650)) % COTES:
        semaine += 1
    eco.temperature_sol.fill(12)
    sortir(eco, SEED, semaine, plu, dict, ici)
    return eco.sorties


def test_reserve():
    print("\n[B] réserve")
    eco = _terrain()
    _une(eco)
    repos = FICHES["humus"].sortie.repos
    check("la sortie vide la réserve du coin", eco.reserves["humus"] == [repos], eco.reserves)
    eco.reserves["humus"] = [3]
    check("au repos : rien, même si tout y est", not _une(eco) and not _une(eco))
    check("la réserve se refait d'une semaine par semaine", eco.reserves["humus"] == [1])
    check("puis il ressort", _une(eco))
    attend = _terrain()
    attend.om_active.fill(0.0)
    _une(attend)
    check("rien à montrer : la réserve attend", attend.reserves["humus"] == [0])
    hors = _terrain()
    _une(hors, semaine=48)
    check("hors saison : la réserve attend", hors.reserves["humus"] == [0])
    neuf = _terrain(24, 24)
    sortir(neuf, SEED, AUTOMNE, False, dict, (0, 0))
    check("jardin neuf : l'humus est prêt partout, les racines pas toutes ensemble",
          set(neuf.reserves["humus"]) == {0} and len(set(neuf.reserves["racines"])) > 4,
          neuf.reserves["racines"])


def test_coins():
    print("\n[C] coins")
    check(f"{PARCELLES} parcelles au plus par coin", len(_une(_terrain())) == PARCELLES)
    fort = _terrain()
    denses = {(0, 0), (2, 5), (3, 1), (5, 5)}
    for r, c in denses:
        fort.reseaux["humus"][r][c] = 0.9
    check("les plus denses du coin", {(r, c) for r, c, _ in _une(fort)} == denses)

    def tournee(seed, semaines=COTES):
        """Coins sortis, semaine par semaine, d'un terrain de 12 m vu de son centre."""
        eco, vus = _terrain(24, 24), []
        eco.temperature_sol.fill(12)
        for w in range(AUTOMNE, AUTOMNE + semaines):
            sortir(eco, seed, w, True, dict, (-600, -600))
            vus.append({(r // COIN, c // COIN) for r, c, _ in eco.sorties})
        return vus
    vus = tournee(SEED)
    check("trois côtés, un par semaine : tous les coins y passent, une fois chacun",
          all(vus) and sum(map(len, vus)) == len(set.union(*vus)) == 16, [len(v) for v in vus])
    check("même graine, même tournée", tournee(SEED) == vus)
    check("d'une graine à l'autre, les côtés tournent",
          len({str(sorted(tournee(SEED + k)[0])) for k in range(6)}) > 2)
    check("un point tourne autour du centre : trois côtés, un tiers du tour chacun",
          [sum(cote(SEED, *p) == k for p in _tour()) for k in range(COTES)] == [120, 120, 120],
          [sum(cote(SEED, *p) == k for p in _tour()) for k in range(COTES)])


def _tour():
    return [(1000 * cos(radians(a + 0.5)), 1000 * sin(radians(a + 0.5))) for a in range(360)]


def test_jardin():
    """EX-31 tient à la forme du jardin, pas à la graine : ses huit tuiles, cent graines."""
    print("\n[C] le jardin entier")
    tuiles, ecos, _, _ = build_world_full()
    x, y = _centre(tuiles)
    pire = 0
    for graine in range(100):
        cotes = {}
        for t in tuiles:
            origine = (t.origin_x_cm - x, t.origin_y_cm - y)
            for coin in SO._coins(ecos[t.tile_id]):
                cotes.setdefault(SO._cote_du_coin(ecos[t.tile_id], graine, coin, origine),
                                 set()).add(t.tile_id)
        pire = max(pire, *map(len, cotes.values()))
    check("une semaine ne touche jamais plus de la moitié des huit tuiles",
          len(tuiles) == 8 and pire <= 4, pire)


def test_tick():
    """Le tick décide, une fois, et rien n'en va au journal."""
    print("\n[C] dans le tick")
    vraie, demandees = RX.semaine_pluvieuse, []
    try:
        RX.semaine_pluvieuse = lambda gs, w: demandees.append(w)      # jamais de pluie
        eng, _ = _monde([(0, 0), (350, 0)])
        eng.game_state["week"] = 30
        eng.tick_semaine()
        check("tick 30 : il regarde la pluie des semaines 29, 28 et 27", demandees == [29, 28, 27],
              demandees)
        check("sans pluie, aucune sortie, mais la réserve se refait",
              all(eng._eco(t).sorties == [] and eng._eco(t).reserves for t in eng.tiles))
        RX.semaine_pluvieuse = lambda gs, w: True
        vus = []
        for _ in range(COTES):
            for t in eng.tiles:
                eco = eng._eco(t)
                eco.om_active.fill(1.5)
                eco.temperature_sol.fill(12)
                eco.humidite.fill(2.0)
                eco.reseaux["humus"] = [[0.6] * eco.cols for _ in range(eco.rows)]
            eng.game_state["log"].clear()
            eng.tick_semaine()
            vus += [k for t in eng.tiles for k in eng._eco(t).sorties]
            journal = " ".join(map(str, eng.game_state["log"])).lower()
        check("avec la pluie, des coprins en trois ticks",
              "coprin" in {k for _, _, k in vus}, len(vus))
        check("rien au journal du tick",
              not any(m in journal for m in ("coprin", "champignon")))
    finally:
        RX.semaine_pluvieuse = vraie


def test_especes():
    print("\n[D] espèces")
    attendu = {"bois": {"pleurote", "hypholome", "collybie"},
               "humus": {"coprin", "rose_des_pres", "clitocybe", "psilocybe"},
               "racines": {"cepe", "amanite_phalloide", "amanite_tue_mouches", "morille"},
               "parasite": {"armillaire", "polypore_bouleau"}}
    vu = {nom: {k for k, e in REGISTRE_FONGIQUE.items() if e.reseau == nom} for nom in FICHES}
    check("chaque espèce montre le réseau que dit la conception", vu == attendu, vu)
    check("son rôle est celui de ce réseau", {k: role_carpophore(k) for k in REGISTRE_FONGIQUE}
          == {k: ROLES[nom] for nom, especes in attendu.items() for k in especes})
    muettes = []
    for cle, esp in REGISTRE_FONGIQUE.items():
        eco = _terrain(24, 24, humus=0.0)
        eco.om_active.fill(0.0)
        labels = {h for hote in esp.hotes for h in (hote, "!" + hote)}
        for r in range(24):
            for c in range(24):
                if esp.reseau == "bois":
                    eco.mycelium.set(r, c, 1.0)
                else:
                    eco.reseaux[esp.reseau][r][c] = 1.0
                if "bois" in esp.substrats:
                    eco.litiere[r][c].append(Parcelle("bois", 1.0))
                if "humus" in esp.substrats:
                    eco.om_active.set(r, c, 2.0)
        racines = {(r, c): labels for r in range(24) for c in range(24)}
        froid, chaud = (int(x) for x in FICHES[esp.reseau].sortie.chaleur)
        semaines = [w for w in range(1, 53) if cle in especes_de_saison(w)]
        vues = set()
        for w in semaines:
            eco.reserves = {n: [0] * 16 for n in FICHES}
            vues |= {k for _, _, k in _semaine(eco, semaine=w, t=(froid + chaud) / 2,
                                               racines=racines)}
        if cle not in vues:
            muettes.append(cle)
    check("les treize peuvent sortir", not muettes, muettes)


def test_lecture():
    print("\n[E] lecture")
    eco = _terrain()
    _semaine(eco)
    avant = json.dumps([eco.sorties, eco.reserves])
    k1, k2 = sample_carpophores(eco, SEED), sample_carpophores(eco, SEED)
    check("regarder deux fois montre deux fois la même chose", k1 == k2 != [])
    check("regarder ne change ni la réserve ni la sortie",
          json.dumps([eco.sorties, eco.reserves]) == avant == json.dumps(json.loads(avant)))
    check("la densité montrée est celle du réseau de l'espèce",
          {k.densite for k in k1} == {0.5}, {k.densite for k in k1})
    tenu = _terrain(humus=0.12)
    _semaine(tenu)
    check("un réseau clairsemé montre au moins un champignon par parcelle sortie",
          len(sample_carpophores(tenu, SEED)) == len(tenu.sorties) > 0)


def _joueur():
    gs = {"current_player": "joueur_1", "week": 1, "log": []}
    vigueur.ensure_player(gs, "joueur_1")
    return gs


def test_beche():
    print("\n[F] bêche")
    eco = _terrain()
    for r in range(COIN):
        for c in range(COIN):
            eco.reseaux["racines"][r][c], eco.reseaux["parasite"][r][c] = 0.7, 0.4
            eco.reseaux["hotes"][r][c] = 0.8
            eco.mycelium.set(r, c, 0.3)
    eco.litiere[1][1].append(Parcelle("bois", 1.0))
    bois_mort = eco.bois_fresh_at(1, 1)
    noms = list(FICHES)
    check("part coupée = le plus dense des trois réseaux blancs", part_coupee(eco, 1, 1) == 0.7)
    seul = _terrain(humus=0.0)
    seul.reseaux["parasite"][1][1] = 0.9
    check("le parasite n'y compte pas", part_coupee(seul, 1, 1) == 0.0)
    avant = {nom: eco.reseau_au_plot(1, 1, nom) for nom in noms}
    actions.grelinette(_joueur(), "joueur_1", eco, 1, 1)
    check("la grelinette ne touche aucun réseau",
          {nom: eco.reseau_au_plot(1, 1, nom) for nom in noms} == avant, avant)
    _semaine(eco)
    sortis = {(k.row, k.col) for k in sample_carpophores(eco, SEED)}
    r, c = min(sortis)
    paye = actions.becher(_joueur(), "joueur_1", eco, r, c)
    check("la bêche rend toujours « payé »", paye is True)
    check("elle vide les quatre réseaux de la parcelle",
          all(eco.reseau_au_plot(r, c, nom) == 0.0 for nom in noms))
    check("et seulement de la parcelle", eco.reseau_au_plot(r, c + 1, "racines") == 0.7
          and part_coupee(eco, r, c) == 0.0)
    check("ses champignons disparaissent aussitôt, pas ceux d'à côté",
          {(k.row, k.col) for k in sample_carpophores(eco, SEED)} == sortis - {(r, c)})
    actions.becher(_joueur(), "joueur_1", eco, 1, 1)
    check("le bois mort et la souche dont vit le parasite restent",
          eco.bois_fresh_at(1, 1) == bois_mort > 0 and eco.reseaux["hotes"][1][1] == 0.8)
    pauvre = _joueur()
    pauvre["vigueur"]["joueur_1"]["courante"] = 0.0
    check("sans Vigueur : ni payé, ni coupé",
          actions.becher(pauvre, "joueur_1", eco, 3, 3) is False
          and eco.reseau_au_plot(3, 3, "racines") == 0.7)


def test_reserve_coupee():
    """EX-23 : sur une terre riche, le réseau est revenu dans la parcelle bêchée bien avant sa
    réserve. Il y est ici plus dense qu'à côté : sans la règle, c'est lui qui sortirait."""
    print("\n[F] la réserve coupée")

    def bechee(cols):
        eco = _terrain()
        for r in range(COIN):
            for c in range(cols):
                couper(eco, r, c)
                eco.reseaux["humus"][r][c] = 0.9
        return eco
    sortis = _une(bechee(COIN // 2))
    check("coin bêché à moitié : la moitié intacte sort, et elle seule",
          len(sortis) == PARCELLES and all(c >= COIN // 2 for _, c, _ in sortis), sortis)
    eco, repos = bechee(COIN), FICHES["humus"].sortie.repos
    attente = next((n for n in range(1, 2 * repos) if _une(eco)), None)
    check("coin bêché en entier : rien, puis il ressort après le repos d'une sortie",
          attente == repos, attente)
    check("la mémoire de la bêche passe au JSON",
          json.loads(json.dumps(eco.coupes)) == eco.coupes == [[repos] * COIN] * COIN)
    couper(eco, 0, 0)
    check("rebêchée : le repos repart de zéro, là seulement",
          eco.coupes[0][0] == 0 and eco.coupes[0][1] == repos)


def main() -> int:
    print("=== test_sorties ===")
    for essai in (test_conditions, test_reserve, test_coins, test_jardin, test_tick,
                  test_especes, test_lecture, test_beche, test_reserve_coupee):
        essai()
    rates = [n for n, ok in base._results if not ok]
    print(f"\n=== test_sorties : {len(base._results) - len(rates)}/{len(base._results)} OK ===")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())
