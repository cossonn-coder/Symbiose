// SYMBIOSE — WorldView.Comparaison.cs (partial de WorldView, RAPPORT PERF ③ — D147 R8-R9)
// BANC VM « planche ancien ↔ splats » : pour chaque palier ×1 → ×32, le MÊME cadrage
// capturé splats ÉTEINTS (ancien rendu : dessin vectoriel, sol SolTexture, lisière
// générée) et ALLUMÉS, composés côte à côte dans une seule PNG par palier :
//   <dossier>/<famille>_x<N>.png   (1920 × 572 : bandeau 32 px + 2 × 956 × 540)
// Sert de base de jugement à la /conception D145 (« pixel-art dessiné ou réduction
// 3D ? »). « Yeux » de Nico sur la VM sans écran — pas un livrable joueur.
//
// Arguments (après `--`) :
//   --capture-comparaison=<famille>[,plante]  active le banc (plantes, maison, sol,
//                                        faune…) ; le nom ne sert qu'aux fichiers et au
//                                        bandeau. `,plante` : cadrage sur la PLUS GRANDE
//                                        plante à ≤ 3 m du point visé (axe du collet, mi-
//                                        hauteur), même point à tous les paliers ;
//                                        `,carpo` : 4 carpophores SYNTHÉTIQUES posés
//                                        autour du point visé (patron BancVivant : aucun
//                                        champignon en jeu les premières années, D110 h)
//   --capture-comparaison-dir=<dossier>  dossier de sortie (absolu ; défaut user://)
// Cadrage = --capture-banc / --capture-centre (posés par AppliquerCapture). Lancé par
// `tools/capture_vm.sh -V FAMILLE` ; INACTIF sans l'argument (F5 de Nico intact).
//
// Bascule = celle de Maj+F11 SANS les icônes (hors périmètre, R8) : plantes, lisière,
// sol. Les autres peintres (maison, structures, faune, carpophores, pièces au sol)
// lisent `PlantRenderer.SplatsActifs` à leur dessin.
//
// 📖 Pédagogie Godot/C# :
//  - `async void` + `await ToSignal(...)` : on écrit la séquence (poser → attendre la
//    cuisson → lire l'image) comme un programme linéaire ; chaque `await` rend la main
//    au moteur jusqu'au signal (fin de minuterie, image suivante). Équivalent d'une
//    machine à états à la main, sans les états — comme une coroutine.
//  - On lit la texture du SubViewport du MONDE (960×540, sans HUD), pas la fenêtre :
//    c'est l'image pixel-art avant l'agrandissement ×2 du conteneur.
//  - Image n'a pas de primitive texte : le bandeau est un Label rendu dans un petit
//    SubViewport hors écran, dont on relit l'image comme celle du monde.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string[] ArgComparaison = ArgCapture("comparaison")?.Split(',');
		private static readonly string CaptureComparaison = ArgComparaison?[0];
		private const float ComparaisonRayonCm = 300f;
		private static readonly string CaptureComparaisonDir = ArgCapture("comparaison-dir");
		private static readonly float[] PaliersComparaison = { 1f, 2f, 4f, 8f, 16f, 32f };
		private const float ComparaisonAmorceSec = 5f;    // snapshot appliqué, fondus finis
		private const int ComparaisonReposImages = 10;   // file de cuisson vide N images d'affilée
		private const float ComparaisonMargeSec = 1.5f;  // pièces chargées à leur 1er dessin
		private const float ComparaisonMaxSec = 120f;    // garde : VM chargée, cuisson lente
		private const int DemiLargeur = 956, Separation = 8, Bandeau = 32;

		// Appelé en fin d'AppliquerCapture (caméra déjà sur --capture-centre).
		private async void LancerComparaison()
		{
			if (CaptureComparaison == null || _camera == null) return;
			await ToSignal(GetTree().CreateTimer(ComparaisonAmorceSec), SceneTreeTimer.SignalName.Timeout);
			Vector2 centre = _camera.Position;
			if (ArgComparaison.Length > 1 && ArgComparaison[1] == "plante") centre = ViserGrandePlante(centre);
			bool carpo = ArgComparaison.Length > 1 && ArgComparaison[1] == "carpo";
			if (carpo) PoserCarpophores(ScreenToWorld(centre));
			bool splatsAuDepart = PlantRenderer.SplatsActifs;
			GD.Print($"[Comparaison] « {CaptureComparaison} » : 1ʳᵉ passe splats {(splatsAuDepart ? "ON" : "OFF")}.");
			var premiere = await PasseComparaison(centre);
			BasculerSplatsSansIcones();
			// BasculerTapis → RebuildWorld RECRÉE la couche des carpophores : on les repose.
			if (carpo) PoserCarpophores(ScreenToWorld(centre));
			var seconde = await PasseComparaison(centre);
			var (ancien, splats) = splatsAuDepart ? (seconde, premiere) : (premiere, seconde);
			string dossier = CaptureComparaisonDir ?? ProjectSettings.GlobalizePath("user://");
			for (int i = 0; i < PaliersComparaison.Length; i++)
			{
				string z = PaliersComparaison[i].ToString(System.Globalization.CultureInfo.InvariantCulture);
				var bandeau = await TexteBandeau($"ancien   |   splats   ·   ×{z}   ·   {CaptureComparaison}");
				string png = $"{dossier}/{CaptureComparaison}_x{z}.png";
				var err = Composer(ancien[i], splats[i], bandeau).SavePng(png);
				GD.Print($"[Comparaison] ×{z} → {png} ({err}) · paire identique : {MemesPixels(ancien[i], splats[i])}");
			}
			GetTree().Quit();
		}

		// La plante à l'emprise la plus grande près du point visé : un arbre plutôt
		// qu'un semis (le centre de la boîte peut tomber entre deux charpentières,
		// cf. AfficherPalier → on garde l'axe du collet).
		private Vector2 ViserGrandePlante(Vector2 centre)
		{
			Vector2 w = ScreenToWorld(centre);
			PlantRenderer best = null;
			float bestAire = -1f;
			foreach (var p in _plantNodes.Values)
			{
				float dx = (float)p.GetMeta(LectureSnap.Meta("wx")).AsDouble() - w.X;
				float dy = (float)p.GetMeta(LectureSnap.Meta("wy")).AsDouble() - w.Y;
				float aire = p.EmpriseCanvas.Area;
				if (dx * dx + dy * dy <= ComparaisonRayonCm * ComparaisonRayonCm && aire > bestAire)
				{ bestAire = aire; best = p; }
			}
			if (best == null) return centre;
			GD.Print($"[Comparaison] cadrage sur {best.GetMeta(LectureSnap.Meta("nom"), "?").AsString()}.");
			return new Vector2(best.Position.X, best.EmpriseCanvas.GetCenter().Y);
		}

		// Vue seule, jamais le moteur (le journal le dit) : 4 espèces de rôles variés sur
		// les plots voisins du point visé, dans la tuile qui le contient.
		private static readonly string[] CarpoComparaison = { "pleurote", "coprin", "cepe", "amanite_tue_mouches" };

		private void PoserCarpophores(Vector2 w)
		{
			if (_carpophoreLayer == null || _origins == null
				|| !FindPlot(w, out string tuile, out int r0, out int c0)) return;   // ActionPicking.cs
			var liste = new Godot.Collections.Array();
			for (int i = 0; i < CarpoComparaison.Length; i++)   // 4 coins autour du plot visé
				liste.Add(new Godot.Collections.Array
					{ r0 - 1 + i / 2 * 2, c0 - 1 + i % 2 * 2, 0.5, 0.5, 0.8, "b", CarpoComparaison[i], 0 });
			_carpophoreLayer.SetCarpophores(new Godot.Collections.Dictionary { [tuile] = liste },
											_origins, fade: false);
			GD.Print($"[Comparaison] {CarpoComparaison.Length} carpophores synthétiques sur {tuile} autour de ({r0},{c0}).");
		}

		// Même quadruplet que Maj+F11 (WorldView.Controls.cs), icônes exclues.
		private void BasculerSplatsSansIcones()
		{
			PlantRenderer.BasculerSplats();
			DecorLayer.BasculerSplats();
			BasculerTapis();
		}

		// Une capture par palier, dans l'état courant de l'interrupteur.
		private async System.Threading.Tasks.Task<List<Image>> PasseComparaison(Vector2 centre)
		{
			var images = new List<Image>();
			foreach (float z in PaliersComparaison)
			{
				PoserCamera(System.Array.IndexOf(ZoomSteps, z), centre);   // WorldView.Planche.cs
				ulong t0 = Time.GetTicksMsec();
				int repos = 0;
				while (repos < ComparaisonReposImages && Time.GetTicksMsec() - t0 < ComparaisonMaxSec * 1000f)
				{
					await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
					repos = BakeQueue.AuRepos ? repos + 1 : 0;
				}
				if (repos < ComparaisonReposImages)
					GD.PushWarning($"[Comparaison] ×{z} : cuisson inachevée après {ComparaisonMaxSec} s.");
				await ToSignal(GetTree().CreateTimer(ComparaisonMargeSec), SceneTreeTimer.SignalName.Timeout);
				await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
				images.Add(_worldVp.GetTexture().GetImage());
				GD.Print($"[Comparaison] ×{z} splats {(PlantRenderer.SplatsActifs ? "ON" : "OFF")} : "
					+ $"{(Time.GetTicksMsec() - t0) / 1000.0:F1} s.");
			}
			return images;
		}

		// Bandeau + ancien (gauche) | splats (droite), chaque moitié recadrée au centre.
		private static Image Composer(Image ancien, Image splats, Image bandeau)
		{
			int h = ancien.GetHeight();
			var planche = Image.CreateEmpty(2 * DemiLargeur + Separation, Bandeau + h, false, Image.Format.Rgba8);
			planche.Fill(Colors.Black);
			planche.BlitRect(bandeau, new Rect2I(0, 0, bandeau.GetWidth(), Bandeau), Vector2I.Zero);
			foreach (var (img, x) in new[] { (ancien, 0), (splats, DemiLargeur + Separation) })
			{
				img.Convert(Image.Format.Rgba8);
				int x0 = (img.GetWidth() - DemiLargeur) / 2;
				planche.BlitRect(img, new Rect2I(x0, 0, DemiLargeur, h), new Vector2I(x, Bandeau));
			}
			return planche;
		}

		// Vrai si la bascule n'a rien changé à l'image (diagnostic du kickoff).
		private static bool MemesPixels(Image a, Image b) =>
			a.GetSize() == b.GetSize() && System.Linq.Enumerable.SequenceEqual(a.GetData(), b.GetData());

		private SubViewport _bandeauVp;
		private Label _bandeauLabel;

		// Texte rendu par un Label dans un SubViewport hors écran (police du thème).
		private async System.Threading.Tasks.Task<Image> TexteBandeau(string texte)
		{
			if (_bandeauVp == null)
			{
				_bandeauVp = new SubViewport { Size = new Vector2I(2 * DemiLargeur + Separation, Bandeau),
											   RenderTargetUpdateMode = SubViewport.UpdateMode.Always };
				_bandeauLabel = new Label { Position = new Vector2(12f, 2f) };
				_bandeauLabel.AddThemeFontSizeOverride("font_size", 20);
				_bandeauLabel.AddThemeColorOverride("font_color", new Color(1f, 0.95f, 0.7f));
				_bandeauVp.AddChild(new ColorRect { Color = Colors.Black, Size = _bandeauVp.Size });
				_bandeauVp.AddChild(_bandeauLabel);
				AddChild(_bandeauVp);
			}
			_bandeauLabel.Text = texte;
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = _bandeauVp.GetTexture().GetImage();
			img.Convert(Image.Format.Rgba8);
			return img;
		}
	}
}
