// SYMBIOSE — WorldView.BancPiece.cs (partial de WorldView, sprint INTÉRIEUR APPENTIS ④, D166)
// BANC VM de la PIÈCE DE L'APPENTIS (les « yeux » de l'agent avant le F5, pas un livrable joueur).
// `tools/capture_vm.sh -b full --interieur` → `--capture-interieur=DOSSIER` ; trois états :
//  1. VIDE de départ : le vrai bloc joueur du pont (monde full à son ouverture) — `piece_vide.png` ;
//  2. PLEIN : tous les outils rangés neufs, pots, voile, tuteurs, 2 paniers, osier, 8 fagots (la
//     pile atteint son plafond : la botte du haut dit les autres), bois mêlé et feuilles en gros —
//     `piece_plein.png`, `piece_plein_bulle.png` (survol de la botte du haut) ;
//  3. MÊLÉ : outils ailleurs → silhouettes (en main, porté, au jardin, à l'atelier, au colis), un
//     rouillé, un émoussé, un manche cassé, un objet sans place (composteur : ignoré au journal) —
//     `piece_mele.png`, `piece_mele_bulle.png` (silhouette survolée), `piece_mele_menu.png` (menu).
// Les blocs 2 et 3 sont FORGÉS côté vue (phrases au format du pont, tools/simserver/appentis_pont.py) :
// le banc juge le dessin, pas le moteur — aucun appel d'action, golden non concerné.

using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureInterieur = ArgCapture("interieur");

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancPiece()
		{
			if (CaptureInterieur == null || _bridge == null) return;
			try { await DeroulerBancPiece(); }
			catch (System.Exception e) { GD.PrintErr($"[BancPiece] échec : {e}"); }
			GD.Print($"[BancPiece] FIN → {CaptureInterieur}");
			GetTree().Quit();
		}

		private async Task DeroulerBancPiece()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			await PipeLibre();
			GD.Print("[BancPiece] DEBUT");
			var plein = BlocPlein();
			var mele = BlocMele();
			await ClichePiece(JoueurAffiche, "piece_vide", null, false);
			await ClichePiece(() => plein, "piece_plein", "empilés derrière", false);
			await ClichePiece(() => mele, "piece_mele", "coupe-branches —", false);
			await ClichePiece(() => mele, "piece_mele_menu", "scie —", true);
		}

		private async Task ClichePiece(System.Func<GDict> joueur, string nom, string vise, bool clic)
		{
			var p = new PieceInterieure { Contenu = new PlacesAppentis(_bridge, null), Joueur = joueur };
			AddChild(p);
			p.Ouvrir();
			await ClichePieceImage(nom + ".png");
			if (vise != null && p.PointDe(vise) is Vector2 pt)
			{
				if (clic) p.Cliquer(pt); else p.Survoler(pt);
				await ClichePieceImage(clic ? nom + ".png" : nom + "_bulle.png");
			}
			else if (vise != null) GD.Print($"[BancPiece] {nom} : rien à viser pour « {vise} »");
			p.Fermer();
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
		}

		private async Task ClichePieceImage(string nom)
		{
			for (int i = 0; i < 3; i++) await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = GetViewport().GetTexture().GetImage();
			GD.Print($"[BancPiece] {nom} ({img.SavePng(CaptureInterieur.PathJoin(nom))})");
		}

		private static GDict Outil(string id, string lieu, params string[] etat) =>
			new() { ["id"] = id, ["lieu"] = lieu, ["etat"] = new GArray(System.Array.ConvertAll(etat, e => (Variant)e)) };

		private static GDict Fagot(int id, string texte, string quantite) =>
			new() { ["id"] = id, ["texte"] = texte, ["quantite"] = quantite, ["recettes"] = new GArray() };

		private static GDict BlocPlein()
		{
			var outils = new GArray();
			foreach (string o in OutilNode.Outils) outils.Add(Outil(o, "appentis", "neuf"));
			outils.Add(Outil("pots", "appentis", "neuf"));
			outils.Add(Outil("voile", "appentis", "neuf"));
			var fagots = new GArray
			{
				Fagot(1, "fagot de noisetier, droit, gros comme la cuisse, long, sec", "un panier plein"),
				Fagot(2, "fagot de chêne, tordu, gros comme le poignet, long, sec", "une brassée"),
				Fagot(3, "fagot de pommier, droit, gros comme un manche à balai, court, qui sèche", "une brassée"),
				Fagot(4, "fagot de noisetier, tordu, gros comme le doigt, court, encore vert", "une poignée"),
				Fagot(5, "fagot de figuier, droit, gros comme le poignet, long, sec", "une brassée"),
				Fagot(6, "fagot d'aubépine, tordu, gros comme la cuisse, long, qui sèche", "un panier plein"),
				Fagot(7, "fagot de sureau, droit, fin comme un brin, court, encore vert", "une pincée"),
				Fagot(8, "fagot de noisetier, droit, gros comme un manche à balai, long, sec", "une brassée"),
				Fagot(9, "osier, sec", "une brassée"),
			};
			return new GDict
			{
				["outils"] = outils,
				["materiel_possede"] = new GArray { "tuteurs", "girouette" },
				["appentis"] = new GDict
				{
					["fagots"] = fagots, ["bois_mele"] = "bois mort mêlé, encore solide — un panier plein",
					["osier"] = true, ["feuilles"] = "une pleine charretée", ["paniers"] = 2, ["tas"] = "gros",
				},
			};
		}

		private static GDict BlocMele() => new()
		{
			["outils"] = new GArray
			{
				Outil("secateur", "jardin", "neuf"), Outil("coupe_branches", "main", "neuf"),
				Outil("scie", "appentis", "emousse"), Outil("serpe", "appentis", "rouille"),
				Outil("greffoir", "boite", "neuf"), Outil("pioche", "atelier", "neuf"),
				Outil("beche", "appentis", "manche_casse"), Outil("grelinette", "porte", "neuf"),
				Outil("hache", "appentis", "emousse", "rouille"), Outil("arrosoir", "jardin", "neuf"),
				Outil("broyeur", "appentis", "neuf"), Outil("composteur", "appentis", "neuf"),
			},
			["materiel_possede"] = new GArray(),
			["appentis"] = new GDict
			{
				["fagots"] = new GArray
				{
					Fagot(3, "fagot de pommier, droit, gros comme le poignet, long, sec", "une brassée"),
					Fagot(5, "fagot de noisetier, tordu, gros comme un manche à balai, court, encore vert", "une poignée"),
				},
				["bois_mele"] = "bois mort mêlé, vermoulu — une brassée", ["osier"] = false,
				["feuilles"] = "une poignée", ["paniers"] = 1, ["tas"] = "maigre",
			},
		};
	}
}
