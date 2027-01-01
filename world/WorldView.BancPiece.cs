// SYMBIOSE — WorldView.BancPiece.cs (partial de WorldView ; INTÉRIEUR APPENTIS ④, D166 ; PERSPECTIVE ④, D185)
// BANC VM des PIÈCES INTÉRIEURES (les « yeux » de l'agent avant le F5, pas un livrable joueur).
// `tools/capture_vm.sh -b full --interieur abri|appentis|atelier` → `--capture-interieur=DOSSIER` et
// `--capture-interieur-lieu=LIEU`. Trois états, images `piece_{lieu}_{état}[_bulle|_menu].png` :
//  1. VIDE de départ : le vrai bloc joueur du pont (monde full à son ouverture) ;
//  2. PLEIN : tous les outils rangés neufs, étagère pleine, 8 fagots (pile au plafond), gros tas ;
//  3. MÊLÉ : outils ailleurs → silhouettes, un rouillé, un émoussé, un manche cassé, la pierre absente ou
//     non, un objet sans place (composteur : ignoré au journal).
// Aux états 2 et 3, CHAQUE objet reçoit un clic simulé (vrais événements souris, chaîne Godot entière) :
// en son milieu, puis à côté de lui (tolérance) ; l'objet visé et son menu sont vérifiés.
// Les blocs 2 et 3 sont FORGÉS côté vue (phrases au format du pont) ; « Prendre » et « Ranger ici » sont
// éprouvés au VRAI pont dans WorldView.BancPieceReel.cs. L'atelier : WorldView.BancPieceAtelier.cs. Banc : golden non concerné.

using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureInterieur = ArgCapture("interieur");
		private static readonly string BancLieu = ArgCapture("interieur-lieu") ?? "abri";

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancPiece()
		{
			if (CaptureInterieur == null || _bridge == null) return;
			try { await DeroulerBancPiece(); }
			catch (System.Exception e) { GD.Print($"[BancPiece] ÉCHEC : {e}"); }
			GD.Print($"[BancPiece] FIN → {CaptureInterieur}");
			GetTree().Quit();
		}

		private async Task DeroulerBancPiece()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			await PipeLibre();
			GD.Print($"[BancPiece] DEBUT ({BancLieu})");
			if (BancLieu == "atelier")
			{
				await BatirAtelierBanc();
				GDict garni = BlocAtelierPlein(), partiel = BlocAtelierMele();
				await ClichePiece(JoueurAffiche, "vide", null, false);
				await ClichePiece(() => garni, "plein", "étau", false);
				await ClichePiece(() => partiel, "mele", "pioche —", false);
				await ClichePiece(() => partiel, "mele_menu", "bêche —", true);
				await ClichePiece(() => partiel, "mele_etabli", "établi", true);
				await BalayerClics(() => garni, "plein");
				await BalayerClics(() => partiel, "mêlé");
				await BancAffuter();
				await BancEmmancher();
				await BancEntretien();
				await BancConstruire();
				await BancPieceReel();
				return;
			}
			bool abri = BancLieu == "abri";
			GDict plein = BlocPlein(), mele = BlocMele();
			await ClichePiece(JoueurAffiche, "vide", null, false);
			await ClichePiece(() => plein, "plein", abri ? "greffoir —" : "empilés derrière", false);
			await ClichePiece(() => mele, "mele", abri ? "pioche —" : "hache —", false);
			await ClichePiece(() => mele, "mele_menu", abri ? "bêche —" : "hache —", true);
			if (abri) await ClichePiece(() => plein, "plein_paniers", "des paniers", false);
			if (abri) await ClichePiece(() => mele, "mele_affuter", "scie —", true);
			await BalayerClics(() => plein, "plein");
			await BalayerClics(() => mele, "mêlé");
			if (abri) await BancAffuter();
			else { await BancReserveForgee(); await BancReserveReel(); }   // étagères (WorldView.BancReserve.cs)
			await BancPieceReel();
		}

		private IContenuPiece ContenuBanc() => BancLieu switch
		{
			"abri" => new PlacesAbri(_bridge, null),
			"atelier" => new PlacesAtelier(_bridge, null, null),
			_ => new PlacesAppentis(_bridge, null),
		};

		private PieceInterieure PieceBanc(System.Func<GDict> joueur)
		{
			var p = new PieceInterieure { Contenu = ContenuBanc(), Joueur = joueur };
			AddChild(p);
			p.Ouvrir();
			return p;
		}

		private async Task ClichePiece(System.Func<GDict> joueur, string etat, string vise, bool clic)
		{
			string nom = $"piece_{BancLieu}_{etat}";
			var p = PieceBanc(joueur);
			if (!clic) await ClichePieceImage(nom + ".png");
			if (vise != null && p.PointDe(vise) is Vector2 pt)
			{
				if (clic) p.Cliquer(pt); else p.Survoler(pt);
				await ClichePieceImage(clic ? nom + ".png" : nom + "_bulle.png");
			}
			else if (vise != null) GD.Print($"[BancPiece] ÉCHEC {nom} : rien à viser pour « {vise} »");
			p.Fermer();
			await Images(2);
		}

		// Un vrai clic sur chaque objet, puis un clic juste à côté : le bon objet, le bon menu.
		private async Task BalayerClics(System.Func<GDict> joueur, string etat)
		{
			var p = PieceBanc(joueur);
			await Images(2);
			int bons = 0, cotes = 0;
			for (int i = 0; i < p.Objets.Count; i++)
			{
				var o = p.Objets[i];
				string nom = o.Bulle.Split('\n')[0];
				bool ok = p.PointDe(o.Bulle) is Vector2 c && await ClicVise(p, c, i, o);
				bool cote = p.PointACote(o.Bulle) is Vector2 d && await ClicVise(p, d, i, o);
				if (ok) bons++;
				if (cote) cotes++;
				GD.Print($"[BancPiece] {etat} : {(ok ? "clic ok" : "ÉCHEC du clic")}, à côté {(cote ? "ok" : "non")} — {nom} → "
					+ (o.Menu.Count == 0 ? "(bulle seule)" : string.Join(" | ", o.Menu.ConvertAll(m => m.Verbe + (!m.Actif ? " [inactif]" : "")))));
			}
			GD.Print($"[BancPiece] BILAN {etat} : {bons}/{p.Objets.Count} objets répondent au clic, {cotes} aussi à côté d'eux.");
			p.Fermer();
			await Images(2);
		}

		private async Task<bool> ClicVise(PieceInterieure p, Vector2 pt, int i, PieceInterieure.Objet o)
		{
			await ClicReel(pt);
			var b = p.BoutonsMenu();
			bool ok = p.DernierClic == i && b.Count == o.Menu.Count;
			for (int j = 0; ok && j < b.Count; j++)
				ok = b[j].Text == o.Menu[j].Verbe && b[j].Disabled != o.Menu[j].Actif;
			if (b.Count > 0)   // Échap ferme le menu (pas la pièce) avant le clic suivant
			{
				GetViewport().PushInput(new InputEventKey { Keycode = Key.Escape, Pressed = true }, true);
				await Images(1);
				ok &= p.BoutonsMenu().Count == 0;
			}
			return ok;
		}

		// Des événements souris poussés dans la fenêtre : survol, appui, relâchement.
		private async Task ClicReel(Vector2 pt)
		{
			var vp = GetViewport();
			vp.PushInput(new InputEventMouseMotion { Position = pt, GlobalPosition = pt }, true);
			foreach (bool appui in new[] { true, false })
				vp.PushInput(new InputEventMouseButton { Position = pt, GlobalPosition = pt, ButtonIndex = MouseButton.Left,
					ButtonMask = appui ? MouseButtonMask.Left : 0, Pressed = appui }, true);
			await Images(2);
		}

		// Horloge des parties jouées : le temps de JEU, celui que reçoivent les mini-jeux. Sous la barre des
		// 7,5 images/s, Godot plafonne ce temps à 0,133 s par image : une main réglée sur la montre y paraît trop vive.
		private double _tempsBanc;

		private async Task Images(int n)
		{
			for (int i = 0; i < n; i++)
			{
				await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
				_tempsBanc += GetProcessDeltaTime();
			}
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
			foreach (string o in OutilNode.Outils) outils.Add(Outil(o, o == "hache" ? "appentis" : "abri", "neuf"));
			foreach (string o in new[] { "pots", "voile", "pierre" }) outils.Add(Outil(o, "abri", "neuf"));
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
				["reserve"] = ReserveForgee(ReserveAutomate),
				["appentis"] = new GDict
				{
					["fagots"] = fagots, ["bois_mele"] = "bois mort mêlé, encore solide — un panier plein",
					["osier"] = true, ["feuilles"] = "une pleine charretée", ["paniers"] = 3, ["tas"] = "gros",
					["paniers_qualite"] = new GArray { "lâche", "serré", "serré" }, ["tuteurs_qualite"] = "à peu près droits",
				},
			};
		}

		private static GDict BlocMele() => new()
		{
			["outils"] = new GArray
			{
				Outil("secateur", "jardin", "neuf"), Outil("coupe_branches", "main", "neuf"),
				Outil("scie", "abri", "emousse"), Outil("serpe", "abri", "rouille"),
				Outil("greffoir", "boite", "neuf"), Outil("pioche", "atelier", "neuf"),
				Outil("beche", "abri", "manche_casse"), Outil("grelinette", "porte", "neuf"),
				Outil("hache", "porte", "neuf"), Outil("arrosoir", "abri", "rouille"),
				Outil("broyeur", "jardin", "neuf"), Outil("composteur", "abri", "neuf"),
				Outil("pierre", "abri", "neuf"), Outil("voile", "jardin", "neuf"),
			},
			["materiel_possede"] = new GArray(),
			["reserve"] = ReserveForgee(ReserveJoueur),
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
