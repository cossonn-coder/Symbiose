// SYMBIOSE — WorldView.BancEmmancher.cs (partial de WorldView, sprint MINI-JEUX DE L'ATELIER ③, D185)
// BANC VM du mini-jeu d'EMMANCHEMENT, joué dans le banc de l'atelier (`tools/capture_vm.sh -b full --interieur atelier`) :
//  1. la FORMULE de q sur des gestes simulés à 60 images/s (EmmanchageGeste) : bon, puis maladroit UN temps à la fois,
//     puis partout, main neuve et main exercée ;
//  2. deux parties jouées par de VRAIS événements souris, bonne et maladroite, photographiées (`piece_atelier_emmancher_*.png`) ;
//  3. ABANDON par Échap et par clic droit à chaque temps : aucune commande envoyée ;
//  4. le VRAI MOTEUR : deux fagots coupés au saule du jardin, le SECOND choisi au menu, la pièce `manche` refaite à
//     hauteur de q, et c'est bien ce fagot-là qui se vide ; puis le geste sûr, refusé tant qu'il n'est pas acquis.
// Le monde du banc est modifié : jamais un chemin de jeu. Golden non concerné.

using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		// Comment la main simulée s'y prend, temps par temps ; les défauts sont un bon geste.
		private readonly record struct Main4(double Tours = 2.0, double Plane = 1.2, bool Rebours = false, double Levee = 0.5,
			double Boite = 0.0, double Ecart = 1.0)
		{ public Main4() : this(2.0) { } }

		private static readonly Main4 Maladroite = new(Tours: 2.8, Rebours: true, Levee: 0.95, Ecart: 5.0);

		private static void VerdictEmmancher(string quoi, bool ok, string detail) =>
			GD.Print($"[BancPiece] emmancher, {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		private static string EnClair(EmmanchageGeste g) => $"q = {g.Q:0.000} (étau {g.Etau.Q:0.00}, plane {g.Plane.Q:0.00}, "
			+ $"maillet {g.Maillet.Q:0.00} en {g.Maillet.Coups} coups, cheville {g.Cheville.Q:0.00})";

		// --- 1. La formule ---------------------------------------------------------------

		// `Boite` : un intervalle sur deux allongé d'autant (secondes), la cadence boite.
		private static EmmanchageGeste SimulerEmmancher(double tolerance, Main4 m)
		{
			const double dt = 1 / 60.0;
			var g = new EmmanchageGeste(tolerance);
			double tours = 0, x = 0, repos = 0;
			bool aller = true, leve = false;
			for (int i = 0; i < 120 * 60; i++)
			{
				bool appui = false;
				if (g.EnPause) { repos = 0; leve = false; }
				else if (g.Temps == 0) { if (appui = tours < m.Tours) tours += 0.8 * dt; }
				else if (g.Temps == 1)
				{
					x += (aller ? m.Plane : -2.0) * dt;
					appui = aller || m.Rebours;
					if (x >= 1 || x <= 0) aller = x <= 0;
				}
				else if (g.Temps == 2)
				{
					repos += dt;
					if (!leve && repos >= 0.4 + (g.Maillet.Coups % 2) * m.Boite) leve = true;
					if (leve && g.Maillet.Levee >= m.Levee - 1e-6) { leve = false; repos = 0; }
					appui = leve;
				}
				else appui = (repos += dt) > 0.3;
				if (g.Avancer(dt, new EmmanchageGeste.Main(tours * Mathf.Tau, x, m.Ecart, appui))) break;
			}
			return g;
		}

		private static void FormuleEmmancher()
		{
			void Cas(string nom, double min, double max, double tol, Main4 m, System.Func<EmmanchageGeste, double> temps)
			{
				var g = SimulerEmmancher(tol, m);
				double t = temps(g);
				VerdictEmmancher($"q {nom}", t >= min && t <= max && g.Cheville.Posee, $"ce temps {t:0.000}, attendu [{min} ; {max}] ; {EnClair(g)}");
			}
			var bon = new Main4();
			Cas("bon geste", 0.97, 1, 1, bon, g => g.Q);
			Cas("étau lâche", 0, 0.1, 1, bon with { Tours = 1.6 }, g => g.Etau.Q);
			Cas("étau au bord", 0.3, 0.7, 1, bon with { Tours = 2.25 }, g => g.Etau.Q);
			Cas("étau écrasé", 0, 0, 1, bon with { Tours = 2.8 }, g => g.Etau.Q);
			Cas("plane trop lente", 0, 0, 1, bon with { Plane = 0.4 }, g => g.Plane.Q);
			Cas("plane trop vive", 0, 0.1, 1, bon with { Plane = 4 }, g => g.Plane.Q);
			Cas("plane à rebours au retour", 0.4, 0.8, 1, bon with { Rebours = true }, g => g.Plane.Q);
			Cas("maillet trop fort", 0, 0.1, 1, bon with { Levee = 0.95 }, g => g.Maillet.Q);
			Cas("maillet trop mou", 0, 0.1, 1, bon with { Levee = 0.15 }, g => g.Maillet.Q);
			Cas("maillet à contretemps", 0.2, 0.8, 1, bon with { Boite = 0.9 }, g => g.Maillet.Q);
			Cas("cheville au bord", 0.4, 0.6, 1, bon with { Ecart = 4 }, g => g.Cheville.Q);
			Cas("cheville à côté", 0, 0, 1, bon with { Ecart = 8 }, g => g.Cheville.Q);
			Cas("maladroit partout", 0, 0.35, 1, Maladroite, g => g.Q);
			var gauche = new Main4(Tours: 2.35, Plane: 0.45, Levee: 0.75, Boite: 0.5, Ecart: 7);
			Cas("gauche, main neuve", 0, 0.3, 1, gauche, g => g.Q);
			Cas("gauche, main exercée", 0.75, 1, 2.5, gauche, g => g.Q);
			VerdictEmmancher("jamais touché", new EmmanchageGeste(1).Q == 0, "q = 0");
		}

		// --- 2. et 3. Des parties à la souris --------------------------------------------

		private async Task BancEmmancher()
		{
			FormuleEmmancher();
			var bloc = AvecMains(BlocAtelierMele(), false);
			var p = PieceBanc(() => bloc);
			int reponses = 0;
			p.SurReponse = _ => reponses++;
			foreach (bool bien in new[] { true, false })
			{
				var j = await OuvrirEmmancher(p, "bêche —");
				if (j == null) { VerdictEmmancher("ouverture", false, "le mini-jeu ne s'ouvre pas"); p.Fermer(); return; }
				reponses = 0;
				await JouerEmmancher(p, j, bien ? new Main4() : Maladroite, bien ? "bon" : "maladroit");
				VerdictEmmancher(bien ? "bonne partie à la souris" : "partie maladroite à la souris", (bien ? j.Q > 0.75 : j.Q < 0.4) && reponses == 1 && p.JeuOuvert == null,
					$"{EnClair(j.Geste)}, {reponses} commande, « {p.MessageAffiche} »");
			}
			reponses = 0;
			for (int temps = 0; temps < 4; temps++)
				foreach (var touche in new[] { Key.Escape, Key.None })
				{
					var j = await OuvrirEmmancher(p, "bêche —");
					await JouerEmmancher(p, j, new Main4(), null, jusque: temps);
					await Abandon(p, touche);
					VerdictEmmancher($"temps {temps}, {(touche == Key.Escape ? "Échap" : "clic droit")}", j.Geste.Temps == temps && reponses == 0 && p.JeuOuvert == null
						&& p.MessageAffiche == "" && !p.IsQueuedForDeletion() && GetTree().Paused, $"{reponses} commande envoyée, pièce ouverte et en pause");
				}
			p.Fermer();
			await Images(2);
		}

		// Objet → « Emmancher avec… » → la ligne n° `ligne` du sous-menu, par de vrais clics.
		private async Task<MiniJeuEmmancher> OuvrirEmmancher(PieceInterieure p, string objet, int ligne = 0)
		{
			await Images(2);
			if (p.PointDe(objet) is not Vector2 pt) return null;
			await ClicReel(pt);
			if (p.BoutonsMenu().Find(b => b.Text == "Emmancher avec…") is not Button b) return null;
			await ClicReel(b.GetGlobalRect().GetCenter());
			var suite = p.BoutonsMenu();
			if (ligne >= suite.Count) return null;
			await ClicReel(suite[ligne].GetGlobalRect().GetCenter());
			return p.JeuOuvert as MiniJeuEmmancher;
		}

		/// <summary>Joue la partie comme `m` jusqu'à la réponse du moteur, ou jusqu'au milieu du temps `jusque`. La souris
		/// suit l'horloge : la VM ne peint que quelques images par seconde. `photos` = nom des clichés, gardés en mémoire et
		/// écrits à la fin (écrire un PNG en plein geste fausserait la levée du maillet).</summary>
		private async Task JouerEmmancher(PieceInterieure p, MiniJeuEmmancher j, Main4 m, string photos, int jusque = 9)
		{
			var g = j.Geste;
			var cliches = new Dictionary<string, Image>();
			bool tenu = false;
			ulong debut = Time.GetTicksMsec(), t0 = debut;
			int temps = 0;
			void Main(Vector2 art, bool appui)
			{
				Vector2 pt = j.VersEcran(art);
				SourisJeu(pt, tenu, bouton: false);
				if (appui != tenu) SourisJeu(pt, appui, bouton: true);
				tenu = appui;
			}
			void Jouer(double t)
			{
				if (g.EnPause) Main(MiniJeuEmmancher.PointPlane(0), false);
				else if (temps == 0)
				{
					double tours = System.Math.Min(t * 0.7, m.Tours);
					Main(MiniJeuEmmancher.PointPoignee(tours * Mathf.Tau), g.Etau.Tours < m.Tours - 1e-3);
				}
				else if (temps == 1)
				{
					double phase = t * m.Plane % 2.4;   // aller 0 → 1,2 (il déborde de la pointe), puis retour
					Main(MiniJeuEmmancher.PointPlane(phase < 1.2 ? phase - 0.1 : 2.3 - phase), phase < 1.2 || m.Rebours);
				}
				else if (temps == 2)
				{
					double pas = GetProcessDeltaTime() / 0.8;   // ce que la prochaine image ajoutera à la levée
					bool lever = tenu ? g.Maillet.Levee + pas / 2 < m.Levee : g.Maillet.DepuisCoup > 0.9 || g.Maillet.Coups == 0 && t > 0.3;
					Main(new Vector2(150, 60), lever);
				}
				else Main(MiniJeuEmmancher.PointCheville(t < 0.6 ? 14 : m.Ecart), t > 1.0);
			}
			while (p.JeuOuvert == j && !g.Cheville.Posee && Time.GetTicksMsec() - debut < 90000)
			{
				if (g.Temps != temps || g.EnPause) { temps = g.Temps; t0 = Time.GetTicksMsec(); }
				double t = (Time.GetTicksMsec() - t0) / 1000.0;
				Jouer(t);
				await Images(1);
				if (g.Temps == jusque && !g.EnPause && (Time.GetTicksMsec() - t0) > 700) return;
				if (photos != null && Moment(g) is string s && cliches.TryAdd(s, null))
				{
					if (g.Temps == 1) Jouer((Time.GetTicksMsec() - t0) / 1000.0);   // la plane en mouvement à l'image prise
					await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
					cliches[s] = GetViewport().GetTexture().GetImage();
				}
			}
			if (photos != null) await ClichePieceImage($"piece_atelier_emmancher_{photos}_fin.png");
			SourisJeu(j.VersEcran(MiniJeuEmmancher.PointCheville(m.Ecart)), false, bouton: true);
			foreach (var (s, img) in cliches)
			{
				string nom = $"piece_atelier_emmancher_{photos}_{s}.png";
				GD.Print($"[BancPiece] {nom} ({img.SavePng(CaptureInterieur.PathJoin(nom))})");
			}
			for (int i = 0; i < 600 && p.JeuOuvert != null; i++) await Images(1);
		}

		// Les instants à photographier (une fois chacun).
		private static string Moment(EmmanchageGeste g) => g.Temps switch
		{
			0 when g.EnPause => "0_etau_fini",
			0 when g.Etau.Tours is > 0.5 and < 1.4 => "0_etau_lache",
			1 when g.EnPause => "1_plane_finie",
			1 when g.Plane.Usure <= 0 => "1_plane_brute",
			1 when g.Plane.Usure > 0.15 && g.Plane.Mord => "1_plane_mord",
			1 when g.Plane.Rebours && g.Plane.Contact => "1_plane_rebours",
			2 when g.EnPause => "2_maillet_fini",
			2 when g.Maillet.Coups == 2 && g.Maillet.Levee > 0.2 => "2_maillet_leve",
			2 when g.Maillet.Coups > 2 && g.Maillet.DepuisCoup < 0.2 => "2_maillet_frappe",
			3 when !g.Cheville.Posee => "3_cheville",
			_ => null,
		};

		// --- 4. Le vrai moteur -----------------------------------------------------------

		private async Task EmmancherReel()
		{
			await GesteSurEmmancher();
			for (int i = 0; i < 2; i++) await CouperUnManche();
			ReponseOutilDepuisPanneau(_bridge.RangerOutil("scie", "atelier"));
			var lots = LotsAManche();
			if (lots.Count < 2) { VerdictEmmancher("moteur", false, $"{lots.Count} fagot à manche coupé au jardin, il en faut 2"); return; }
			int lot = lots[1];
			double avant = PieceManche("pioche");
			// Le bloc VRAI ; seul l'état lu de la pioche est forcé à « fatigué », pour que le menu propose de l'emmancher.
			var p = PieceBanc(() =>
			{
				var pl = JoueurAffiche().Duplicate(true);
				PlacesPiece.ParId(pl)["pioche"]["etat"] = new Godot.Collections.Array { "manche_use" };
				return pl;
			});
			p.SurReponse = ReponseOutilDepuisPanneau;
			var j = await OuvrirEmmancher(p, "pioche —", ligne: 1);
			if (j == null) { VerdictEmmancher("moteur", false, "le mini-jeu ne s'ouvre pas"); p.Fermer(); return; }
			await JouerEmmancher(p, j, new Main4(Ecart: 5), null);   // cheville un peu à côté : q < 1, donc lisible au moteur
			double q = j.Q, apres = PieceManche("pioche");
			VerdictEmmancher("moteur, manche refait à hauteur de q", p.MessageAffiche == "pioche emmanché à neuf" && q < 1 && apres < avant && apres >= q,
				$"« {p.MessageAffiche} », {EnClair(j.Geste)}, pièce {avant:0.000} → {apres:0.000}");
			p.Fermer();
			await Images(2);
			// Le lot choisi portait trois manches : deux de plus le vident, si le premier est bien venu de lui.
			foreach (string outil in new[] { "beche", "serpe" }) ReponseOutilDepuisPanneau(_bridge.Construire("manche", lot, outil));
			var reste = LotsAManche();
			VerdictEmmancher("moteur, fagot choisi", !reste.Contains(lot) && reste.Contains(lots[0]), $"lots {string.Join(",", lots)} → {string.Join(",", reste)}, choisi {lot}");
		}

		private double PieceManche(string outil) => PlacesPiece.ParId(JoueurAffiche())[outil]["pieces"].AsGodotDictionary()["manche"].AsDouble();

		private List<int> LotsAManche() => PlacesPiece.Appentis(JoueurAffiche())["fagots"].AsGodotArray().Select(f => f.AsGodotDictionary())
			.Where(f => f["recettes"].AsGodotArray().Contains("manche")).Select(f => f["id"].AsInt32()).ToList();

		// Coupe au saule un brin droit, long d'un mètre et gros comme un manche, gardé en fagot ; puis une semaine passe
		// (sinon les deux coupes fusionnent en un seul fagot).
		private async Task CouperUnManche()
		{
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("scie"));
			foreach (var n in _plantNodes.Values.Where(n => IsInstanceValid(n) && n.StructureLue != null))
			{
				var segs = n.StructureLue.Segments;
				for (int i = segs.Count - 1; i > 0; i--)
				{
					if (segs[i].ThicknessCm is < 2.6f or > 3.6f || !BrinDroit(segs, i, out float longueur) || longueur < 80f) continue;
					var resp = _bridge.Action("couper", new GDict { ["tile"] = n.GetMeta("tile"), ["x_cm"] = n.GetMeta("lx"), ["y_cm"] = n.GetMeta("ly"), ["segment"] = i },
						new GDict { ["garder_bois"] = true });
					GD.Print($"[BancPiece] coupe {n.Espece} segment {i}, {longueur:0} cm : « {resp?["result"].AsGodotDictionary()["message"]} »");
					if (_bridge.StepWeek() is GDict snap) ApplySnapshot(snap, fade: false);
					await Images(3);
					return;
				}
			}
			GD.Print("[BancPiece] ÉCHEC : aucun brin à manche au jardin");
		}

		// Le sous-arbre de `i` est-il un seul brin vertical ? (la règle `droit` reste au moteur, ici on cherche)
		private static bool BrinDroit(List<Segment> segs, int i, out float longueur)
		{
			longueur = segs[i].LengthCm;
			while (true)
			{
				if (segs[i].Dir.Z < 0.99f) return false;
				int fils = segs.FindIndex(s => s.Parent == i);
				if (fils < 0) return true;
				if (segs.FindIndex(fils + 1, s => s.Parent == i) >= 0) return false;
				i = fils;
				longueur += segs[i].LengthCm;
			}
		}

		private async Task GesteSurEmmancher()
		{
			var bloc = AvecMains(BlocAtelierMele(), true);
			var p = PieceBanc(() => bloc);
			p.SurReponse = ReponseOutilDepuisPanneau;
			await OuvrirEmmancher(p, "bêche —", ligne: 1);
			VerdictEmmancher("geste sûr, un clic", p.JeuOuvert == null && p.MessageAffiche.Contains("assez sûre"), $"« {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}
	}
}
