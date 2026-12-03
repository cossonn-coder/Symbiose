// SYMBIOSE — TracesSolMotifs.Splats.cs (partial, sprint SOL & MÉTÉO EN SPLATS ⑤)
// Les RELIEFS des traces de gestes en PIÈCES SPLAT (tools/splat/recettes/sol.js) : la motte
// retournée (bêcher, rebord d'une cuvette creusée), la crête d'une raie de grelinette, le
// bourrelet et les crampons d'une empreinte de botte. Ce que la trace POSE (voile de terre,
// auréole d'arrosage, semelle sombre, sillon) reste un aplat — encodé dans la palette
// indexée par le lot (PiecesSol.EncoderAplat), donc éclairé et teinté comme le reste.
// TracesSolLayer décide toujours QUOI dessiner ; ce fichier dit seulement si une pièce
// remplace le petit dessin d'avant. `Jeu` est posé par la tuile le temps de son dessin
// (null = interrupteur coupé ou pièce absente → ancien dessin).
//
// Le dé de la trace (graine = hash de la trace) tire aussi le lacet et la variante d'une
// motte : même trace, même image, d'une image et d'une session à l'autre (philo #3).

using Godot;

namespace Symbiose
{
	internal static partial class TracesSolMotifs
	{
		private const string RMotte = "sol_motte", RSillon = "sol_sillon", REmpreinte = "sol_empreinte";
		private static readonly string[] RecettesTraces = { RMotte, RSillon, REmpreinte };

		/// <summary>Jeu de pièces du palier pendant le dessin d'une tuile (null = ancien dessin).</summary>
		internal static PiecesSol.Jeu Jeu;

		/// <summary>Le jeu des traces au palier affiché (null = interrupteur coupé, pièce absente).</summary>
		internal static PiecesSol.Jeu JeuDuPalier() =>
			PiecesSol.JeuDe("traces_sol", RecettesTraces, WorldView.ZoomDensite);

		// Une motte en pièce au point `p` (px canvas) ; false → les deux grains d'avant.
		private static bool Motte(LotTriangles lot, Vector2 p, Color col, float a, ref Des d)
		{
			if (Jeu == null || !Jeu.A(RMotte)) return false;
			float ang = d.Suivant() * Mathf.Tau;
			uint v = (uint)(d.Suivant() * 255f);
			var cle = new PiecesSol.Cle(RMotte, 100, 0, PiecesSol.Lacet(Jeu, RMotte, ang), PiecesSol.Variante(Jeu, RMotte, v));
			return PiecesSol.Poser(lot, Jeu, cle, p, PiecesSol.Code(PaletteIndexee.Palette(col), a));
		}

		// La crête d'une raie de grelinette (le long de l'est MONDE), centrée en `c`.
		private static bool Crete(LotTriangles lot, Vector2 c, float a, int k)
		{
			if (Jeu == null || !Jeu.A(RSillon)) return false;
			var cle = new PiecesSol.Cle(RSillon, 100, 0, PiecesSol.Lacet(Jeu, RSillon, 0f), PiecesSol.Variante(Jeu, RSillon, (uint)(k + 2)));
			return PiecesSol.Poser(lot, Jeu, cle, c, PiecesSol.Code(PaletteIndexee.Palette(Palette16.SolAmeubli), 0.8f * a));
		}

		// Bourrelet + crampons d'une empreinte (semelle vers l'angle MONDE `ang`), centrée en `c`.
		private static bool Empreinte(LotTriangles lot, Vector2 c, float ang, float a)
		{
			if (Jeu == null || !Jeu.A(REmpreinte)) return false;
			var cle = new PiecesSol.Cle(REmpreinte, 100, 0, PiecesSol.Lacet(Jeu, REmpreinte, ang), 0);
			return PiecesSol.Poser(lot, Jeu, cle, c, PiecesSol.Code(PaletteIndexee.Palette(Palette16.SolMotte), 0.8f * a));
		}
	}
}
