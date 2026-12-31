// SYMBIOSE — WorldView.BancClic.cs (partial de WorldView, PETITS CORRECTIFS ⑤)
// BANC DU CLIC SUR TERRE HAUTE : les « yeux » de l'agent sur la VM, pas un livrable joueur. Lancé
// par `tools/capture_vm.sh -b full --clic` ; inactif sans l'argument. Le clic prend-il ce qui est
// DESSINÉ sous la souris ? Compté dans les 4 vues, « avant » (projection au niveau 0) et « après »
// (WorldView.PointSol.cs), sur le relief du jardin puis sur un relief forgé côté vue : tas de
// 60 cm, le plafond du moteur, et trous à 0. Verdicts `[BancClic]` (ÉCHEC → code de sortie 1).
//
// 📖 Pédagogie — le juge ne doit pas être la formule jugée. Ici c'est le MAILLAGE envoyé au GPU :
// le dernier triangle peint qui contient le point dit quelle parcelle on y voit.

using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureClic = ArgCapture("clic");

		private async void LancerBancClic()
		{
			if (CaptureClic == null) return;
			try
			{
				await AttenteTrou(5.0);
				await PipeLibre();
				if (_curseurTemoin == null) PoserTemoinCurseur();
				ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));
				for (int o = 0; o < 4; o++)
				{
					await PasserVue(o);
					CompterClics($"vue {o}, relief du jardin");
					await CliquerTerreHaute(o);
				}
				foreach (string t in new[] { "SE", "E" })   // un pot par le vrai pont
					ApplySnapshot(_bridge.Action("poser_pot", new GDict { ["x_cm"] = _origins[t].X + 125f, ["y_cm"] = _origins[t].Y + 125f },
						new GDict { ["substrat"] = "terreau", ["volume"] = PotVolumeL })["snapshot"].AsGodotDictionary(), fade: false);
				ApplySnapshot(ReliefForge(_lastSnap), fade: false);
				for (int o = 0; o < 4; o++)
				{
					await PasserVue(o);
					foreach (var n in _plantNodes.Values) AppliquerSiEnAttente(n);
					CompterClics($"vue {o}, tas de 60 cm et trous");
					await ClicheClic(o);
					ClicSurPot(o);
				}
				await PasserVue(0);
				await ClicSurChampignon();
			}
			catch (System.Exception e) { GD.Print($"[BancClic] ÉCHEC : {e}"); }
			GD.Print($"[BancClic] FIN → {CaptureClic}");
			GetTree().Quit();
		}

		private void VerdictClic(string quoi, bool ok) => GD.Print($"[BancClic] {quoi} : {(ok ? "ok" : "ÉCHEC")}");

		private async Task PasserVue(int o)
		{
			while (_orientation != o) RotateView(+1);
			await AttenteTrou(1.5);
		}

		// Une parcelle sur sept à 60 cm, une à 0, le reste comme il est.
		private static GDict ReliefForge(GDict snap)
		{
			var s = snap.Duplicate();
			var alt = s["altitude"].AsGodotDictionary().Duplicate(true);
			GDict tas = new(), trous = new();   // les mêmes parcelles sont de vrais tas et de vrais trous
			foreach (var k in alt.Keys)
			{
				Godot.Collections.Array ta = new(), tr = new();
				tas[k] = ta;
				trous[k] = tr;
				var g = alt[k].AsGodotArray();
				for (int r = 0; r < g.Count; r++)
				{
					var ligne = g[r].AsGodotArray();
					for (int c = 0; c < ligne.Count; c++)
						if ((3 * r + 5 * c) % 7 is var m && m < 2)
						{
							ligne[c] = m == 0 ? 60.0 : 0.0;
							if (m == 0) ta.Add(new Godot.Collections.Array { r, c, 60.0 });
							else tr.Add(new Godot.Collections.Array { r, c, 15.0, r, c, false });
						}
				}
			}
			s["altitude"] = alt;
			s["tas_de_terre"] = tas;
			s["trous"] = trous;
			return s;
		}

		// --- Le juge ---------------------------------------------------------------------------

		// Sommets (triangles, dans l'ordre de peinture) d'une tuile, et le rang de parcelle de chacun :
		// 6 sommets par quadrilatère, dans l'ordre de peinture : le dessus et, si le sol est haut, deux
		// flancs ; un tas : ses huit pentes et son dessus ; un trou, en plus : son fond et ses parois.
		private (SolTuile T, Vector2[] S, int[] Rang) MaillagePeint(SolTuile t)
		{
			// Godot rend les sommets d'un maillage 2D en 3D (z = 0).
			var s = t.Noeud.Mesh.SurfaceGetArrays(0)[(int)Mesh.ArrayType.Vertex].AsVector3Array().Select(v => new Vector2(v.X, v.Y)).ToArray();
			var rang = new List<int>();
			foreach (int i in OrdrePeinture(t))
			{
				float remuee = t.Remuee[i];
				var p = t.Plots[i];
				bool Creux(int dr, int dc) => RemueeEn(p.Tile, p.R + dr, p.C + dc, 0f) < 0f;
				int quads = (t.Rises[i] - Mathf.Max(0f, remuee) > 0f ? 2 : 0)
					+ (remuee > 0f ? 9 : 1) + (remuee < 0f ? 1 + (Creux(0, -SensX) ? 0 : 1) + (Creux(-SensY, 0) ? 0 : 1) : 0);
				rang.AddRange(Enumerable.Repeat(i, quads * 6));
			}
			if (rang.Count != s.Length) throw new System.Exception($"maillage {s.Length} sommets, {rang.Count} attendus");
			return (t, s, rang.ToArray());
		}

		private static (string, int, int)? Vue(List<(SolTuile T, Vector2[] S, int[] Rang)> peints, Vector2 p)
		{
			(string, int, int)? vu = null;
			foreach (var (t, s, rang) in peints)
			{
				Vector2 m = (ScreenToWorld(p) - t.Origine) / PlotCm;   // loin de la tuile : inutile de la fouiller
				if (m.X < -2f || m.Y < -2f || m.X > t.Cols + 2f || m.Y > t.Rows + 2f) continue;
				for (int i = s.Length - 3; i >= 0; i -= 3)
				{
					if (!DansTriangle(p, s[i], s[i + 1], s[i + 2])) continue;
					var plot = t.Plots[rang[i]];
					vu = (plot.Tile, plot.R, plot.C);
					break;   // le dernier triangle de la tuile ; la tuile suivante est peinte par-dessus
				}
			}
			return vu;
		}

		// En C# et non par Geometry2D : des millions d'appels, dont presque tous s'arrêtent à l'abscisse.
		private static bool DansTriangle(Vector2 p, Vector2 a, Vector2 b, Vector2 c)
		{
			if ((p.X < a.X && p.X < b.X && p.X < c.X) || (p.X > a.X && p.X > b.X && p.X > c.X)) return false;
			float u = (b - a).Cross(p - a), v = (c - b).Cross(p - b), w = (a - c).Cross(p - c);
			return (b - a).Cross(c - a) != 0f && ((u >= 0f && v >= 0f && w >= 0f) || (u <= 0f && v <= 0f && w <= 0f));
		}

		private (string, int, int)? Prise(Vector2 monde) => FindPlot(monde, out string t, out int r, out int c) ? (t, r, c) : null;

		// --- Les comptes -----------------------------------------------------------------------

		private void CompterClics(string ou)
		{
			var peints = _solTuiles.Select(MaillagePeint).ToList();
			int n = 0, couverts = 0, avant = 0, apres = 0;
			foreach (var t in _solTuiles)
				for (int i = 0; i < t.Plots.Count; i++, n++)
				{
					var p = t.Plots[i];
					Vector2 centre = p.BaseScreen - new Vector2(0f, t.Rises[i]);
					if (Vue(peints, centre) != (p.Tile, p.R, p.C)) { couverts++; continue; }
					if (Prise(ScreenToWorld(centre)) != (p.Tile, p.R, p.C)) avant++;
					if (Prise(PointSol(centre)) != (p.Tile, p.R, p.C)) apres++;
				}
			VerdictClic($"{ou} — centres dessinés, {n} parcelles dont {couverts} couvertes : à côté avant {avant}, après {apres}", apres == 0);

			// Tout le sol, bords et flancs compris, un point tous les 4 px ; hors des tuiles, rien ne change.
			int points = 0, faux0 = 0, faux = 0, dehors = 0;
			for (float x = -TileWPx * 20f + 0.37f; x < TileWPx * 20f; x += 4f)
				for (float y = -20.21f; y < TileHPx * 40f; y += 4f)
				{
					var p = new Vector2(x, y);
					var vu = Vue(peints, p);
					if (vu == null) { if (PointSol(p) != ScreenToWorld(p)) dehors++; continue; }
					points++;
					if (Prise(ScreenToWorld(p)) != vu) faux0++;
					if (Prise(PointSol(p)) != vu) faux++;
				}
			VerdictClic($"{ou} — {points} points du sol : à côté avant {faux0}, après {faux} ; hors tuiles, points changés {dehors}", faux == 0 && dehors == 0);

			int manque0 = 0, manque = 0, hautes = 0;
			foreach (var node in _plantNodes.Values)
			{
				if (FindPlant(node.Position, PickRadiusCm) is not { } p || p.Position.DistanceTo(node.Position) > 0.5f) manque++;
				var m = AncienFindPlant(ScreenToWorld(node.Position));
				if (m == null || m.Position.DistanceTo(node.Position) > 0.5f) manque0++;
				if (ReliefRisePx(node.GetMeta("tile").AsString(), node.GetMeta("lx").AsSingle(), node.GetMeta("ly").AsSingle()) > 11f) hautes++;
			}
			VerdictClic($"{ou} — pieds dessinés, {_plantNodes.Count} plantes dont {hautes} sur un tas : manquées avant {manque0}, après {manque}", manque == 0);
		}

		// La recherche d'avant ⑤ : distance entre le pied au sol et la souris au niveau 0.
		private PlantRenderer AncienFindPlant(Vector2 w) => _plantNodes.Values
			.Select(n => (N: n, D: new Vector2(n.GetMeta("wx").AsSingle(), n.GetMeta("wy").AsSingle()).DistanceTo(w)))
			.Where(x => x.D < PickRadiusCm).OrderBy(x => x.D).Select(x => x.N).FirstOrDefault();

		// --- De vrais clics --------------------------------------------------------------------

		// La parcelle la plus haute que l'ancien clic manquait : losange de survol, puis la bêche.
		private async Task CliquerTerreHaute(int o)
		{
			var peints = _solTuiles.Select(MaillagePeint).ToList();
			var cibles = _solTuiles.SelectMany(t => t.Plots.Select((p, i) => (P: p, H: t.Rises[i], E: p.BaseScreen - new Vector2(0f, t.Rises[i] + 4f))))
				.Where(x => Vue(peints, x.E) == (x.P.Tile, x.P.R, x.P.C) && Prise(ScreenToWorld(x.E)) != (x.P.Tile, x.P.R, x.P.C)
					&& ObjetSous(x.E) == null && !ClicSurMaison(x.E)).OrderByDescending(x => x.H).ToList();
			if (cibles.Count == 0) { VerdictClic($"vue {o}, aucune parcelle à cliquer", false); return; }
			var (plot, _, ecran) = cibles[0];
			SelectGeste(IndexDuVerbe("creuser"));
			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), ecran);
			await Images(2);
			Input.WarpMouse(CanvasVersSouris(ecran));
			ResemerSouris();
			await AttenteTrou(0.5);
			Vector2 centre = plot.BaseScreen - new Vector2(0f, ReliefRiseAtPlot(plot.Tile, plot.R, plot.C));
			VerdictClic($"vue {o}, losange sur la parcelle {plot.Tile} ({plot.R},{plot.C})", _plotHover.Visible && _plotHover.Position.DistanceTo(centre) < 0.1f);
			TryAction(ecran, false);
			while (_pendingAction != null || _queuedIntent != null) await Images(1);
			VerdictClic($"vue {o}, la bêche vise {Json.Stringify(_actionCible)} (« {_lastActionMsg} »)", _actionCible["tile"].AsString() == plot.Tile
				&& _actionCible["r"].AsInt32() == plot.R && _actionCible["c"].AsInt32() == plot.C);
		}

		private void ClicSurPot(int o)
		{
			SelectGeste(IndexDuVerbe("deplacer_pot"));
			foreach (var c in _containers.ToList())
			{
				TryAction(c.Node.Position, false);
				VerdictClic($"vue {o}, le pot {c.Index} se prend où il est dessiné", _grabbedContainer == c.Index);
				LacherObjetEnMain();
			}
			if (_containers.Count == 0) VerdictClic($"vue {o}, aucun pot", false);
		}

		// Un champignon posé côté vue sur un tas : `manger` le désigne là où il est dessiné.
		private async Task ClicSurChampignon()
		{
			var plot = _solTuiles[0].Plots.First(p => (3 * p.R + 5 * p.C) % 7 == 0 && p.R > 0 && p.C > 0);
			_carpophoreLayer.SetCarpophores(new GDict { [plot.Tile] = new Godot.Collections.Array {
				new Godot.Collections.Array { plot.R, plot.C, 0.5, 0.5, 0.8, "b", PlancheEspeces[0], 0 } } }, _origins, fade: false);
			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), plot.BaseScreen);
			await Images(3);
			var pick = _carpophoreLayer.Near(ScreenToWorld(plot.BaseScreen), 100f);
			SelectGeste(IndexDuVerbe("manger"));
			_actionCible = null;
			TryAction(WorldToScreen(pick.Value.Pos.X, pick.Value.Pos.Y), false);
			while (_pendingAction != null || _queuedIntent != null) await Images(1);
			VerdictClic($"le champignon se prend où il est dessiné : {(_actionCible == null ? "rien" : Json.Stringify(_actionCible))}",
				_actionCible != null && _actionCible.ContainsKey("carpophore"));
		}

		// Un tas dégagé et son losange, pour l'œil.
		private async Task ClicheClic(int o)
		{
			string tuile = new[] { "SE", "SO", "NO", "NE" }[o];   // devant la maison dans cette vue
			var (r, c) = ParcelleDegagee(tuile);
			while ((3 * r + 5 * c) % 7 != 0) c = c > 0 ? c - 1 : 6;
			Vector2 w = _origins[tuile] + new Vector2(c + 0.5f, r + 0.5f) * PlotCm;
			_gesteIndex = -1;
			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), PointDessine(w));
			await Images(2);
			Input.WarpMouse(CanvasVersSouris(PointDessine(w) - new Vector2(0f, 6f)));
			ResemerSouris();
			await AttenteTrou(3.0);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng($"{CaptureClic}/clic_tas_vue{o}.png");
		}
	}
}
