// SYMBIOSE — WorldView.BancConstruire.cs (partial de WorldView, sprint MINI-JEUX DE L'ATELIER ⑤, D185)
// BANC VM des mini-jeux PANIER et TUTEURS, joués dans le banc de l'atelier (`tools/capture_vm.sh -b full --interieur atelier`) :
//  1. la FORMULE de q sur des gestes simulés à 60 images/s : bon, mailles fausses, clic en rafale, en retard ; chicots,
//     écorce blessée, pointe camuse, en éclisse, à rebours ; main neuve et main exercée ;
//  2. des parties jouées par de VRAIS événements souris, photographiées (`piece_atelier_{panier|tuteurs}_*.png`) ;
//  3. ABANDON par Échap et par clic droit en plein geste : aucune commande envoyée, pièce ouverte et en pause.
// Le vrai moteur est dans world/WorldView.BancConstruireReel.cs. Banc : golden non concerné.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		// Comment la main simulée s'y prend ; les défauts sont un bon geste. `Faux` = une maille fausse toutes les tant ;
		// `Hauteur` de coupe au-dessus de l'écorce ; `Angle` des coups de serpe ; `Rebours` = vers la branche.
		private readonly record struct MainFine(int Faux = 0, double Hauteur = 1.0, double Angle = 25.0, bool Rebours = false)
		{ public MainFine() : this(0) { } }

		private static void VerdictConstruire(string quoi, bool ok, string detail) =>
			GD.Print($"[BancPiece] construire, {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		private static bool CliquerBrin(double place, MainFine m)
		{
			int i = (int)place;
			return TressageGeste.DessusAttendu(i) != (m.Faux > 0 && i % m.Faux == m.Faux - 1);
		}

		// Le chemin d'un coup de serpe, s de 0 à 1, compté du bout de la branche.
		private static Vector2 CheminSerpe(double s, MainFine m)
		{
			double d = (m.Rebours ? 1 - s : s) * 50 - 40, a = m.Angle * System.Math.PI / 180;
			return new Vector2((float)(d * System.Math.Cos(a)), (float)(d * System.Math.Sin(a)) - 6f);
		}

		// --- 1. La formule ---------------------------------------------------------------

		private static double SimulerPanier(double tol, System.Func<double, double, bool> clic)
		{
			var g = new TressageGeste(tol);
			for (int i = 0; i < 60 * 60; i++) { double t = i / 60.0, p = 2 * t; if (g.Avancer(p % TressageGeste.Montants, clic(p, t))) break; }
			return g.Q;
		}

		private static TuteurGeste SimulerTuteur(double tol, MainFine m, int fagot = 1)
		{
			var g = new TuteurGeste(fagot, tol);
			void Pas(int n, double x, double h, bool haut, Vector2 pointe, bool appui)
			{ for (int i = 0; i < n; i++) g.Avancer(1 / 60.0, new TuteurGeste.Main(x, h, haut, pointe.X, pointe.Y, appui)); }
			foreach (var r in g.Ebranchage.Ramilles)
			{
				Pas(5, r.XA(m.Hauteur), m.Hauteur, r.Haut, default, false);
				Pas(5, r.XA(m.Hauteur), m.Hauteur, r.Haut, default, true);
			}
			Pas(60, 0, 0, true, default, false);
			for (int c = 0; c < PointeGeste.Total; c++)
			{
				for (int i = 0; i <= 20; i++) Pas(1, 0, 0, true, CheminSerpe(i / 20.0, m), true);
				Pas(5, 0, 0, true, default, false);
			}
			return g;
		}

		private static void FormuleConstruire()
		{
			void P(string nom, double min, double max, double tol, System.Func<double, double, bool> clic)
			{ double q = SimulerPanier(tol, clic); VerdictConstruire("q panier, " + nom, q >= min && q <= max, $"q = {q:0.000}, attendu [{min} ; {max}]"); }
			bool Retard(double p, double de) => p >= de && CliquerBrin(p - de, new());
			P("bon geste", 1, 1, 1, (p, _) => CliquerBrin(p, new()));
			P("une maille fausse sur trois", 0.66, 0.67, 1, (p, _) => CliquerBrin(p, new(Faux: 3)));
			P("jamais levé", 0.5, 0.5, 1, (_, _) => false);
			P("clic en rafale", 0, 0.1, 1, (_, t) => (int)(t * 20) % 2 == 0);
			P("clic en rafale, main exercée", 0, 0.1, 2.5, (_, t) => (int)(t * 20) % 2 == 0);
			P("un peu en retard", 1, 1, 1, (p, _) => Retard(p, 0.6));
			P("franchement en retard", 0, 0.1, 1, (p, _) => Retard(p, 0.75));
			P("franchement en retard, main exercée", 0.9, 1, 2.5, (p, _) => Retard(p, 0.75));

			void T(string nom, double min, double max, double tol, MainFine m)
			{
				var g = SimulerTuteur(tol, m);
				VerdictConstruire("q tuteur, " + nom, g.Q >= min && g.Q <= max && g.Pointe.Coups.Count == PointeGeste.Total,
					$"{EnClair(g)}, attendu [{min} ; {max}]");
			}
			T("bon geste", 0.99, 1, 1, new());
			T("chicots", 0.4, 0.4, 1, new(Hauteur: 9));
			T("écorce blessée", 0.4, 0.4, 1, new(Hauteur: -5));
			T("coupe au bord de la fenêtre", 0.6, 0.8, 1, new(Hauteur: 5));
			T("pointe camuse", 0.6, 0.6, 1, new(Angle: 60));
			T("pointe en éclisse", 0.6, 0.65, 1, new(Angle: 6));
			T("pointe à rebours", 0.6, 0.6, 1, new(Rebours: true));
			T("raté partout", 0, 0, 1, new(Hauteur: 9, Angle: 60));
			T("gauche, main neuve", 0, 0.3, 1, new(Hauteur: 6, Angle: 45));
			T("gauche, tolérance large", 0.85, 1, 2.5, new(Hauteur: 6, Angle: 45));

			string Ramilles(int fagot) => string.Join(" ", System.Array.ConvertAll(new EbranchageGeste(fagot, 1).Ramilles, r => $"{r.X:0.0}{(r.Haut ? "h" : "b")}"));
			VerdictConstruire("ramilles du hash du fagot", Ramilles(1) == Ramilles(1) && Ramilles(1) != Ramilles(2), $"{Ramilles(1)} / {Ramilles(2)}");
			VerdictConstruire("jamais touché", new TressageGeste(1).Q == 0 && new TuteurGeste(1, 1).Q == 0, "q = 0");
		}

		private static string EnClair(TuteurGeste g) => $"q = {g.Q:0.000} (ébranchage {g.Ebranchage.Q:0.00} sur {g.Ebranchage.Ramilles.Length} ramilles, pointe {g.Pointe.Q:0.00})";

		// --- 2. et 3. Des parties à la souris --------------------------------------------

		private async Task BancConstruire()
		{
			FormuleConstruire();
			await PartieConstruire("panier", new(Faux: 3), "mailles_fausses", "Tresser un panier d'osier");
			await PartieConstruire("tuteurs", new(Hauteur: 9, Angle: 60), "chicots", "Tailler des tuteurs avec…");
		}

		private async Task PartieConstruire(string jeu, MainFine maladroite, string defaut, string verbe)
		{
			var bloc = AvecMains(BlocAtelierMele(), false);
			var p = PieceBanc(() => bloc);
			int reponses = 0;
			p.SurReponse = _ => reponses++;
			if (await OuvrirConstruire(p, verbe) == null) { VerdictConstruire(jeu, false, "le mini-jeu ne s'ouvre pas"); p.Fermer(); return; }
			VerdictConstruire(jeu + ", geste sûr absent", !p.Objets[p.DernierClic].Menu.Exists(m => m.Verbe.Contains("geste sûr")), "établi");
			await ClichePieceImage($"piece_atelier_{jeu}_debut.png");
			for (int temps = 0; temps < (jeu == "tuteurs" ? 2 : 1); temps++)
				foreach (var touche in new[] { Key.Escape, Key.None })
				{
					if (p.JeuOuvert == null) await OuvrirConstruire(p, verbe);
					await JouerConstruire(p, new MainFine(), null, jusque: temps);
					bool enGeste = p.JeuOuvert is MiniJeuPanier { Geste.Place: > 0 } or MiniJeuTuteurs;
					await Abandon(p, touche);
					VerdictConstruire($"{jeu}, temps {temps}, {(touche == Key.Escape ? "Échap" : "clic droit")}", enGeste && reponses == 0 && p.JeuOuvert == null
						&& p.MessageAffiche == "" && !p.IsQueuedForDeletion() && GetTree().Paused, $"{reponses} commande envoyée, pièce ouverte et en pause");
				}
			foreach (bool bien in new[] { true, false })
			{
				reponses = 0;
				var j = await OuvrirConstruire(p, verbe);
				await JouerConstruire(p, bien ? new MainFine() : maladroite, $"piece_atelier_{jeu}_{(bien ? "bon" : defaut)}");
				VerdictConstruire($"{jeu}, partie {(bien ? "bonne" : defaut)} à la souris", (bien ? j.Q > 0.85 : j.Q < 0.75) && reponses == 1 && p.JeuOuvert == null,
					$"q = {j.Q:0.000}, {reponses} commande, « {p.MessageAffiche} »");
			}
			p.Fermer();
			await Images(2);
		}

		// Établi → `verbe` (→ la ligne n° `ligne` du sous-menu des fagots), par de vrais clics.
		private async Task<MiniJeu> OuvrirConstruire(PieceInterieure p, string verbe, int ligne = 0)
		{
			await OuvrirJeu<MiniJeu>(p, "établi", verbe);
			if (p.JeuOuvert == null && verbe.EndsWith("avec…") && p.BoutonsMenu() is var suite && ligne < suite.Count)
				await ClicReel(suite[ligne].GetGlobalRect().GetCenter());
			return p.JeuOuvert;
		}

		/// <summary>Joue le jeu ouvert comme `m`, jusqu'à la réponse du moteur, ou jusqu'au milieu du temps `jusque` (clic encore
		/// tenu). La main avance d'un pas borné par image : la VM ne peint que quelques images par seconde.</summary>
		private async Task JouerConstruire(PieceInterieure p, MainFine m, string photos, int jusque = 9)
		{
			var j = p.JeuOuvert;
			var cliches = new Dictionary<string, Image>();
			bool tenu = false;
			async Task Main(Vector2 art, bool appui)
			{
				Vector2 pt = j.VersEcran(art);
				SourisJeu(pt, tenu, bouton: false);
				if (appui != tenu) SourisJeu(pt, appui, bouton: true);
				tenu = appui;
				await Images(1);
			}
			async Task Photo(string s)
			{
				if (photos == null || !cliches.TryAdd(s, null)) return;
				await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
				cliches[s] = GetViewport().GetTexture().GetImage();
			}
			if (j is MiniJeuPanier panier)
				for (double place = 0; panier.Geste.Place < TressageGeste.Mailles && p.JeuOuvert == j; place += System.Math.Min(0.25, 1.5 * GetProcessDeltaTime()))
				{
					await Main(MiniJeuPanier.PointBrin(place), CliquerBrin(place, m));
					if (panier.Geste.Place > 12.1 && tenu) await Photo("leve");
					if (panier.Geste.Place is > 7.1 and < 7.9 && !tenu) await Photo("baisse");
					if (jusque == 0 && panier.Geste.Place > 2.2) return;
				}
			else if (j is MiniJeuTuteurs t)
			{
				var ramilles = t.Geste.Ebranchage.Ramilles;
				for (int i = 0; i < ramilles.Length; i++)
				{
					Vector2 pt = t.PointRamille(i, m.Hauteur);
					await Main(pt, false); await Main(pt, false);
					if (i == ramilles.Length - 1) await Photo("ebranche");
					await Main(pt, true); await Main(pt, true);
					if (jusque == 0 && i == 1) return;
				}
				await Main(t.PointRamille(0, 30), false);
				await Photo("nue");
				while (t.Geste.Temps == 0 && p.JeuOuvert == j) await Images(1);
				for (int c = 0; c < PointeGeste.Total; c++)
				{
					for (int i = 0; i <= 6; i++)
					{
						Vector2 pt = CheminSerpe(i / 6.0, m);
						await Main(MiniJeuTuteurs.PointSerpe(pt.X, pt.Y), true);
						if (c == 3 && i == 4) { await Photo("pointe"); if (jusque == 1) return; }
					}
					await Main(MiniJeuTuteurs.PointSerpe(-20, -50), false);
				}
			}
			if (photos != null) await ClichePieceImage(photos + "_fin.png");
			if (tenu) SourisJeu(j.VersEcran(new Vector2(120, 80)), false, bouton: true);
			foreach (var (s, img) in cliches) GD.Print($"[BancPiece] {photos}_{s}.png ({img.SavePng(CaptureInterieur.PathJoin($"{photos}_{s}.png"))})");
			for (int i = 0; i < 600 && p.JeuOuvert != null; i++) await Images(1);
		}
	}
}
