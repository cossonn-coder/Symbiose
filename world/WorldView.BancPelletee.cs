// SYMBIOSE — WorldView.BancPelletee.cs (partial de WorldView, PETITS CORRECTIFS ④ c)
// Fin du BANC DU TROU (`tools/capture_vm.sh --trou`) : les deux clics qui déplacent un tas, sur le
// premier tas du jardin. Survoler, prendre, lâcher, reprendre, viser ailleurs, verser, puis reboucher
// le trou avec la même terre. Verdicts `[BancTrou]`, images `trou_pelletee_*.png`.

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task BancPelletee()
		{
			if (!_lastSnap.ContainsKey("tas_de_terre")) { Verdict("un tas au jardin", false); return; }
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));
			SelectGeste(IndexDuVerbe("creuser"));
			var (tuile, tas) = PremierTas();
			var trou = _lastSnap["trous"].AsGodotDictionary()[tuile].AsGodotArray()[0].AsGodotArray();
			(int R, int C) creux = (trou[0].AsInt32(), trou[1].AsInt32()), loin = LibreLoinDe(tuile, tas);
			string relief = Relief();

			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), Ecran(tas));
			await Images(2);   // la souris se place avec la caméra posée
			await Viser(tas);
			Verdict($"tas {tuile} {tas} : le survol l'annonce (« {_actionLabel.Text} »)", _tasVise && _actionLabel.Text.Contains("prendre une pelletée"));
			await ClicheTrou("pelletee_0_survol");
			TryAction(Ecran(tas), false);
			Verdict($"1er clic : terre en main, rien n'est parti (« {_lastActionMsg} »)", VerbeEnMain() == "porter_terre" && _pendingAction == null);
			LacherObjetEnMain();
			Verdict("lâchée : rien n'a bougé", VerbeEnMain() == null && Relief() == relief && TasEn(tuile, tas.R, tas.C));
			await Viser(loin);
			Verdict("sur une terre sans tas, le survol n'annonce rien", !_tasVise && !_actionLabel.Text.Contains("pelletée"));

			TryAction(Ecran(tas), false);
			TryAction(Ecran(tas), false);
			Verdict($"reversée au même endroit : refusée, toujours en main (« {_lastActionMsg} »)", _grabbedTas != null && _pendingAction == null);
			await Viser(loin);
			await ClicheTrou("pelletee_1_en_main");
			TryAction(Ecran(loin), false);
			await Reponse();
			Verdict($"2e clic : versée en {loin} (« {_lastActionMsg} »)", _grabbedTas == null && TasEn(tuile, loin.R, loin.C) && Relief() != relief);
			await AttenteTrou(3.0);
			await ClicheTrou("pelletee_2_versee");

			// La même terre retourne dans son trou : il se referme.
			await Viser(loin);
			TryAction(Ecran(loin), false);
			await Viser(creux);
			TryAction(Ecran(creux), false);
			await Reponse();
			Verdict($"versée dans le trou {creux} (« {_lastActionMsg} »)", _lastActionMsg.Contains("trou") && !TasEn(tuile, loin.R, loin.C));
			await AttenteTrou(3.0);
			await ClicheTrou("pelletee_3_rebouche");

			Vector2 Ecran((int R, int C) p) => PointDessine(_origins[tuile] + new Vector2(p.C + 0.5f, p.R + 0.5f) * PlotCm);
			string Relief() => Json.Stringify(_lastSnap["altitude"]);
			async Task Viser((int R, int C) p)
			{
				Input.WarpMouse(CanvasVersSouris(Ecran(p)));
				ResemerSouris();
				await AttenteTrou(0.5);
			}
			async Task Reponse() { while (_pendingAction != null || _queuedIntent != null) await Images(1); }
		}

		private (string, (int R, int C)) PremierTas()
		{
			foreach (var (tuile, liste) in _lastSnap["tas_de_terre"].AsGodotDictionary())
			{
				var t = liste.AsGodotArray()[0].AsGodotArray();
				return (tuile.AsString(), (t[0].AsInt32(), t[1].AsInt32()));
			}
			return (null, (0, 0));
		}

		// Une parcelle de la tuile à trois pas ou plus du tas, ni tas elle-même, ni couverte par une plus haute.
		private (int R, int C) LibreLoinDe(string tuile, (int R, int C) tas)
		{
			GeometrieTuile(tuile, out Vector2 o, out int rows, out int cols);
			for (int r = 1; r < rows - 1; r++)
				for (int c = 1; c < cols - 1; c++)
					if (System.Math.Abs(r - tas.R) + System.Math.Abs(c - tas.C) >= 3 && !TasEn(tuile, r, c)
						&& FindPlot(PointSol(PointDessine(o + new Vector2(c + 0.5f, r + 0.5f) * PlotCm)), out string t, out int vr, out int vc)
						&& (t, vr, vc) == (tuile, r, c)) return (r, c);
			return tas;
		}
	}
}
