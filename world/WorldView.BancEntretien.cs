// SYMBIOSE — WorldView.BancEntretien.cs (partial de WorldView, sprint MINI-JEUX DE L'ATELIER ④, D185)
// BANC VM des mini-jeux DÉROUILLER et HUILER, joués dans le banc de l'atelier (`tools/capture_vm.sh -b full --interieur atelier`) :
//  1. la FORMULE de q sur des gestes simulés à 60 images/s : bon, sur place, incomplet, trop vif, trop lent, huile en
//     trop, main neuve et main exercée — chaque q doit tomber dans son intervalle ;
//  2. des parties jouées par de VRAIS événements souris, photographiées (`piece_atelier_{derouiller|huiler}_*.png`) ;
//  3. ABANDON par Échap et par clic droit en plein geste : aucune commande envoyée, pièce ouverte et en pause ;
//  4. le VRAI MOTEUR : le métal de l'arrosoir remonte à hauteur de q, l'huile de la pioche se dit selon q ; puis le
//     geste sûr, refusé tant qu'il n'est pas acquis.
// Le monde du banc est modifié : jamais un chemin de jeu. Golden non concerné.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		// La main simulée balaie une ZONE (fractions du métal ou du manche) en va-et-vient ; `Allure` × la bonne allure,
		// `Pas` = descente à chaque trait, en pixels d'art (0 = celle du jeu).
		private readonly record struct MainPlate(double Allure = 1.0, double X0 = 0.0, double X1 = 1.0, double Y0 = 0.0, double Y1 = 1.0, double Pas = 0.0)
		{ public MainPlate() : this(1.0) { } }

		private static readonly MainPlate SurPlace = new(X0: 0.45, X1: 0.55, Y0: 0.5, Y1: 0.5), AuMilieu = new(Y0: 0.5, Y1: 0.5);

		private static void VerdictEntretien(string quoi, bool ok, string detail) =>
			GD.Print($"[BancPiece] entretien, {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		private static string EnClair(MiniJeu j) => j switch
		{
			MiniJeuDerouiller d => $"q = {d.Q:0.000} (effacé {d.Geste.Efface:0.00}, régularité {d.Geste.Regularite:0.00})",
			MiniJeuHuiler h => $"q = {h.Q:0.000} (couverture {h.Geste.Couverture:0.00}, excès {h.Geste.Exces:0.00})",
			_ => "",
		};

		// Où est la main après `t` secondes : aller, retour, en descendant, puis en remontant.
		private static Vector2 Balayer(double t, MainPlate m, double vitesse, Rect2 zone, double pas)
		{
			if (m.Pas > 0) pas = m.Pas;
			double x0 = zone.Position.X + m.X0 * zone.Size.X, l = (m.X1 - m.X0) * zone.Size.X, y0 = zone.Position.Y + m.Y0 * zone.Size.Y, h = (m.Y1 - m.Y0) * zone.Size.Y;
			double s = t * vitesse * m.Allure;
			int k = (int)(s / l), n = (int)System.Math.Round(h / pas) + 1, rang = k % (2 * n);
			double r = s - k * l;
			return new Vector2((float)(k % 2 == 0 ? x0 + r : x0 + l - r), (float)(y0 + System.Math.Min(h, pas * (rang < n ? rang : 2 * n - 1 - rang))));
		}

		private static Rect2 ZoneMetal(string outil)
		{
			var m = FormesOutils.Metal(outil, 240, 160);
			int x0 = 240, x1 = 0, y0 = 160, y1 = 0;
			for (int i = 0; i < m.Length; i++)
				if (m[i]) { x0 = Mathf.Min(x0, i % 240); x1 = Mathf.Max(x1, i % 240); y0 = Mathf.Min(y0, i / 240); y1 = Mathf.Max(y1, i / 240); }
			return new Rect2(x0 - 4, y0 + 5, x1 - x0 + 8, y1 - y0 - 8);
		}

		private static readonly Rect2 ZoneManche = new(-4, 4, HuilageGeste.L + 8, 16);   // repère du manche

		// --- 1. La formule ---------------------------------------------------------------

		private static void FormuleEntretien()
		{
			BrossageGeste Brosser(string outil, MainPlate m, double tol)
			{
				var metal = FormesOutils.Metal(outil, 240, 160);
				var g = new BrossageGeste(PlaquesRouille.Semer(outil, 0.5, metal, 240), metal, 240, tol);
				Rect2 zone = ZoneMetal(outil);
				for (int i = 0; i < 60 * 60; i++) { var p = Balayer(i / 60.0, m, 240, zone, 11); if (g.Avancer(1 / 60.0, p.X, p.Y, true)) break; }
				return g;
			}
			HuilageGeste Huiler(MainPlate m, double tol)
			{
				var g = new HuilageGeste(tol);
				for (int i = 0; i < 60 * 60; i++) { var p = Balayer(i / 60.0, m, 90, ZoneManche, 8); if (g.Avancer(1 / 60.0, p.X, p.Y, true)) break; }
				return g;
			}
			void Cas(string nom, double min, double max, double q, string detail) =>
				VerdictEntretien("q " + nom, q >= min && q <= max, $"q = {q:0.000}, attendu [{min} ; {max}] ({detail})");
			void B(string nom, double min, double max, MainPlate m, double tol = 1, string outil = "beche")
			{ var g = Brosser(outil, m, tol); Cas("brosse, " + nom, min, max, g.Q, $"effacé {g.Efface:0.00}, régularité {g.Regularite:0.00}"); }
			void H(string nom, double min, double max, MainPlate m, double tol = 1)
			{ var g = Huiler(m, tol); Cas("huile, " + nom, min, max, g.Q, $"couverture {g.Couverture:0.00}, excès {g.Exces:0.00}"); }

			foreach (string outil in new[] { "beche", "serpe", "scie", "arrosoir", "grelinette", "secateur" }) B("bon geste, " + outil, 0.95, 1, new(), outil: outil);
			B("sur place", 0, 0.2, SurPlace);
			B("moitié gauche seulement", 0.2, 0.75, new(X1: 0.5));
			B("trop vif", 0, 0.2, new(3));
			B("trop lent", 0, 0.2, new(0.3));
			B("trop vif, main exercée", 0.9, 1, new(3), 2.5);
			B("sur place, main exercée", 0, 0.3, SurPlace, 2.5);
			H("bon geste", 0.9, 1, new());
			H("sur place", 0, 0.15, SurPlace);
			H("milieu seulement", 0.1, 0.5, AuMilieu);
			H("traits qui se recouvrent", 0.5, 0.9, new(Pas: 4));
			H("trop lent, excès", 0.2, 0.6, new(0.33));
			H("trop lent, main exercée", 0.65, 1, new(0.33), 2.5);
			var pose = new HuilageGeste(1);
			for (int i = 0; i < 180; i++) pose.Avancer(1 / 60.0, 100, 12, true);
			VerdictEntretien("huile, pinceau posé sans bouger : il coule là, rien ailleurs", pose.Trop(12 * HuilageGeste.L + 100) >= 1 && pose.Dose[0] == 0 && pose.Q < 0.05, $"q = {pose.Q:0.000}");
			var a = PlaquesRouille.Semer("beche", 0.5, FormesOutils.Metal("beche", 240, 160), 240);
			var b = PlaquesRouille.Semer("beche", 0.3, FormesOutils.Metal("beche", 240, 160), 240);
			int na = System.Array.FindAll(a, r => r > 0).Length, nb = System.Array.FindAll(b, r => r > 0).Length;
			VerdictEntretien("plus le métal est rongé, plus il y a de rouille", nb > na && na > 0, $"{na} → {nb} pixels");
		}

		// --- 2. et 3. Des parties à la souris --------------------------------------------

		private async Task BancEntretien()
		{
			FormuleEntretien();
			await PartieEntretien<MiniJeuDerouiller>("derouiller", "serpe —", "Dérouiller", new(X1: 0.5), "moitie");
			await PartieEntretien<MiniJeuHuiler>("huiler", "pioche —", "Huiler le manche", new(0.33), "exces");
		}

		private async Task PartieEntretien<T>(string jeu, string objet, string verbe, MainPlate maladroite, string defaut) where T : MiniJeu
		{
			var bloc = AvecMains(BlocAtelierMele(), false);
			var p = PieceBanc(() => bloc);
			int reponses = 0;
			p.SurReponse = _ => reponses++;
			if (await OuvrirJeu<T>(p, objet, verbe) == null) { VerdictEntretien(jeu, false, "le mini-jeu ne s'ouvre pas"); p.Fermer(); return; }
			VerdictEntretien(jeu + ", geste sûr absent", !p.Objets[p.DernierClic].Menu.Exists(m => m.Verbe.Contains("geste sûr")), objet);
			await ClichePieceImage($"piece_atelier_{jeu}_debut.png");
			foreach (var touche in new[] { Key.Escape, Key.None })
			{
				if (p.JeuOuvert == null) await OuvrirJeu<T>(p, objet, verbe);
				await JouerEntretien(p, new MainPlate(), null, secondes: 1.5);
				await Abandon(p, touche);
				VerdictEntretien($"{jeu}, {(touche == Key.Escape ? "Échap" : "clic droit")}", reponses == 0 && p.JeuOuvert == null && p.MessageAffiche == ""
					&& !p.IsQueuedForDeletion() && GetTree().Paused, $"{reponses} commande envoyée, pièce ouverte et en pause");
			}
			foreach (bool bien in new[] { true, false })
			{
				reponses = 0;
				var j = await OuvrirJeu<T>(p, objet, verbe);
				await JouerEntretien(p, bien ? new MainPlate() : maladroite, $"piece_atelier_{jeu}_{(bien ? "bon" : defaut)}");
				VerdictEntretien($"{jeu}, partie {(bien ? "bonne" : defaut)} à la souris", (bien ? j.Q > 0.75 : j.Q < 0.75) && reponses == 1 && p.JeuOuvert == null,
					$"{EnClair(j)}, {reponses} commande, « {p.MessageAffiche} »");
			}
			p.Fermer();
			await Images(2);
		}

		/// <summary>Joue le jeu ouvert comme `m`, jusqu'à la réponse du moteur (ou `secondes`, clic encore tenu). La souris suit
		/// l'horloge : la VM ne peint que quelques images par seconde. Clichés `{photos}_geste.png` (au tiers) et `{photos}_fin.png`.</summary>
		private async Task JouerEntretien(PieceInterieure p, MainPlate m, string photos, double secondes = 90)
		{
			var j = p.JeuOuvert;
			var d = j as MiniJeuDerouiller;
			var h = j as MiniJeuHuiler;
			Rect2 zone = d != null ? ZoneMetal(d.Outil) : new Rect2(MiniJeuHuiler.PointManche(ZoneManche.Position.X, ZoneManche.Position.Y), ZoneManche.Size);
			Vector2 Ici(double t) => j.VersEcran(Balayer(t, m, d != null ? 240 : 90, zone, d != null ? 11 : 8));
			bool Fini() => d != null ? d.Geste.Usure >= 1 || d.Geste.Efface >= 0.95 : h.Geste.Reste <= 0 || h.Geste.Couverture >= 0.96;
			SourisJeu(Ici(0), true, bouton: true);
			ulong t0 = Time.GetTicksMsec();
			double T() => (Time.GetTicksMsec() - t0) / 1000.0;
			Image cliche = null;
			while (p.JeuOuvert == j && !Fini() && T() < secondes)
			{
				SourisJeu(Ici(T()), true, bouton: false);
				await Images(1);
				if (photos == null || cliche != null || (d != null ? d.Geste.Efface < 0.3 || !d.Geste.Mord : h.Geste.Couverture < 0.4)) continue;
				SourisJeu(Ici(T()), true, bouton: false);
				await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
				cliche = GetViewport().GetTexture().GetImage();
			}
			if (secondes < 90) return;
			if (photos != null) await ClichePieceImage(photos + "_fin.png");
			SourisJeu(Ici(0), false, bouton: true);
			if (cliche != null) GD.Print($"[BancPiece] {photos}_geste.png ({cliche.SavePng(CaptureInterieur.PathJoin(photos + "_geste.png"))})");
			else if (photos != null) VerdictEntretien(photos + "_geste.png", false, "image jamais prise");
			for (int i = 0; i < 600 && p.JeuOuvert != null; i++) await Images(1);
		}

		// --- 4. Le vrai moteur -----------------------------------------------------------

		private async Task EntretienReel()
		{
			foreach (var (objet, verbe) in new[] { ("arrosoir —", "Dérouiller"), ("pioche —", "Huiler le manche") })
			{
				var sur = AvecMains(BlocAtelierMele(), true);
				var ps = PieceBanc(() => sur);
				ps.SurReponse = ReponseOutilDepuisPanneau;
				await OuvrirJeu<MiniJeu>(ps, objet, verbe + " — geste sûr");
				VerdictEntretien(verbe + ", geste sûr, un clic", ps.JeuOuvert == null && ps.MessageAffiche.Contains("assez sûre"), $"« {ps.MessageAffiche} »");
				ps.Fermer();
				await Images(2);
			}
			double MetalArrosoir() => PlacesPiece.ParId(JoueurAffiche())["arrosoir"]["pieces"].AsGodotDictionary()["metal"].AsDouble();
			double avant = MetalArrosoir();
			var (q, mot) = await JouerReel("arrosoir —", "Dérouiller", new MainPlate(X0: 0.5));
			double apres = MetalArrosoir(), attendu = avant + q * 0.5 * (1 - avant);   // 0,5 = part rendue par un brossage parfait (moteur)
			VerdictEntretien("moteur, métal rendu à hauteur de q", mot == "arrosoir dérouillé" && q is > 0 and < 1 && System.Math.Abs(apres - attendu) < 1e-4,
				$"« {mot} », q = {q:0.000}, métal {avant:0.0000} → {apres:0.0000}, attendu {attendu:0.0000}");
			var lus = new List<string>();
			foreach (var m in new[] { AuMilieu, new MainPlate() })
			{
				(q, mot) = await JouerReel("pioche —", "Huiler le manche", m);
				lus.Add($"{PlacesPiece.ParId(JoueurAffiche())["pioche"]["huile"]}");
				GD.Print($"[BancPiece] huiler au moteur : q = {q:0.000}, « {mot} », lu « {lus[^1]} »");
			}
			VerdictEntretien("moteur, l'huile suit q", lus[0] == "l'huile s'en va" && lus[1] == "huilé", string.Join(" → ", lus));
		}

		// Bloc forgé (le menu propose), vrai moteur (il répond) → q joué et sa phrase.
		private async Task<(double, string)> JouerReel(string objet, string verbe, MainPlate m)
		{
			var bloc = BlocAtelierMele();
			var p = PieceBanc(() => bloc);
			p.SurReponse = ReponseOutilDepuisPanneau;
			var j = await OuvrirJeu<MiniJeu>(p, objet, verbe);
			if (j == null) { VerdictEntretien(verbe, false, "le mini-jeu ne s'ouvre pas"); p.Fermer(); return (0, ""); }
			await JouerEntretien(p, m, null);
			var r = (j.Q, p.MessageAffiche);
			p.Fermer();
			await Images(2);
			return r;
		}
	}
}
