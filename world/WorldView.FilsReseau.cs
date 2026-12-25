// SYMBIOSE — WorldView.FilsReseau.cs (partial de WorldView, RÉSEAUX FONGIQUES ⑤, EX-26)
// Le câblage des FILS BLANCS : la réponse du geste `becher` porte `reseau_coupe` (pont 0.6.56),
// la part du réseau de champignons que la bêche vient de trancher. On pose alors les fils
// (visuals/FilsCoupes.cs) sur la parcelle visée. Zéro, refus ou autre geste → rien.
//
// 📖 Pédagogie — la réponse du pont ne redit pas OÙ l'on a bêché : elle répond à une question,
// elle ne la répète pas. La vue garde donc la cible du geste en vol (`_actionCible`, posée par
// LaunchAction). Un seul geste vole à la fois (le tube est maître/esclave) : une case suffit.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private GDict _actionCible;        // cible du dernier geste envoyé
		private FilsCoupes _derniersFils;  // lu par le banc de capture ; se libère seul

		// Appelée après ApplySnapshot : la motte est déjà au sol, les fils passent par-dessus.
		private void MontrerFilsCoupes(GDict res)
		{
			if (!res.ContainsKey("reseau_coupe") || _actionCible == null) return;
			float coupe = (float)res["reseau_coupe"].AsDouble();
			string tuile = _actionCible["tile"].AsString();
			if (coupe <= 0f || !_origins.TryGetValue(tuile, out Vector2 o)) return;
			int r = _actionCible["r"].AsInt32(), c = _actionCible["c"].AsInt32();
			_derniersFils = FilsCoupes.Creer(coupe, o.X + (c + 0.5f) * PlotCm, o.Y + (r + 0.5f) * PlotCm,
				ReliefRiseAtPlot(tuile, r, c), TracesSolMotifs.Hash($"{tuile}|{r}|{c}|fils"));
			_derniersFils.Name = "FilsCoupes";
			// Au ras du sol, comme les chapeaux : au-dessus de la motte et du paillis, sous les plantes.
			_derniersFils.ZIndex = 4;
			AddWorld(_derniersFils);
			GD.Print($"[WorldView] réseau coupé {coupe:F2} en {tuile} ({r},{c}) → {_derniersFils.Nombre} fils.");
		}
	}
}
