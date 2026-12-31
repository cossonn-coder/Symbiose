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

		/// <summary>Teinte du SOL NU d'un type de sol dans le tapis. RETOURS F5 SPLATS ③
		/// (D146 c) : brun sombre et calme (Palette16.SolNu*), plus l'ancienne teinte
		/// placeholder (SoilColor, gardée pour l'ancien sol Maj+F11).</summary>
		internal static Color CouleurSol(string sol) => sol switch
		{
			"terre"  => Palette16.SolNuTerre,
			"argile" => Palette16.SolNuArgile,
			"sable"  => Palette16.SolNuSable,
			SolAllee => Palette16.FondPierre,
			_        => SoilColor(sol),
		};

		/// <summary>« Type de sol » des ALLÉES (décor non simulé, PoserAllees).</summary>
		internal const string SolAllee = "allee";

		// RETOURS F5 SPLATS ③ (D146 d, repris du stash « pixelart④ partiel ») — les ALLÉES : les
		// chemins de 50 cm entre tuiles (décor NON simulé) laissaient voir le fond de fenêtre
		// vert uni (FondChemin). Un seul quad au niveau du sol, sur le rectangle englobant des
		// tuiles, peint AVANT elles (premier enfant de _ground) : les tuiles le recouvrent, il
		// ne reste visible qu'entre elles. Il passe par le MÊME shader que les tuiles (tuile
		// « allees » du tapis, géométrie sable_gravier, palette « pierre ») : aucun bloc du
		// snapshot ne la cite → cartes de champs vides = gravier nu ; la neige y prend le plus
		// épais manteau des tuiles (TapisSol.SetNeige).
		// 📖 Pourquoi pas une bande par chemin : un quad = 2 triangles, et l'ordre de peinture
		// est gratuit (dessiné en premier) — les chemins se déduisent des trous entre tuiles.
		private void PoserAllees(Node2D ground, Godot.Collections.Array tuiles)
		{
			if (!TapisSol.Actif || tuiles.Count == 0) return;
			float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
			foreach (var tv in tuiles)
			{
				var t = tv.AsGodotDictionary();
				float ox = (float)t["origin_x_cm"].AsDouble(), oy = (float)t["origin_y_cm"].AsDouble();
				x0 = Mathf.Min(x0, ox); y0 = Mathf.Min(y0, oy);
				x1 = Mathf.Max(x1, ox + t["cols"].AsInt32() * PlotCm);
				y1 = Mathf.Max(y1, oy + t["rows"].AsInt32() * PlotCm);
			}
			var m = _maillageReutilise;
			m.Vider();
			m.AjouterQuad(WorldToScreen(x0, y0), WorldToScreen(x1, y0), WorldToScreen(x1, y1), WorldToScreen(x0, y1),
				new(x0, y0), new(x1, y0), new(x1, y1), new(x0, y1), Colors.White);
			ground.AddChild(new MeshInstance2D
			{
				Name = "Allees",
				Mesh = m.Construire(),
				TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
				Material = MateriauSol("allees", SolAllee, new Vector2(x0, y0), 1, 1),
			});
		}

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
		private ArrayMesh MaillageTuileTapis(SolTuile tuile)
		{
			const float hw = TileWPx / 2f, hh = TileHPx / 2f;
			var m = _maillageReutilise;   // fil principal seul (PERF VUE ④)
			m.Vider();
			Color blanc = Colors.White;
			foreach (int i in OrdrePeinture(tuile))
			{
				var p = tuile.Plots[i];
				float rise = tuile.Rises[i], remuee = tuile.Remuee[i];
				float bloc = rise - Mathf.Max(0f, remuee);   // sous un tas, le sol d'avant
				Vector2 b = p.BaseScreen;
				if (bloc > 0f)
				{
					// UV = (−1 − face − 2 × n° de plot, profondeur sous l'arête du dessus) ; arête = 0.
					// Le n° de plot (64 par rang) laisse le flanc foncer avec la terre mouillée du dessus.
					float g = -1f - 2f * (64 * p.R + p.C), d = g - 1f;   // face gauche, face droite
					Vector2 w = b + new Vector2(-hw, 0f), s = b + new Vector2(0f, hh), e = b + new Vector2(hw, 0f);
					Vector2 up = new(0f, -bloc);
					m.AjouterQuad(w + up, s + up, s, w, new(g, 0f), new(g, 0f), new(g, bloc), new(g, bloc), blanc);
					m.AjouterQuad(s + up, e + up, e, s, new(d, 0f), new(d, 0f), new(d, bloc), new(d, bloc), blanc);
				}
				// Dessus : les 4 coins MONDE du plot, projetés et remontés du relief.
				float x0 = tuile.Origine.X + p.C * PlotCm, y0 = tuile.Origine.Y + p.R * PlotCm;
				float x1 = x0 + PlotCm, y1 = y0 + PlotCm;
				if (remuee > 0f) { EmettreTas(m, p, new Vector2(x0 + x1, y0 + y1) / 2f, rise, remuee); continue; }
				Vector2 h = new(0f, -rise);
				m.AjouterQuad(WorldToScreen(x0, y0) + h, WorldToScreen(x1, y0) + h,
					WorldToScreen(x1, y1) + h, WorldToScreen(x0, y1) + h,
					new(x0, y0), new(x1, y0), new(x1, y1), new(x0, y1), blanc);
				if (remuee < 0f) EmettreTrou(m, tuile, p, rise, -remuee);
			}
			return m.Construire();
		}
	}
}
