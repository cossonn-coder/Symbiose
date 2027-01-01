// SYMBIOSE — WorldView.BancPieceAtelier.cs (partial de WorldView, sprint INTÉRIEUR ATELIER ④, D185)
// BANC VM de la pièce de l'ATELIER (`tools/capture_vm.sh -b full --interieur atelier`) : ce qui lui est propre, le
// reste (clichés, clic sur chaque objet, accès, « Prendre » / « Ranger ici ») vit dans WorldView.BancPiece.cs et
// WorldView.BancPieceReel.cs.
//  1. l'Atelier est posé et BÂTI au vrai pont (debug Gaston, site sondé, semaines qui passent) ; en chantier, l'accès
//     doit rester la page en texte ;
//  2. blocs FORGÉS : établi plein, établi mêlé (étau, pierre, meule, brosse, huile ; bêche au manche cassé…) ;
//  3. chaque verbe joué par de vrais clics sur le bloc mêlé, la réponse venant du VRAI moteur (les objets d'établi ont
//     été commandés, les outils rangés ici) : succès, ou refus en mots quand il manque la matière ;
//  4. la pierre portée puis rangée par l'établi, et enfin « Démonter » (confirmation, pièce fermée, page rendue).
// Le monde du banc est modifié : jamais un chemin de jeu. Golden non concerné.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task BatirAtelierBanc()
		{
			foreach (int _ in new[] { 1, 2 }) ReponseOutilDepuisPanneau(_bridge.DebugAtelier());
			var site = SiteAtelier();
			if (site == null) { GD.Print("[BancPiece] ÉCHEC : aucun site accepté pour l'atelier"); return; }
			var (tile, x, y) = site.Value;
			// L'arrosoir passe le chantier dehors : il rouille pour de vrai, EntretienReel aura de quoi brosser. (Au
			// départ du jeu, les outils dorment à l'abri depuis D149 : sans cela il reste comme neuf.)
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("arrosoir"));
			ReponseOutilDepuisPanneau(_bridge.PoserOutil("arrosoir", BancPoseCm.X, BancPoseCm.Y));
			ReponseOutilDepuisPanneau(_bridge.PoserAtelier(tile, x, y, 0));
			OuvrirConsultation("Atelier");
			await Images(3);
			bool page = !AtelierBati && _piece == null && IsInstanceValid(_consultation);
			GD.Print($"[BancPiece] chantier → page en texte : {(page ? "ok" : "ÉCHEC")}");
			_consultation?.Fermer();
			for (int s = 0; s < 5 && !AtelierBati; s++)
				if (_bridge.StepWeek() is GDict snap) ApplySnapshot(snap, fade: false);
			await Images(3);
			GD.Print($"[BancPiece] atelier bâti : {(AtelierBati ? "ok" : "ÉCHEC")}");
		}

		// Tout ce qui a sa place ici y est rangé, au vrai pont (après ToutPosseder).
		private void RangerALAtelier()
		{
			foreach (string id in new List<string>(_outils.Keys))
			{
				if (_outils[id].Lieu == "atelier" || id is "pots" or "voile" or "composteur" or "broyeur") continue;
				ReponseOutilDepuisPanneau(_bridge.SaisirOutil(id));
				ReponseOutilDepuisPanneau(_bridge.RangerOutil(id, "atelier"));
			}
		}

		private async Task VerbesAtelierReels()
		{
			await GesteSurReel();
			await VerbeAtelier("hache —", "affûté", "Affûter à la meule");
			await VerbeAtelier("scie —", "affûté", "Affûter à la pierre");
			await EntretienReel();
			await VerbeAtelier("arrosoir —", "dérouillé", "Dérouiller");
			await VerbeAtelier("pioche —", "manche huilé", "Huiler le manche");
			// Fagot forgé, inconnu du moteur : le refus prouve que l'outil et le fagot choisis lui sont parvenus.
			await VerbeAtelier("bêche —", "pas de bois droit", "Emmancher avec…", "fagot de frêne, droit, gros comme un manche à balai, long, sec");
			await VerbeAtelier("établi", "tresser", "Tresser un panier d'osier");
			await VerbeAtelier("établi", "tuteurs|brins droits", "Tailler des tuteurs avec…", "fagot de noisetier, droit, gros comme le doigt, long, sec");
			await EmmancherReel();
			await ConstruireReel();   // après : il coupe lui aussi au saule
			await PierreParLEtabli();
		}

		// Un verbe sur le bloc mêlé : vrais clics (et sous-menu), réponse du vrai moteur.
		private async Task VerbeAtelier(string objet, string attendu, params string[] lignes)
		{
			var bloc = BlocAtelierMele();
			var p = PieceBanc(() => bloc);
			p.SurReponse = ReponseOutilDepuisPanneau;
			await Images(2);
			if (p.PointDe(objet) is Vector2 pt) await ClicReel(pt);
			foreach (string ligne in lignes)
				if (p.BoutonsMenu().Find(b => b.Text == ligne) is Button b) await ClicReel(b.GetGlobalRect().GetCenter());
				else GD.Print($"[BancPiece] ÉCHEC : pas de « {ligne} » sur « {objet} »");
			await JouerSiJeu(p, 22.5f);   // blocs forgés sans `etabli` : angle par défaut
			bool ok = System.Array.Exists(attendu.Split('|'), p.MessageAffiche.Contains);
			GD.Print($"[BancPiece] {objet} {string.Join(" > ", lignes)} : {(ok ? "ok" : "ÉCHEC")} — « {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}

		// La pierre n'a pas de silhouette : prise ici, c'est l'établi qui propose de la ranger.
		private async Task PierreParLEtabli()
		{
			bool pris = await VerbeReel("pierre à aiguiser —", "Prendre") && _outils["pierre"].Lieu == "main";
			if (IsInstanceValid(_piece)) _piece.Fermer();
			await Images(2);
			bool range = await VerbeReel("établi", "Ranger ici : pierre à aiguiser") && _outils["pierre"].Lieu == "atelier";
			if (IsInstanceValid(_piece)) _piece.Fermer();
			await Images(2);
			GD.Print($"[BancPiece] pierre prise puis rangée par l'établi : {(pris && range ? "ok" : "ÉCHEC")}");
		}

		private async Task DemonterReel()
		{
			await VerbeReel("établi", "Démonter l'atelier…");
			await ClichePieceImage("piece_atelier_demonter.png");
			var b = _piece?.BoutonsMenu().Find(x => x.Text.StartsWith("Oui"));
			if (b != null) await ClicReel(b.GetGlobalRect().GetCenter());
			bool ok = _piece == null && !AtelierBati && _outils["beche"].Lieu == "abri" && _outils["hache"].Lieu == "appentis";
			GD.Print($"[BancPiece] démonter : {(ok ? "ok" : "ÉCHEC")} — « {_lastActionMsg} », étau : {_outils["etau"].Lieu}");
		}

		private static readonly string[] EtabliBanc = { "pierre", "meule", "etau", "brosse", "huile_lin", "enclumette", "lime" };

		private static GDict BlocAtelierPlein()
		{
			var outils = new GArray();
			foreach (string o in OutilNode.Outils) outils.Add(Outil(o, o == "broyeur" ? "abri" : "atelier", "neuf"));
			foreach (string o in EtabliBanc) outils.Add(Outil(o, "atelier", "neuf"));
			return new GDict { ["outils"] = outils, ["materiel_possede"] = new GArray(), ["appentis"] = AppentisBanc() };
		}

		private static GDict BlocAtelierMele()
		{
			var outils = new GArray
			{
				Outil("secateur", "abri", "neuf"), Outil("coupe_branches", "main", "neuf"), Outil("scie", "atelier", "emousse"),
				Outil("serpe", "atelier", "rouille", "manche_use"), Outil("hache", "atelier", "emousse"),
				Avec(Outil("pioche", "atelier", "neuf"), "huilé"), Outil("beche", "atelier", "emousse", "manche_casse"),
				Outil("grelinette", "jardin", "neuf"), Outil("arrosoir", "atelier", "rouille"), Outil("broyeur", "atelier", "neuf"),
				Outil("lime", "porte", "neuf"),
			};
			foreach (string o in new[] { "pierre", "meule", "etau", "brosse", "huile_lin" }) outils.Add(Outil(o, "atelier", "neuf"));
			return new GDict { ["outils"] = outils, ["materiel_possede"] = new GArray(), ["appentis"] = AppentisBanc() };
		}

		private static GDict Avec(GDict outil, string huile)
		{
			outil["huile"] = huile;
			outil["pieces"] = new GDict { ["manche"] = 1.0 };
			return outil;
		}

		private static GDict AppentisBanc()
		{
			var manche = Fagot(901, "fagot de frêne, droit, gros comme un manche à balai, long, sec", "une brassée");
			manche["recettes"] = new GArray { "manche" };
			var tuteurs = Fagot(902, "fagot de noisetier, droit, gros comme le doigt, long, sec", "une brassée");
			tuteurs["recettes"] = new GArray { "tuteurs" };
			return new GDict { ["fagots"] = new GArray { manche, tuteurs }, ["bois_mele"] = default, ["osier"] = true,
				["feuilles"] = default, ["paniers"] = 0, ["tas"] = "moyen" };
		}
	}
}
