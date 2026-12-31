// SYMBIOSE — OutilNode.Terre.cs (partial de OutilNode, PETITS CORRECTIFS ④ d)
// LA TERRE DANS LA CAISSE de la brouette : un tas à quatre pentes, plus haut et plus bombé à mesure
// qu'elle se remplit, de la couleur du mélange (WorldView.TerreBrouette.cs). Peint après la caisse et
// avant son côté vu, qui en cache le bas, comme les outils.
//
// 📖 Pédagogie — la brouette est cuite toujours dans le même sens à l'écran, « \ », quelle que soit la
// vue tournée. La terre suit ce repère-là (long de la caisse, travers, hauteur), pas celui du monde.

using Godot;

namespace Symbiose
{
	public partial class OutilNode
	{
		private const float DemiLongCm = 27f, DemiLargeCm = 20f;   // intérieur de la caisse (outil_formes.js)

		/// <summary>Peint la terre ; rend la hauteur (cm) dont elle soulève ce qu'on pose dessus.</summary>
		private float DessinerTerre(PiecesSol.Jeu j)
		{
			float bord = FondCaisseCm + 2f + 10f * _terre.Part, haut = bord + 2f + 22f * _terre.Part;
			Vector2[] bas = Rectangle(1f, bord), sommet = Rectangle(0.35f, haut);
			Color c = _terre.Couleur;
			// Fond et gauche d'abord, puis les deux pentes vues, puis le dessus.
			foreach (var (i, teinte) in new[] { (0, c), (3, c), (1, c.Darkened(0.12f)), (2, c.Darkened(0.28f)) })
				Face(new[] { bas[i], bas[(i + 1) % 4], sommet[(i + 1) % 4], sommet[i] }, teinte);
			Face(sommet, c.Lightened(0.10f));
			return bord - FondCaisseCm;

			void Face(Vector2[] pts, Color teinte) => StructuresSplats.Surface(_passes, j, pts, Position, "terre_motteuse", teinte);
		}

		// Coins, dans l'ordre : fond (vers la roue), fond (vers les poignées), devant (poignées), devant (roue).
		private static Vector2[] Rectangle(float part, float cm)
		{
			float x = DemiLongCm * part, z = DemiLargeCm * part;
			return new[] { Point(-x, -z, cm), Point(x, -z, cm), Point(x, z, cm), Point(-x, z, cm) };
		}

		// Du repère de la brouette (long vers les poignées, travers vers nous, hauteur ; cm) à l'écran.
		private static Vector2 Point(float x, float z, float cm) =>
			new((x - z) * WorldView.PxPerCmX, (x + z) * WorldView.PxPerCmY - cm * WorldView.PxPerCmZ);
	}
}
