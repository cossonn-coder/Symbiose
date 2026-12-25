"""
SYMBIOSE — tests/test_faune_endormie.py
La faune allégée (relève des vivaces ④, EX-2) ne change RIEN à ce que le jardin vit ni à ce
que le joueur voit :
  1. SEUIL       — sous `SEUIL_VUE`, une bête n'est ni peinte ni en vol ;
  2. MÊME JARDIN — le même monde joué avec et sans le raccourci du sommeil : mêmes densités,
     mêmes plantes, et même activité, même faim pour toute bête visible ;
  3. EXCEPTIONS  — la dernière semaine du sommeil est calculée, et les bêtes nées d'une larve
     (papillon, syrphe) ne sautent rien ;
  4. CARNET      — une lecture partagée n'est modifiée par aucune de ses lectrices, et le
     carnet est refermé après la passe.

Lancement (depuis data/code/) :
  python3 -m tests.test_faune_endormie
"""
import sys

from fields import Structure
from fields.population import peindre_presence
from fields.population import lectures, registry
from fields.population.field import SEUIL_VUE, PopulationField
from fields.population.perception import SEUIL_PRESENCE
from tools.simserver.server import SimServer

SEMAINES = 110                                   # deux hivers entiers


def _check(cond, label):
    print(f"[endormie] {label} : {'OK' if cond else 'ÉCHEC'}")
    assert cond, label


def _monde():
    """Deux tuiles, avec de la paille et du bois mort où les bêtes s'abritent."""
    srv = SimServer()
    assert srv.cmd_init({"config": "smoke", "seed": 42})["ok"]
    for eco in srv.engine.game_state["eco"].values():
        eco.paillage.data = [[0.5] * eco.cols for _ in range(eco.rows)]
        eco.structures.append(Structure(kind="pile", plot=(1, 1)))
    return srv.engine


def _peupler(moteur):
    """Chaque espèce est nombreuse la veille de son sommeil : on la voit donc dormir.
    Jamais pendant : dans le jeu, rien n'ajoute de bêtes à une espèce endormie, sauf la
    métamorphose, et ces deux-là ne sautent rien."""
    semaine = moteur.game_state["week"] % 52 + 1             # celle qui va être jouée
    for eco in moteur.game_state["eco"].values():
        for pf in eco.populations.values():
            if pf._eveil(semaine) > 0.0 and pf._eveil(semaine % 52 + 1) <= 0.0:
                pf.data = [[0.8] * eco.cols for _ in range(eco.rows)]


def _releve(moteur) -> tuple:
    """(densités et plantes, activité et faim de ce qui se voit) de la semaine."""
    gs = moteur.game_state
    vivant, vu = [], []
    for tuile in gs["tiles"]:
        eco = gs["eco"][tuile.tile_id]
        vivant.append([pf.data for pf in eco.populations.values()])
        vivant.append([(p.name, p.position, p.vitalite) for p in tuile.plants if p.is_alive])
        lieux = {(s.guild, s.row, s.col) for pf in eco.populations.values()
                 for s in peindre_presence(pf, gs["seed"])}
        lieux |= {(a.guild, a.row, a.col) for a in eco.foragers or ()}
        vu += [(tuile.tile_id, nom, r, c, eco.populations[nom].activite(r, c),
                eco.populations[nom].faim(r, c)) for nom, r, c in sorted(lieux)]
    return repr(vivant), vu


def test_seuil():
    _check(SEUIL_VUE < SEUIL_PRESENCE, "sous le seuil, rien n'est peint")
    maxima = [v.n_max for nom, v in vars(registry).items() if nom.startswith("_FORAGER_")]
    _check(len(maxima) == 5 and all(round(SEUIL_VUE * n) == 0 for n in maxima),
           "sous le seuil, aucun butineur en vol")


def test_meme_jardin():
    """Joue le même monde deux fois, et note au passage ce qui a été sauté."""
    sautees, vrai = [], PopulationField._dort_sans_temoin

    def note(self, semaine):
        dort = vrai(self, semaine)
        if dort:
            sautees.append((self.spec.name, self.spec.nait_de_larve,
                            self._eveil(semaine), self._eveil(semaine % 52 + 1)))
        return dort

    leger, entier = _monde(), _monde()
    vus = ecarts = 0
    try:
        for _ in range(SEMAINES):
            _peupler(leger), _peupler(entier)
            PopulationField._dort_sans_temoin = note
            leger.tick_semaine()
            PopulationField._dort_sans_temoin = lambda self, semaine: False
            entier.tick_semaine()
            a, b = _releve(leger), _releve(entier)
            ecarts += a != b
            vus += len(a[1])
    finally:
        PopulationField._dort_sans_temoin = vrai
    _check(ecarts == 0, f"même jardin sur {SEMAINES} semaines ({vus} bêtes vues)")
    _check(vus > 0 and len(sautees) > 100, f"le raccourci sert ({len(sautees)} semaines sautées)")
    _check(all(eveil <= 0.0 and demain <= 0.0 for _, _, eveil, demain in sautees),
           "la dernière semaine du sommeil est calculée")
    _check(not any(larve for _, larve, _, _ in sautees),
           "une bête née d'une larve ne saute rien")


def test_nees_de_larve():
    eco = next(iter(_monde().game_state["eco"].values()))
    noms = {nom for nom, pf in eco.populations.items() if pf.spec.nait_de_larve}
    _check(noms == {"papillon", "syrphe"}, "papillon et syrphe naissent d'une larve")


def test_carnet():
    """Chaque grille gardée est la même à la fin de la passe qu'à sa première lecture."""
    moteur, vrai, gardes, abimees = _monde(), lectures._garder, {}, []

    def garder(eco, cle, calcul):
        valeur = vrai(eco, cle, calcul)
        if eco.lectures_faune is not None:
            avant = gardes.setdefault((id(eco.lectures_faune), cle), (eco.lectures_faune, repr(valeur)))
            if avant[1] != repr(valeur):
                abimees.append(cle)
        return valeur

    lectures._garder = garder
    try:
        for _ in range(60):
            moteur.tick_semaine()
    finally:
        lectures._garder = vrai
    abimees += [cle for (_, cle), (carnet, texte) in gardes.items() if repr(carnet[cle]) != texte]
    _check(gardes and not abimees, f"{len(gardes)} lectures partagées, aucune abîmée")
    _check(all(e.lectures_faune is None for e in moteur.game_state["eco"].values()),
           "le carnet est refermé après la passe")


def main() -> int:
    test_seuil()
    test_nees_de_larve()
    test_meme_jardin()
    test_carnet()
    print("[endormie] TOUS LES TESTS PASSENT")
    return 0


if __name__ == "__main__":
    sys.exit(main())
