// SYMBIOSE — StrawLitterLayer.Splats.cs (partial, sprint SOL & MÉTÉO EN SPLATS ⑤)
// Les tiges couchées en PIÈCES SPLAT : dès ZoomTige, chaque tige du semis (même hash, même
// place, même angle, même ton paille → humus) devient la pièce `sol_tige` (un chaume avec
// son nœud, tools/splat/recettes/sol.js) au lacet de son angle, en palette du ton. Sous
// ZoomTige, le grain reste un grain, mais passe lui aussi par la palette indexée (aplat
// encodé, PiecesSol.EncoderAplat) : un seul lot, un seul envoi. Pièce absente → ancien trait.
// Atlas, matériau, pose : visuals/PiecesSol.cs.
//
// Déterministe (hash du plot, fichiers versionnés), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class StrawLitterLayer
	{
		private const string RecetteTige = "sol_tige";
		private static readonly string[] RecettesTiges = { RecetteTige };
		private int _versionSplats = -1;

		/// <summary>Jeu de pièces du palier (null = ancien dessin) ; règle matériau et encodeur du lot.</summary>
		private PiecesSol.Jeu JeuSplats()
		{
			var jeu = PiecesSol.JeuDe("litiere_tiges", RecettesTiges, WorldView.CurrentZoom);
			Material = jeu != null ? PiecesSol.Materiau : null;
			_lot.Encodeur = jeu != null ? PiecesSol.EncoderAplat : null;
			return jeu;
		}

		/// <summary>Une tige en pièce (angle monde `a`) ; false = pas de pièce, tracer l'ancien trait.</summary>
		private bool PoserTige(PiecesSol.Jeu jeu, Vector2 c, float a, uint h, Color col)
		{
			if (jeu == null || !jeu.A(RecetteTige)) return false;
			var cle = new PiecesSol.Cle(RecetteTige, 100, 0, PiecesSol.Lacet(jeu, RecetteTige, a),
				PiecesSol.Variante(jeu, RecetteTige, h >> 26));
			return PiecesSol.Poser(_lot, jeu, cle, c, PiecesSol.Code(PaletteIndexee.Palette(col)));
		}

		// Interrupteur basculé ou LUT vidée → redessin ; pose le soleil.
		private bool SplatsChanges()
		{
			int v = PiecesSol.Tic();
			if (v == _versionSplats) return false;
			_versionSplats = v;
			return true;
		}
	}
}
