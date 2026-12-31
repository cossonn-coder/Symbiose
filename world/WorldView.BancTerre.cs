// SYMBIOSE — WorldView.BancTerre.cs (partial de WorldView, PETITS CORRECTIFS ⑥)
// BANC DU TROU ET DU TAS VISIBLES, et du JEUNE ARBRE : les « yeux » de l'agent sur la VM, pas un livrable
// joueur. Lancé par `tools/capture_vm.sh -b full --terre` ; inactif sans l'argument. Rien en main.
//  1. au VRAI pont : un trou et son tas à ×1, ×4, ×8, ×16 ;
//  2. forgé côté vue : le même trou à moitié comblé, en eau, puis trois trous d'affilée et un tas de
//     40 cm, aux 4 vues ;
//  3. au VRAI pont : une berge de la mare creusée, puis les semaines passent jusqu'à ce que le trou
//     d'argile tienne de l'eau et que la mare ait gagné la berge ;
//  4. au VRAI pont : un jeune arbre commandé, reçu, puis repiqué par deux vrais clics.
// Verdicts `[BancTerre]` (ÉCHEC → code de sortie 1), images DOSSIER/terre_*.png.

using System.Linq;
using System.Threading.Tasks;
using Godot;
using GArray = Godot.Collections.Array;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureTerre = ArgCapture("terre");
		private const string TuileArgile = "E", ArbreBanc = "pommier";
		private static readonly (int R, int C) BergeOuest = (8, 3);   // bord de la mare d'ouverture, tuile NE

		private async void LancerBancTerre()
		{
			if (CaptureTerre == null) return;
			try
			{
				await AttenteTrou(5.0);
				await PipeLibre();
				var trou = await TrouReel();
				await TerreForgee(trou);
				await SemainesReelles(trou);
				await JeuneArbreReel();
			}
			catch (System.Exception e) { GD.Print($"[BancTerre] ÉCHEC : {e}"); }
			GD.Print($"[BancTerre] FIN → {CaptureTerre}");
			GetTree().Quit();
		}

		private static void VerdictTerre(string quoi, bool ok) => GD.Print($"[BancTerre] {quoi} : {(ok ? "ok" : "ÉCHEC")}");

		private async Task ClicheTerre(string nom, Vector2 monde, params float[] paliers)
		{
			foreach (float z in paliers)
			{
				PoserCamera(System.Array.IndexOf(ZoomSteps, z), PointDessine(monde));
				await AttenteTrou(4.0);   // les plantes du palier se cuisent
				await Photo($"{nom}_x{z}");
			}
		}

		private async Task Photo(string nom)
		{
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng($"{CaptureTerre}/terre_{nom}.png");
		}

		private Vector2 Milieu(string tuile, int r, int c) => _origins[tuile] + new Vector2(c + 0.5f, r + 0.5f) * PlotCm;

		private void Creuser(string tuile, int r, int c)
		{
			_bridge.SaisirOutil("beche");
			ApplySnapshot(_bridge.Action("creuser", new GDict { ["tile"] = tuile, ["r"] = r, ["c"] = c })["snapshot"].AsGodotDictionary(), fade: false);
			ReponseOutilDepuisPanneau(_bridge.RangerOutil("beche"));
			DesarmerGeste();
		}

		private static GArray Entree(GDict snap, string bloc, string tuile, int r, int c)
		{
			if (!snap.ContainsKey(bloc) || !snap[bloc].AsGodotDictionary().TryGetValue(tuile, out var liste)) return null;
			return liste.AsGodotArray().Select(v => v.AsGodotArray()).FirstOrDefault(e => e[0].AsInt32() == r && e[1].AsInt32() == c);
		}

		private async Task<(int R, int C)> TrouReel()
		{
			var (r, c) = ParcelleDegagee(TuileArgile);
			await ClicheTerre("0_avant", Milieu(TuileArgile, r, c), 8f);
			Creuser(TuileArgile, r, c);
			var trou = Entree(_lastSnap, "trous", TuileArgile, r, c);
			VerdictTerre($"trou {TuileArgile} ({r},{c}) : {Json.Stringify(trou)}, tas {Json.Stringify(_lastSnap["tas_de_terre"])}", trou != null);
			await ClicheTerre("1_trou_frais", Milieu(TuileArgile, r, c), 1f, 4f, 8f, 16f);
			return (r, c);
		}

		private async Task SemainesReelles((int R, int C) t)
		{
			var (r, c) = t;
			Creuser("NE", BergeOuest.R, BergeOuest.C);
			await ClicheTerre("2_berge_creusee", Milieu("NE", BergeOuest.R, BergeOuest.C), 8f);

			bool eau = false, mare = false;
			for (int s = 1; s <= 40 && !(eau && mare); s++)
			{
				ApplySnapshot(_bridge.StepWeek(), fade: false);
				if (!mare && Entree(_lastSnap, "trous", "NE", BergeOuest.R, BergeOuest.C) is { } b && b[5].AsBool())
				{
					mare = true;
					GD.Print($"[BancTerre] berge gagnée par la mare après {s} semaines.");
					await ClicheTerre("3_mare_agrandie", Milieu("NE", BergeOuest.R, BergeOuest.C), 4f, 8f);
				}
				if (!eau && Entree(_lastSnap, "eau_surface", TuileArgile, r, c) is { } lame)
				{
					eau = true;
					GD.Print($"[BancTerre] le trou tient de l'eau après {s} semaines : {Json.Stringify(lame)}, {Json.Stringify(Entree(_lastSnap, "trous", TuileArgile, r, c))}");
					await ClicheTerre("4_trou_en_eau", Milieu(TuileArgile, r, c), 4f, 8f, 16f);
				}
			}
			VerdictTerre("le trou d'argile s'est rempli", eau);
			VerdictTerre("la mare a pris la berge creusée", mare);
		}

		private async Task TerreForgee((int R, int C) t)
		{
			GDict vrai = _lastSnap;
			// Hauteurs posées à la main, comme le moteur les ferait : 20 cm de sol, moins le trou, plus le tas.
			GDict Forge(params (int DR, int DC, float Cm, float Lame)[] terres)
			{
				var s = vrai.Duplicate();
				var alt = s["altitude"].AsGodotDictionary().Duplicate(true);
				GArray trous = new(), tas = new(), eaux = new();
				foreach (var (dr, dc, cm, lame) in terres)
				{
					int r = t.R + dr, c = t.C - dc;
					alt[TuileArgile].AsGodotArray()[r].AsGodotArray()[c] = 20f + cm;
					if (cm < 0f) trous.Add(new GArray { r, c, -cm, r, c, false }); else tas.Add(new GArray { r, c, cm });
					if (lame > 0f) eaux.Add(new GArray { r, c, lame });
				}
				s["altitude"] = alt;
				s["trous"] = new GDict { [TuileArgile] = trous };
				s["tas_de_terre"] = new GDict { [TuileArgile] = tas };
				s["eau_surface"] = new GDict { [TuileArgile] = eaux };
				return s;
			}
			ApplySnapshot(Forge((0, 0, -7f, 0f), (0, 1, 7f, 0f)), fade: false);
			await ClicheTerre("5_moitie_comble", Milieu(TuileArgile, t.R, t.C), 4f, 8f, 16f);
			ApplySnapshot(Forge((0, 0, -15f, 0.3f), (0, 1, 15f, 0f), (0, 2, -15f, 1.5f), (0, 3, 15f, 0f)), fade: false);
			await ClicheTerre("6_un_peu_et_beaucoup_d_eau", Milieu(TuileArgile, t.R, t.C - 1), 8f);
			var vues = Forge((0, 0, -15f, 0f), (0, 1, -20f, 0f), (-1, 1, -15f, 0f), (0, 3, 40f, 0f), (-1, 0, 15f, 0f));
			// Un plein tapis de feuilles dans deux des trous et sur la terre plate d'à côté : au fond, parois nues.
			GArray Feuilles(int r, int c) => new() { r, c, "feuille", 0.2f, 2f, 0f, 0f, 0f, 0.2f };
			vues["litiere"] = new GDict { [TuileArgile] = new GArray { Feuilles(t.R, t.C), Feuilles(t.R, t.C - 1), Feuilles(t.R, t.C - 2) } };
			ApplySnapshot(vues, fade: false);
			for (int o = 0; o < 4; o++)
			{
				while (_orientation != o) RotateView(+1);
				await ClicheTerre($"7_vue{o}", Milieu(TuileArgile, t.R, t.C - 1), 8f);
			}
			while (_orientation != 0) RotateView(+1);
			ApplySnapshot(vrai, fade: false);
		}

		private async Task JeuneArbreReel()
		{
			int avant = _containers.Count;
			OuvrirConsultation("Magazine");
			await Images(5);
			foreach (Node n in _consultation.FindChildren("*", "", true, false))
				if (n is MagazinePanel mag) mag.ScrollVertical = 100000;   // la rubrique est en bas
			await Images(5);
			await Photo("8_magazine");
			_consultation.Fermer();
			_bridge.CommanderObjet(ArbreBanc);
			ApplySnapshot(_bridge.StepWeek(), fade: false);
			ReponseOutilDepuisPanneau(_bridge.PrendreColis());
			var pot = _containers.Find(k => k.Id.StartsWith("jeune_"));
			VerdictTerre($"l'arbre est livré en pot (« {_lastActionMsg} »)", _containers.Count == avant + 1 && pot.Plants?.Count == 1);
			await ClicheTerre("8_arbre_en_pot", new Vector2(pot.XCm, pot.YCm), 4f, 8f, 16f);
			var (r, c) = ParcelleDegagee("SE");
			SelectGeste(IndexDuVerbe("repiquer"));
			TryAction(pot.Node.Position, false);
			TryAction(PointDessine(Milieu("SE", r, c)), false);
			while (_pendingAction != null || _queuedIntent != null) await Images(1);
			bool plante = _plantNodes.Values.Any(n => new Vector2(n.GetMeta("wx").AsSingle(), n.GetMeta("wy").AsSingle()).DistanceTo(Milieu("SE", r, c)) < 1f);
			VerdictTerre($"repiqué en SE ({r},{c}) (« {_lastActionMsg} »)", plante && _containers.Find(k => k.Index == pot.Index).Plants?.Count == 0);
			DesarmerGeste();
			await ClicheTerre("9_arbre_en_terre", Milieu("SE", r, c), 4f, 8f);
		}
	}
}
