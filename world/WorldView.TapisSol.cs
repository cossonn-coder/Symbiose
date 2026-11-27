// SYMBIOSE — WorldView.TapisSol.cs (partial de WorldView, sprint SOL & MÉTÉO EN SPLATS ③)
// Le câblage VUE du TAPIS DU SOL (visuals/TapisSol.cs + tapis_sol.gdshader) :
//   · la tuile de sol reçoit le matériau du tapis au lieu de SolMateriau ;
//   · son maillage n'émet plus le rectangle texturé d'un losange cuit (SolTexture)
//     mais le LOSANGE exact du plot, dont les UV portent les coordonnées MONDE des
//     coins (le grain reste attaché au sol quand la vue pivote, D35), et deux quads
//     de FLANC (faces gauche / droite) dont les UV portent la profondeur sous l'arête
//     (le shader cisaille la bande de flanc vue de face, ②) ;
//   · Maj+F11 reconstruit le sol (ancien ↔ tapis).
//
// 📖 Pourquoi deux quads de flanc au lieu du polygone triangulé d'avant : la
// profondeur sous l'arête est une fonction AFFINE par face (l'arête monte d'un côté,
// descend de l'autre) ; un triangle à cheval sur les deux faces l'interpolerait faux.
// Même surface couverte, même ordre de peinture (flanc puis dessus, plot par plot).
// Vue pure : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private TapisSol _tapisSol;

		/// <summary>Orientation D35 courante (quarts de tour) — lue par le tapis.</summary>
		internal static int OrientationVue => _orientation;

		/// <summary>Paliers de zoom (le tapis en charge un jeu par palier).</summary>
		internal static float[] ZoomPaliers => ZoomSteps;

		/// <summary>Teinte d'un type de sol (palette du tapis = même source que l'ancien sol).</summary>
		internal static Color CouleurSol(string sol) => SoilColor(sol);

		// Matériau d'une tuile de sol : celui du tapis s'il est actif, sinon l'ancien.
		private Material MateriauSol(string tileId, string sol, Vector2 origine, int rows, int cols)
		{
			if (!TapisSol.Actif) return SolMateriau.Materiau;
			if (_tapisSol == null)
			{
				_tapisSol = new TapisSol { Name = "TapisSol" };
				AddChild(_tapisSol);
			}
			return _tapisSol.Materiau(tileId, sol, origine, rows, cols);
		}

		// Maj+F11 : le sol change de peintre → reconstruction (comme une rotation) ;
		// les couches fusionnées redessinent (elles se taisent quand le tapis est actif).
		private void BasculerTapis()
		{
			if (_world == null) return;
			RebuildWorld();
			_couvertureLayer?.QueueRedraw();
			_litterLayer?.QueueRedraw();
			_mulchLayer?.QueueRedraw();
			_snowLayer?.QueueRedraw();
			_puddleLayer?.QueueRedraw();   // ④ : flaque, marais, berge
			_tracesSol?.Redessiner();      // ④ : craquelé
			GD.Print($"[TapisSol] Maj+F11 → sol {(TapisSol.Actif ? "en tapis de matériaux" : "ancien (SolTexture + couches)")}.");
		}

		// Maillage d'une tuile en mode tapis : pour chaque plot, flanc (2 faces) puis dessus.
		private static ArrayMesh MaillageTuileTapis(SolTuile tuile)
		{
			const float hw = TileWPx / 2f, hh = TileHPx / 2f;
			var m = _maillageReutilise;   // fil principal seul (PERF VUE ④)
			m.Vider();
			Color blanc = Colors.White;
			for (int i = 0; i < tuile.Plots.Count; i++)
			{
				var p = tuile.Plots[i];
				float rise = tuile.Rises[i];
				Vector2 b = p.BaseScreen;
				if (rise != 0f)
				{
					// UV = (face, profondeur sous l'arête du dessus) ; arête = profondeur 0.
					Vector2 w = b + new Vector2(-hw, 0f), s = b + new Vector2(0f, hh), e = b + new Vector2(hw, 0f);
					Vector2 up = new(0f, -rise);
					m.AjouterQuad(w + up, s + up, s, w, new(-1f, 0f), new(-1f, 0f), new(-1f, rise), new(-1f, rise), blanc);
					m.AjouterQuad(s + up, e + up, e, s, new(-2f, 0f), new(-2f, 0f), new(-2f, rise), new(-2f, rise), blanc);
				}
				// Dessus : les 4 coins MONDE du plot, projetés et remontés du relief.
				float x0 = tuile.Origine.X + p.C * PlotCm, y0 = tuile.Origine.Y + p.R * PlotCm;
				float x1 = x0 + PlotCm, y1 = y0 + PlotCm;
				Vector2 h = new(0f, -rise);
				m.AjouterQuad(WorldToScreen(x0, y0) + h, WorldToScreen(x1, y0) + h,
					WorldToScreen(x1, y1) + h, WorldToScreen(x0, y1) + h,
					new(x0, y0), new(x1, y0), new(x1, y1), new(x0, y1), blanc);
			}
			return m.Construire();
		}
	}
}
