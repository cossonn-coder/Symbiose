// SYMBIOSE — WorldView.BancAffuter.cs (partial de WorldView, sprint MINI-JEUX DE L'ATELIER ②, D185)
// BANC VM du mini-jeu d'AFFÛTAGE, joué dans les bancs de pièce (`tools/capture_vm.sh -b full --interieur abri|atelier`) :
//  1. la FORMULE de q sur des gestes simulés à 60 images/s, sans affichage (AffutageGeste) : bon, mauvais angle, bord de
//     fenêtre, irrégulier, trop vif, main exercée — chaque q doit tomber dans son intervalle ;
//  2. des parties jouées par de VRAIS événements souris, photographiées : début, bon angle, mauvais angle, fin
//     (`piece_{lieu}_affuter_{pierre|meule}_*.png`) ;
//  3. ABANDON par Échap et par clic droit en plein geste : aucune commande envoyée, la pièce reste ouverte, en pause ;
//  4. le GESTE SÛR : proposé si le bloc joueur le dit, absent sinon ; `sur` parvient au vrai moteur (qui refuse : pas acquis).
// Banc : golden non concerné.

using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static void VerdictAffuter(string quoi, bool ok, string detail) =>
			GD.Print($"[BancPiece] affûter, {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		// --- 1. La formule ---------------------------------------------------------------

		// `vitesse(t)` = vitesse de pointe voulue (longueurs/s) ; la main va et vient d'un bout à l'autre en débordant.
		private static AffutageGeste Simuler(double cible, double tol, bool meule, System.Func<double, double> angle, System.Func<double, double> vitesse)
		{
			var g = new AffutageGeste(cible, tol, meule);
			double phase = 0.0;
			for (int i = 0; i < 60 * 60; i++)
			{
				double t = i / 60.0;
				phase += vitesse(t) / 0.6 / 60.0;
				if (g.Avancer(1 / 60.0, 0.5 - 0.6 * System.Math.Cos(phase), angle(t), true)) break;
			}
			return g;
		}

		private static void FormuleAffuter()
		{
			void Cas(string nom, double min, double max, AffutageGeste g) =>
				VerdictAffuter($"q {nom}", g.Q >= min && g.Q <= max, $"q = {g.Q:0.000}, attendu [{min} ; {max}]");
			Cas("bon geste, pierre", 0.95, 1, Simuler(15, 1, false, _ => 15, _ => 1.2));
			Cas("bon geste, meule", 0.95, 1, Simuler(30, 1, true, _ => 30, _ => 1.2));
			Cas("bord de fenêtre", 0.4, 0.8, Simuler(15, 1, false, _ => 19.5, _ => 1.2));
			Cas("mauvais angle", 0, 0, Simuler(15, 1, false, _ => 30, _ => 1.2));
			Cas("angle qui tremble", 0.3, 0.8, Simuler(15, 1, false, t => 15 + 7 * System.Math.Sin(t * 5), _ => 1.2));
			double Saccade(double t) => t % 1.0 < 0.5 ? 0.3 : 3.2;
			var saccade = Simuler(15, 1, false, _ => 15, Saccade);
			Cas("irrégulier", 0.02, 0.7, saccade);
			Cas("trop vif", 0, 0.45, Simuler(15, 1, false, _ => 15, _ => 6));
			Cas("trop lent", 0, 0, Simuler(15, 1, false, _ => 15, _ => 0.3));
			Cas("angle à 9°, main exercée", 0.6, 1, Simuler(15, 2.5, false, _ => 24, _ => 1.2));
			Cas("irrégulier, main exercée", saccade.Q + 0.1, 1, Simuler(15, 2.5, false, _ => 15, Saccade));
			var cale = new AffutageGeste(30, 1, true);
			for (int i = 0; i < 60; i++) cale.Avancer(1 / 60.0, 0, 30, true);
			double lancee = cale.Regime;
			for (int i = 0; i < 30; i++) cale.Avancer(1 / 60.0, i % 10 / 10.0, 30, true);
			VerdictAffuter("roue lancée puis calée par des coups trop vifs", lancee >= 1 && cale.Regime < 0.65, $"{lancee:0.00} → {cale.Regime:0.00}");
			VerdictAffuter("jamais touché", new AffutageGeste(15, 1, false).Q == 0, "q = 0");
		}

		// --- 2. et 3. Des parties à la souris --------------------------------------------

		private static GDict AvecMains(GDict bloc, bool sur)
		{
			var mains = new GDict();
			foreach (string a in new[] { "affuter_pierre", "affuter_meule", "emmancher", "derouiller", "huiler", "panier", "tuteurs" }) mains[a] = new GDict { ["tolerance"] = 1.0, ["sur_possible"] = sur };
			bloc["mains"] = mains;
			bloc["etabli"] = new GDict { ["angles_deg"] = new GDict { ["scie"] = 22.5, ["hache"] = 30.0 } };
			return bloc;
		}

		private async Task BancAffuter()
		{
			FormuleAffuter();
			bool atelier = BancLieu == "atelier";
			await PartieAffuter("pierre", "scie —", atelier ? "Affûter à la pierre" : "Affûter", 22.5f, 6f);
			if (atelier) await PartieAffuter("meule", "hache —", "Affûter à la meule", 30f, 12f);
		}

		private async Task PartieAffuter(string avec, string objet, string verbe, float bon, float mauvais)
		{
			var bloc = AvecMains(BancLieu == "atelier" ? BlocAtelierMele() : BlocMele(), false);
			var p = PieceBanc(() => bloc);
			int reponses = 0;
			p.SurReponse = _ => reponses++;
			string nom = $"piece_{BancLieu}_affuter_{avec}_";

			var j = await OuvrirJeu<MiniJeuAffuter>(p, objet, verbe);
			if (j == null) { VerdictAffuter(avec, false, "le mini-jeu ne s'ouvre pas"); p.Fermer(); return; }
			VerdictAffuter(avec + ", geste sûr absent", !p.Objets[p.DernierClic].Menu.Exists(m => m.Verbe.Contains("geste sûr")), objet);
			await ClichePieceImage(nom + "debut.png");
			await Glisser(j, mauvais, 0.8f, nom + "mauvais_angle.png", arreter: g => g.Usure > 0.3);
			VerdictAffuter(avec + ", mauvais angle à la souris", j.Q == 0 && j.Geste.Usure > 0.3, $"q = {j.Q:0.000}");
			await Abandon(p, Key.Escape);
			VerdictAffuter(avec + ", Échap", reponses == 0 && p.MessageAffiche == "" && p.JeuOuvert == null && IsInstanceValid(p) && !p.IsQueuedForDeletion()
				&& GetTree().Paused, $"{reponses} commande envoyée, pièce ouverte et en pause");

			j = await OuvrirJeu<MiniJeuAffuter>(p, objet, verbe);
			await Glisser(j, bon, 0.8f, null, arreter: g => g.Usure > 0.05);
			await Abandon(p, Key.None);
			VerdictAffuter(avec + ", clic droit", reponses == 0 && p.JeuOuvert == null && !p.IsQueuedForDeletion(), $"{reponses} commande envoyée");

			j = await OuvrirJeu<MiniJeuAffuter>(p, objet, verbe);
			await Glisser(j, bon, 0.8f, nom + "bon_angle.png", arreter: null);
			double q = j.Q;
			await ClichePieceImage(nom + "fin.png");
			for (int i = 0; i < 600 && p.JeuOuvert != null; i++) await Images(1);
			VerdictAffuter(avec + ", partie à la souris", q > 0.8 && reponses == 1 && p.JeuOuvert == null, $"q = {q:0.000}, {reponses} commande, « {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}

		private async Task<T> OuvrirJeu<T>(PieceInterieure p, string objet, string verbe) where T : MiniJeu
		{
			await Images(2);
			if (p.PointDe(objet) is not Vector2 pt) return null;
			await ClicReel(pt);
			if (p.BoutonsMenu().Find(b => b.Text == verbe) is not Button b) return null;
			await ClicReel(b.GetGlobalRect().GetCenter());
			return p.JeuOuvert as T;
		}

		/// <summary>Glisse le long du fil, clic tenu, jusqu'à la fin du jeu (ou `arreter`) ; `image` est prise au
		/// premier instant où, le geste établi (un quart de séance), la lame est posée — et mord, si l'angle est bon.</summary>
		/// Aller-retour à vitesse CONSTANTE : la VM peint peu d'images par seconde, une sinusoïde y serait mal échantillonnée.
		private async Task Glisser(MiniJeuAffuter j, float angle, float vitesse, string image, System.Predicate<AffutageGeste> arreter)
		{
			var g = j.Geste;
			Vector2 Ici(double t) => j.VersEcran(MiniJeuAffuter.PointPour(-0.1 + 1.2 * (1.0 - System.Math.Abs(t * vitesse / 1.2 % 2.0 - 1.0)), angle));
			SourisJeu(Ici(0), true, bouton: true);
			ulong t0 = Time.GetTicksMsec();
			bool fini = false;
			int images = 0;
			while (!fini && Time.GetTicksMsec() - t0 < 40000)
			{
				SourisJeu(Ici((Time.GetTicksMsec() - t0) / 1000.0), true, bouton: false);
				await Images(1);
				images++;
				fini = arreter != null ? arreter(g) : g.Usure >= 1.0 || System.Array.TrueForAll(g.Fil, c => c >= 0.9);
				if (image == null || g.Usure < 0.2 || !g.Contact || (arreter == null && !g.Mord)) continue;
				SourisJeu(Ici((Time.GetTicksMsec() - t0) / 1000.0), true, bouton: false);   // en mouvement à l'image prise
				await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
				var img = GetViewport().GetTexture().GetImage();
				GD.Print($"[BancPiece] {image} ({img.SavePng(CaptureInterieur.PathJoin(image))})");
				image = null;
			}
			GD.Print($"[BancPiece] glissé : {images} images en {(Time.GetTicksMsec() - t0) / 1000.0:0.0} s");
			if (image != null) VerdictAffuter(image, false, "image jamais prise");
			if (arreter == null) SourisJeu(Ici(0), false, bouton: true);
		}

		private void SourisJeu(Vector2 pt, bool tenu, bool bouton)
		{
			var masque = tenu ? MouseButtonMask.Left : 0;
			GetViewport().PushInput(bouton
				? new InputEventMouseButton { Position = pt, GlobalPosition = pt, ButtonIndex = MouseButton.Left, ButtonMask = masque, Pressed = tenu }
				: new InputEventMouseMotion { Position = pt, GlobalPosition = pt, ButtonMask = masque }, true);
		}

		// Échap, ou clic droit (Key.None), le bouton gauche étant encore tenu ; puis on le relâche.
		private async Task Abandon(PieceInterieure p, Key touche)
		{
			Vector2 pt = p.JeuOuvert.VersEcran(new Vector2(120, 80));
			if (touche != Key.None) GetViewport().PushInput(new InputEventKey { Keycode = touche, Pressed = true }, true);
			else foreach (bool appui in new[] { true, false })
				GetViewport().PushInput(new InputEventMouseButton { Position = pt, GlobalPosition = pt, ButtonIndex = MouseButton.Right, Pressed = appui }, true);
			SourisJeu(pt, false, bouton: true);
			await Images(3);
		}

		/// <summary>Un verbe cliqué a-t-il ouvert un mini-jeu ? On le joue bien, jusqu'à la réponse du moteur.</summary>
		private async Task JouerSiJeu(PieceInterieure p, float angle)
		{
			if (p.JeuOuvert is MiniJeuEmmancher e) { await JouerEmmancher(p, e, new Main4(), null); return; }
			if (p.JeuOuvert is MiniJeuDerouiller or MiniJeuHuiler) { await JouerEntretien(p, new MainPlate(), null); return; }
			if (p.JeuOuvert is MiniJeuPanier or MiniJeuTuteurs) { await JouerConstruire(p, new MainFine(), null); return; }
			if (p.JeuOuvert is not MiniJeuAffuter j) return;
			await Glisser(j, angle, 0.8f, null, null);
			for (int i = 0; i < 600 && p.JeuOuvert != null; i++) await Images(1);
		}

		// --- 4. Le geste sûr -------------------------------------------------------------

		private async Task GesteSurReel()
		{
			string verbe = (BancLieu == "atelier" ? "Affûter à la pierre" : "Affûter") + " — geste sûr";
			var bloc = AvecMains(BancLieu == "atelier" ? BlocAtelierMele() : BlocMele(), true);
			var p = PieceBanc(() => bloc);
			p.SurReponse = ReponseOutilDepuisPanneau;
			await OuvrirJeu<MiniJeuAffuter>(p, "scie —", verbe);
			VerdictAffuter("geste sûr, un clic", p.JeuOuvert == null && p.MessageAffiche.Contains("assez sûre"), $"« {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}
	}
}
