"""
SYMBIOSE — bancs/ (paquet)
Registre des BANCS D'ESSAI : `BANCS[nom]` → fabrique `() -> (tiles, ecos, house,
banque)`. Une fabrique compose un monde paramétré qui force UNE condition
observable (cf. base.py). Le serveur (`cmd_init`) branche `config in BANCS` après
les cas `smoke`/`full` : `init config="<nom>"` monte le banc, sans toucher le
golden (les bancs ne sont jamais montés pour smoke/full).

Les tronçons ②③④ ajoutent leurs entrées ici (édaphique, climatique, biotique).
"""
from .climatique import (secheresse_sable, acclimatation, ombre_dense,
                         pluie_thermique, germination_multifacteur,
                         effondrement, pluie_continue, pluie_continue_post_init)
from .edaphique import (chlorose_acidophile, asphyxie_argile, carence_npk,
                       rotation_inoculum)
from .hydrologie import tourbiere
from .biotique import (infestation_ravageur, verger_floraison, semis_tempere,
                       etalement_floraison, grimpantes, floraison_saisons)
from .succession import succession_bascule
from .croissance import vieux_pommier, foret_ports
from .luxuriance import luxuriance
from .diversite import diversite_fondatrice
from .lignees import lignees
from .modele_spatial import modele_spatial
from .planche_especes import planche_especes, accroches_adultes
from .lianes import liane_relais
from .verger_mur import verger_mur
from .ombre_mur import ombre_mur, post_init as _ombre_mur_post_init
from .houppiers import houppiers, houppiers_25
from . import palette_gestes as _palette_gestes
from . import courrier as _courrier
from . import peripherie as _peripherie
from . import ouvrages_lisiere as _ouvrages_lisiere
from . import franchissements_lisiere as _franchissements
from . import rivieres_confluence as _confluence
from . import nucleation as _nucleation
from . import acces_gestes as _acces_gestes
from . import sol_canvas as _sol_canvas
from . import objet_en_main as _objet_en_main
from . import gestes_lisibles as _gestes_lisibles
from . import niche_thermique as _niche_thermique
from . import caracteres_vivants as _caracteres_vivants
from . import plante_vivante as _plante_vivante
from . import stress_au_bilan as _stress_au_bilan
from . import depart_jardin as _depart_jardin
from . import sous_sol as _sous_sol
from . import deux_terres as _deux_terres
from . import racines as _racines
from . import reseaux as _reseaux
from . import releve as _releve
from . import recolte_gardee as _recolte_gardee

BANCS = {
    "secheresse_sable": secheresse_sable,
    "acclimatation": acclimatation,
    "ombre_dense": ombre_dense,
    "pluie_thermique": pluie_thermique,
    "germination_multifacteur": germination_multifacteur,
    "effondrement": effondrement,
    "pluie_continue": pluie_continue,      # TEST seulement (D111 ①e, D-pluie)
    "chlorose_acidophile": chlorose_acidophile,
    "asphyxie_argile": asphyxie_argile,
    "carence_npk": carence_npk,
    "rotation_inoculum": rotation_inoculum,
    "tourbiere": tourbiere,
    "infestation_ravageur": infestation_ravageur,
    "verger_floraison": verger_floraison,
    "semis_tempere": semis_tempere,
    "etalement_floraison": etalement_floraison,
    "floraison_saisons": floraison_saisons,
    "grimpantes": grimpantes,
    "succession_bascule": succession_bascule,
    "vieux_pommier": vieux_pommier,
    "foret_ports": foret_ports,
    "luxuriance": luxuriance,
    "diversite_fondatrice": diversite_fondatrice,
    # génétique infinitésimale ④ (D139) : tomates fixées, courgettes mêlées, basilics du pool.
    "lignees": lignees,
    "modele_spatial": modele_spatial,
    "planche_especes": planche_especes,
    "accroches_adultes": accroches_adultes,
    "liane_relais": liane_relais,
    "verger_mur": verger_mur,
    "ombre_mur": ombre_mur,          # OMBRES MURS ② (D156) : ombres montant sur la façade sud
    "houppiers": houppiers,
    "houppiers_25": houppiers_25,
    "palette_gestes": _palette_gestes.palette_gestes,
    "courrier": _courrier.courrier,
    "peripherie": _peripherie.peripherie,
    # rivière & chemin en splats ④ : seuil, rigole, restes d'ouvrage, mare de lisière.
    "ouvrages_lisiere": _ouvrages_lisiere.ouvrages_lisiere,
    # rivière & chemin en splats ⑥ : le chemin franchit une rivière / monte une falaise.
    "chemin_riviere": _franchissements.chemin_riviere,
    "chemin_falaise": _franchissements.chemin_falaise,
    # retouches rivière & chemin ⑤ (D157) : deux rivières voisines → confluence au coin NE.
    "rivieres_confluence": _confluence.rivieres_confluence,
    "nucleation": _nucleation.nucleation,  # zoochorie ⑦ : perchoir, mort debout, hêtraie
    # accès aux gestes ④ : toutes les portes à portée, RIEN d'ouvert d'avance.
    "acces_gestes": _acces_gestes.acces_gestes,
    # gestes lisibles ③ : chaque trace au sol, paillis, cuvette, couché, sec, tas.
    "sol_canvas": _sol_canvas.sol_canvas,
    # gestes lisibles ④ : objet en main, fruits mûrs/verts, pot, habitat, banque.
    "objet_en_main": _objet_en_main.objet_en_main,
    # gestes lisibles ⑥ : une cible valide par geste + plan de test (touche B).
    "gestes_lisibles": _gestes_lisibles.gestes_lisibles,
    # niche thermique ⑤ (D139) : canicule (soleil sec / arrosé / ombre) + automne
    # (basilic nu / paillé / voilé, mâche, seigle).
    "niche_thermique": _niche_thermique.niche_thermique,
    # caractères vivants ⑥ (D139) : une rangée par signe visible, triée par le caractère.
    "caracteres_vivants": _caracteres_vivants.caracteres_vivants,
    # plante vivante ⑥ (D140 G) : limaces (semis/chêne), ombre, refeuillaison, souche.
    "plante_vivante": _plante_vivante.plante_vivante,
    # stress au bilan ⑤ (D140 G) : une plante par cause de mort, côte à côte.
    "stress_au_bilan": _stress_au_bilan.stress_au_bilan,
    # départ du jardin ⑥ (D140 C) : pots dedans/dehors, repiqué trop tôt, graines.
    "depart_jardin": _depart_jardin.depart_jardin,
    # sous-sol commun ⑤ : le pommier du bord et la terre d'en face ; semer au pied d'un arbre.
    "allee": _sous_sol.allee,
    "pied_arbre": _sous_sol.pied_arbre,
    # trois profondeurs ⑤ : neuf plantains sur sable, sur terre, sur argile.
    "deux_terres": _deux_terres.deux_terres,
    # nourriture et racines ④ : racines courtes ou profondes ; terre riche ou pauvre en
    # phosphore ; un gros arrosage rare ou un petit souvent.
    "lignees_racines": _racines.lignees_racines,
    "phosphore": _racines.phosphore,
    "arrosages": _racines.arrosages,
    # réseaux de champignons ④ : ce que laisse la moutarde ; la terre couverte l'hiver ;
    # la souche déjà prise ; le parasite et quatre pommiers.
    "moutarde_ble": _reseaux.moutarde_ble,
    # … et la même terre un an plus tard, plantains plantés à temps : rien à faire, regarder.
    "moutarde_puis_plantain": _reseaux.moutarde_ble,
    "moutarde_ble_couvert": _reseaux.moutarde_ble_couvert,
    "souches": _reseaux.souches,
    "souches_arbres": _reseaux.souches_arbres,
    # relève des vivaces ⑤ : la touffe qui passe l'allée ; ce que mange chaque ravageur.
    "touffes_allee": _releve.touffes_allee,
    "menu_ravageurs": _releve.menu_ravageurs,
    # récolte gardée ④ (D137) : un pied mûr par organe, un bac, une réserve garnie.
    "recolte_gardee": _recolte_gardee.recolte_gardee,
}

# Hook POST-INIT par banc (palette de gestes ⑤) : callback OPTIONNEL `(game_state,
# player) -> None` appelé par `cmd_init` APRÈS la construction du moteur ET l'opt-in
# Vigueur — le SEUL point où l'état JOUEUR (maîtrise, gestes débloqués) existe (la
# fabrique de banc ne renvoie que le monde, pas le game_state). Le banc « palette »
# s'en sert pour OUVRIR d'emblée les gestes savants (bouturer/greffer) sans jouer
# jusqu'à la maîtrise réelle. Banc sans hook → absent → cmd_init ne fait rien de plus
# (comportement inchangé, golden NEUTRE : smoke/full ne sont pas des bancs).
BANC_POST_INIT = {"palette_gestes": _palette_gestes.post_init,
                  "ombre_mur": _ombre_mur_post_init,   # D156 ③ : conteneurs receveurs
                  "courrier": _courrier.post_init,
                  # `peripherie` (D73 ⑦) : POSE la ceinture contrastée dans
                  # `game_state["ceinture"]` (la fabrique ne rend que le monde) et
                  # met les outils de paysage en poche → les 7 gestes sont
                  # cliquables dès l'ouverture.
                  "peripherie": _peripherie.post_init,
                  # `ouvrages_lisiere` (D155 ④) : ceinture des 4 ouvrages d'eau.
                  "ouvrages_lisiere": _ouvrages_lisiere.post_init,
                  # `chemin_riviere` / `chemin_falaise` (D155 ⑥) : boîte + ceinture
                  # tournée vers le bord du chemin (passerelle / marches).
                  "chemin_riviere": _franchissements.post_init_riviere,
                  "chemin_falaise": _franchissements.post_init_falaise,
                  # `rivieres_confluence` (D157 ⑤) : rivières nord + est, forêt, friche.
                  "rivieres_confluence": _confluence.post_init,
                  # `pluie_continue` (D111 ①e) : impose la pluie (`temps_impose`) chaque
                  # semaine (banc de TEST ; jamais en jeu, D-pluie).
                  "pluie_continue": pluie_continue_post_init,
                  # `nucleation` (zoochorie ⑦) : pose une hêtraie au nord (apport geai).
                  "nucleation": _nucleation.post_init,
                  # `acces_gestes` (④) : ceinture + Vigueur large, AUCUN déblocage.
                  "acces_gestes": _acces_gestes.post_init,
                  # `sol_canvas` (gestes lisibles ③) : gestes joués par leur façade,
                  # traces écrites puis antidatées.
                  "sol_canvas": _sol_canvas.post_init,
                  # `objet_en_main` (gestes lisibles ④) : gestes savants ouverts, fruits
                  # mûris, pot posé par sa façade.
                  "objet_en_main": _objet_en_main.post_init,
                  # `gestes_lisibles` (⑥) : gestes gatés ouverts, fruits mûris, pot posé.
                  "gestes_lisibles": _gestes_lisibles.post_init,
                  # `niche_thermique` (D139 ⑤) : germination férale coupée (squelettes).
                  "niche_thermique": _niche_thermique.post_init,
                  # `plante_vivante` (D140 G ⑥) : germination férale coupée.
                  "plante_vivante": _plante_vivante.post_init,
                  # `stress_au_bilan` (D140 G ⑤) : germination férale coupée.
                  "stress_au_bilan": _stress_au_bilan.post_init,
                  # `depart_jardin` (D140 C ⑥) : godets, tomate repiquée trop tôt,
                  # gestes de pot ouverts, germination férale coupée.
                  "depart_jardin": _depart_jardin.post_init,
                  # sous-sol commun ⑤ : ni l'un ni l'autre n'a d'herbes sauvages ; le pot et
                  # `epandre` de `allee`, les deux ronds de graines de `pied_arbre`.
                  "allee": _sous_sol.post_init_allee,
                  "pied_arbre": _sous_sol.post_init_pied_arbre,
                  # trois profondeurs ⑤ : pas d'herbes sauvages ; N, P, K tenus égaux.
                  "deux_terres": _deux_terres.post_init,
                  # nourriture et racines ④ : pas d'herbes sauvages.
                  "lignees_racines": _racines.post_init,
                  "phosphore": _racines.post_init,
                  "arrosages": _racines.post_init,
                  # réseaux de champignons ④ : pas d'herbes sauvages ; ni gelée tardive, au premier.
                  "moutarde_ble": _reseaux.post_init_moutarde_ble,
                  # le même monde, joué jusqu'à la semaine 59 par le vrai moteur.
                  "moutarde_puis_plantain": _reseaux.post_init_moutarde_puis_plantain,
                  "moutarde_ble_couvert": _reseaux.post_init,
                  "souches": _reseaux.post_init,
                  "souches_arbres": _reseaux.post_init,
                  # relève des vivaces ⑤ : pas d'herbes sauvages.
                  "touffes_allee": _releve.post_init,
                  "menu_ravageurs": _releve.post_init,
                  # récolte gardée ④ : fruits mûris, appentis et réserve posés.
                  "recolte_gardee": _recolte_gardee.post_init}

# PLAN DE TEST par banc (gestes lisibles ⑤, `plan_test.py`) : liste ordonnée
# `(verbe, cible[, cible2])` que la vue déroule comme des clics du joueur (touche B).
# Banc sans plan → absent → la commande `plan_test` renvoie une liste vide.
BANC_PLAN_TEST = {"sol_canvas": _sol_canvas.PLAN_TEST,
                  "gestes_lisibles": _gestes_lisibles.PLAN_TEST}
# Seed IMPOSÉ par banc (effondrement météo ④). La plupart des bancs sont neutres au
# seed (ils forcent leur condition par composition) → repli sur le défaut du serveur.
# `effondrement` fait EXCEPTION : il met en scène le collapse DÉTERMINISTE du seed
# 12345 (Grêle locale sévère semaine 218) — sans ce seed, la météo seedée ne pose
# aucune catastrophe à la fenêtre observée. Lu par `cmd_init` (banc absent → défaut
# serveur → comportement inchangé ; un `msg["seed"]` explicite reste prioritaire pour
# l'oracle/tests). golden NEUTRE : smoke/full ne sont pas des bancs.
BANC_SEED = {"effondrement": 12345}

# Semaine de départ par banc (retour F5 Nico 2026-07-04). La plupart démarrent à
# `week=1` (début printemps) — repli par défaut. `grimpantes` observe des FRILEUSES
# (haricot/jasmin) qu'un départ début printemps fige sous le seuil de croissance
# (~5 °C) pendant des semaines : on le décale à MI-PRINTEMPS pour voir la grimpe
# tout de suite. D122 ③ (année depuis l'équinoxe) : s9 ≈ mi-mai, T ≈ 13 °C — encore
# le printemps, au-dessus de tous les seuils de croissance → départs 9 / 12 / 20
# conservés (intentions écrites toujours remplies). Lu par `cmd_init` (banc absent → 1 → comportement inchangé,
# golden NEUTRE : smoke/full ne sont pas des bancs).
# `diversite_fondatrice` sème du TOURNESOL (t_germ_opt=20, sol chaud requis) : un
# départ début printemps fige la levée sous le seuil thermique pendant des semaines.
# Décalé MI-PRINTEMPS pour voir la désynchronisation des rythmes tout de suite.
# `foret_ports` (D91 ④) démarre en PLEIN ÉTÉ (semaine 20) : la densité foliaire
# du snapshot dérive de la saison (`foliage_density_at`) — un départ hiver
# montrerait les 8 CADUCS nus (seuls sapin/pommier persistants garderaient un
# feuillage). L'été donne les 10 couronnes pleines et sans coloration automnale,
# pour lire chaque PORT habillé (le banc n'observe PAS le rythme phénologique).
BANC_WEEK_DEPART = {"grimpantes": 9, "luxuriance": 9, "diversite_fondatrice": 9,
                    "foret_ports": 20,
                    # `secheresse_sable` (D199 f) : début d'été, comme son oracle ; semaine 1,
                    # le basilic gèle avant d'avoir soif.
                    "secheresse_sable": 13,
                    # `lignees` (D139 ④) : fin de printemps (≈ fin mai) ; avec les 12
                    # semaines de warmup du F5, on arrive en fin d'été (S22), pieds en
                    # fleurs et en fruits : hauteurs et floraisons se comparent.
                    "lignees": 10,
                    # `planche_especes` (FORMES DES PLANTES ①) : plein été, même raison.
                    "planche_especes": 20,
                    "accroches_adultes": 20,
                    # `liane_relais` (HOUPPIER ②) : même raison, feuillage et lianes en pleine pousse.
                    "liane_relais": 20,
                    # `houppiers` (HOUPPIER ④) : même raison, couronnes pleines.
                    "houppiers": 20, "houppiers_25": 20,
                    # `effondrement` (④) démarre SEMAINE 217 (an 5) : le ciel est
                    # déjà au plomb à l'arrivée (convergence 2.0) et le reste ; deux
                    # pas de simulation amènent la frappe de Grêle locale (semaine 218)
                    # → la moitié voilée garde un noyau vivant, la moitié nue est fauchée.
                    # Compromis contraste/anticipation (cf. climatique.effondrement) —
                    # calibrage F5.
                    # D122 ③ : ex-1309/1310 — les fenêtres d'aléas au mois réel ont fait
                    # de la frappe de 1310 un Orage ; 218 = Grêle i=2.0, ciel à 2.0 dès 215.
                    "effondrement": 217,
                    # `courrier` (D79 ⑤) démarre SEMAINE 12 (fin de printemps, sol
                    # réchauffé) : les lettres sont POSÉES au post_init (pas via les
                    # jalons de saison), mais un départ tardif évite de figer lavande /
                    # trèfle sous le seuil thermique — le panneau montre des avancements
                    # diégétiques qui bougent plutôt que « rien ne pousse ».
                    "courrier": 12,
                    # `acces_gestes` (④) démarre SEMAINE 24 (fin d'été) : tous les
                    # jalons de saison des lettres qui enseignent sont passés (le
                    # dernier, l'essaim, est à 24) → le courrier arrive tout de suite.
                    "acces_gestes": 24,
                    # `niche_thermique` (D139 ⑤) : s20 + warmup court (BANC_WARMUP) → la vue
                    # ouvre en s22, deux semaines avant la canicule du seed 42 (s24) ; la
                    # canicule de s16 est passée avant la plantation, l'automne suit.
                    "niche_thermique": 20,
                    # `caracteres_vivants` (D139 ⑥) : même départ que `lignees` → la vue
                    # ouvre en s22, bourraches et phacélies en fleur, tomates nouées.
                    "caracteres_vivants": 10,
                    # `plante_vivante` (D140 G ⑥) : début juin, végétation pleine ; sans
                    # warmup (③) la vue ouvre en s12 — consoudes broutées à 0,2, poivrons
                    # à l'ombre morts en s18-s20 [seed 42, n=1].
                    "plante_vivante": 12,
                    # `stress_au_bilan` (D140 G ⑤) : même départ que `plante_vivante`
                    # (début juin, le poivron à l'ombre y meurt de faim), sans warmup.
                    "stress_au_bilan": 12,
                    # `depart_jardin` (D140 C ⑥) : début avril, la gelée tardive devant.
                    "depart_jardin": _depart_jardin.SEMAINE_OUVERTURE,
                    # `arrosages` (nourriture et racines ④) : mai, vingt semaines devant lui
                    # avant la fin de l'été. Les deux autres bancs partent en semaine 1.
                    "arrosages": _racines.SEMAINE_ARROSAGES,
                    # réseaux de champignons ④ : la moutarde d'hiver se sème en septembre ;
                    # l'arbre affaibli entre dans l'été. Les deux autres partent en semaine 1.
                    "moutarde_ble_couvert": _reseaux.SEMAINE_COUVERT,
                    "souches_arbres": _reseaux.SEMAINE_ARBRES,
                    # relève des vivaces ⑤ : fin mai, le basilic ne gèle plus.
                    "menu_ravageurs": _releve.SEMAINE_MENU,
                    "recolte_gardee": _recolte_gardee.SEMAINE}

# WARMUP F5 par banc (niche thermique ⑤) : semaines que la vue simule avant le premier
# dessin, à la place de son défaut (`WorldView.WarmupWeeks`, 12). Le pont le renvoie à
# l'`init` (clé `warmup`) ; une capture VM (`-w`) reste prioritaire. Banc absent → le
# défaut de la vue (comportement inchangé). `niche_thermique` ouvre JUSTE AVANT la
# canicule : douze semaines de warmup la feraient passer hors champ.
# `plante_vivante` (③ lisibilité du bilan) : AUCUN warmup — la vue ouvre sur l'état
# posé par la fabrique (consoudes broutées à 0,2 de feuillage) ; une semaine de warmup
# les montrait déjà refaites à 0,35 (refeuillaison ≤ 0,15/sem, `sim/bilan.py`).
BANC_WARMUP = {"niche_thermique": 2, "plante_vivante": 0, "stress_au_bilan": 0,
               # `secheresse_sable` (D199 f) : la soif se voit à l'ouverture ; douze semaines
               # plus tard, la pluie l'a effacée.
               "secheresse_sable": 0,
               # `depart_jardin` (⑥) : la vue ouvre AVANT la gelée — on voit geler.
               "depart_jardin": 0,
               # sous-sol commun ⑤ : on épand avant que rien ne bouge, on voit lever.
               "allee": 0, "pied_arbre": 0,
               # trois profondeurs ⑤ : les trois terres pleines, avant la première pluie.
               "deux_terres": 0,
               # nourriture et racines ④ : le jour où l'on commence à compter.
               "lignees_racines": 0, "phosphore": 0, "arrosages": 0,
               # réseaux de champignons ④ : semaines comptées depuis l'ouverture.
               "moutarde_ble": 0, "moutarde_puis_plantain": 0,
               "moutarde_ble_couvert": 0, "souches": 0,
               "souches_arbres": 0,
               # relève des vivaces ⑤ : on bêche avant la première pousse ; idem, on compte.
               "touffes_allee": 0, "menu_ravageurs": 0,
               # récolte gardée ④ : les fruits mûrs et les fraises de la semaine.
               "recolte_gardee": 0}


def banc_categorie(nom: str) -> str:
    """Catégorie d'un banc = le MODULE thématique d'où vient sa fabrique
    (`bancs.climatique` → "climatique"). DÉRIVÉE, pas maintenue à la main : un
    banc neuf hérite tout seul de la catégorie de son fichier, aucune table à
    resynchroniser (le piège des menus qui mentent, D47). Repli "divers" si le
    module n'est pas résolvable (fabrique anonyme, lambda…)."""
    fabrique = BANCS.get(nom)
    module = getattr(fabrique, "__module__", "") or ""
    cat = module.rsplit(".", 1)[-1]
    return cat if cat and cat != "__init__" else "divers"
