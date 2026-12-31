// SYMBIOSE — WorldView.PointSol.cs (partial de WorldView, PETITS CORRECTIFS ⑤, D201 k)
// « On clique sur ce qu'on voit » : quel point du jardin est DESSINÉ sous la souris ?
//
// `ScreenToWorld` répond pour un sol plat. Or chaque parcelle est peinte remontée de sa hauteur
// (WorldView.Relief.cs) : sur une terre haute, il désigne la parcelle de derrière. Il ne change pas
// (décor et vent s'en servent), on corrige ici, et la souris donne DEUX points :
//  · `PointSol` (`_sourisSol`) pour ce qui est posé sur la terre : parcelle, point à planter,
//    outil qu'on pose, bord du jardin ;
//  · `ScreenToWorld` (`_sourisMonde`) pour ce qui est dessiné au niveau 0, sans relief : pots, bacs
//    de culture, compost, champignons, bêtes, butineurs, rivière, murs, Atelier.
// Les plantes n'ont besoin d'aucun des deux : on mesure jusqu'à leur pied dessiné (FindPlant).
//
// 📖 Pédagogie — une parcelle haute est, à l'écran, une COLONNE : son losange glissé vers le haut,
// plus le flanc qu'il découvre. Un pixel appartient à la DERNIÈRE colonne peinte qui le couvre ;
// on suit donc l'ordre de peinture du maillage (OrdrePeinture, du fond vers l'avant). Un tas n'est
// pas une colonne mais une butte : à ses coins on voit, et on prend, la parcelle de derrière.

using Godot;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		/// <summary>Point MONDE (cm) de la terre dessinée sous `canvas`, toujours dans la parcelle
		/// qu'on y voit (sur un flanc : son bord avant). Hors des tuiles : `ScreenToWorld`.</summary>
		private Vector2 PointSol(Vector2 canvas)
		{
			const float hw = TileWPx / 2f, hh = TileHPx / 2f;
			Vector2 plat = ScreenToWorld(canvas), vu = plat;
			foreach (var tuile in _solTuiles)
			{
				// Une colonne ne monte pas plus haut que la plus haute de sa tuile : seules les parcelles
				// sous ce petit segment vertical peuvent couvrir le point (une à quatre).
				Vector2 a = (plat - tuile.Origine) / PlotCm;
				Vector2 b = (ScreenToWorld(canvas + new Vector2(0f, tuile.RiseMax)) - tuile.Origine) / PlotCm;
				int r0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.Y, b.Y))), r1 = Mathf.Min(tuile.Rows - 1, Mathf.FloorToInt(Mathf.Max(a.Y, b.Y)));
				int c0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.X, b.X))), c1 = Mathf.Min(tuile.Cols - 1, Mathf.FloorToInt(Mathf.Max(a.X, b.X)));
				int sx = SensX, sy = SensY;   // l'ordre de OrdrePeinture
				for (int r = sy > 0 ? r0 : r1; r >= r0 && r <= r1; r += sy)
					for (int c = sx > 0 ? c0 : c1; c >= c0 && c <= c1; c += sx)
					{
						int i = r * tuile.Cols + c;
						Vector2 e = canvas - tuile.Plots[i].BaseScreen;
						float part = Mathf.Abs(e.X) / hw, demi = hh * (1f - part);   // demi-hauteur du losange à cette abscisse
						if (demi < 0f || e.Y > demi || -e.Y > SommetColonne(tuile.Rises[i], tuile.Remuee[i], part)) continue;
						Vector2 p = ScreenToWorld(canvas + new Vector2(0f, Mathf.Min(tuile.Rises[i], demi - e.Y)));
						// Le bord d'une parcelle est aussi celui de sa voisine : rester 1 mm dedans.
						Vector2 coin = tuile.Origine + new Vector2(c, r) * PlotCm, bord = new(0.1f, 0.1f);
						vu = p.Clamp(coin + bord, coin + new Vector2(PlotCm, PlotCm) - bord);
					}
			}
			return vu;
		}

		/// <summary>L'inverse : où un point MONDE (cm) posé sur la terre est dessiné.</summary>
		private Vector2 PointDessine(Vector2 w) =>
			WorldToScreen(w.X, w.Y) - new Vector2(0f, FindPlot(w, out string t, out int r, out int c) ? ReliefRiseAtPlot(t, r, c) : 0f);

		/// <summary>Où cliquer pour viser le point MONDE `w` d'un plan (testeur, bancs) : un pot ou un
		/// tas y est dessiné au niveau 0, le reste sur la terre.</summary>
		private Vector2 PointACliquer(Vector2 w) =>
			FindNearestContainer(w, 1f) >= 0
			|| _structs.Exists(s => (_origins[s.Tile] + new Vector2(s.C + 0.5f, s.R + 0.5f) * PlotCm).DistanceTo(w) < 1f)
				? WorldToScreen(w.X, w.Y) : PointDessine(w);
	}
}
