// SYMBIOSE — CoverLayer.Splats.cs (partial, sprint STRUCTURES & MAISON EN SPLATS ④, S1)
// Les couvertures posées en MATÉRIAUX PAVÉS (cuits au ② par cuire_tapis.js) : le VOILE (drap à
// plis lâches) sur les plots `couvert_pose`, le FILET (maille de 4 cm, jours vides) sur les plots
// `ombre_pose`. Le moteur ne distingue pas voile et cloche (une dose seule) → une image « voile ».
// La donnée et les règles restent celles de CoverLayer.cs (dose → opacité, palier MinZoom, cadre
// commun) ; seule l'image change :
//  • chaque plot = son losange, pavé en UV CONTINUS (StructuresSplats.Paver : le motif enjambe les
//    plots sans couture, le shader replie le texel) ;
//  • opacité ∝ dose PAR LE SOMMET : objets_sol.gdshader sort `v_mod.a` (alpha du sommet) et ne lit
//    le A du texel que comme « posé / vide » → l'alpha global d'un plot ne casse pas les jours du
//    filet (vérifié au shader, ④) ;
//  • un envoi par matériau (voile, filet), dans l'ordre d'avant (voiles puis ombrières).
// Planche absente ou Maj+F11 → l'ancien dessin (aplats translucides), entier.
//
// Déterministe, purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class CoverLayer
	{
		// Opacité à pleine dose (la loi d'avant : × (0,5 + 0,5 dose)) — calibrage post-F5.
		private const float AlphaVoile = 0.55f, AlphaFilet = 0.85f;
		private readonly LotTriangles _lotVoile = new(), _lotFilet = new();
		private int _signature = int.MinValue;

		/// <summary>La vue des pièces a changé (interrupteur, LUT, palier) → redessin.</summary>
		private bool SplatsChanges()
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return false;
			_signature = s;
			return true;
		}

		/// <summary>Dessin pavé ; false = repli (ancien dessin, matériau coupé).</summary>
		private bool DessinerSplats()
		{
			var jv = StructuresSplats.Pave("voile", out Vector2 ov);
			var jf = StructuresSplats.Pave("filet", out Vector2 of);
			if (jv == null || jf == null) { Material = null; return false; }
			Material = PiecesSol.Materiau;
			_lotVoile.Vider();
			_lotFilet.Vider();
			Rect2 vis = MargeVue.CadreCouche(CullMarginPx);
			float pc = WorldView.PlotCm;
			Color voile = new(VeilFill.R, VeilFill.G, VeilFill.B), filet = new(ShadeNet.R, ShadeNet.G, ShadeNet.B);
			foreach (var p in _patches)
			{
				var quad = new[] { WorldView.WorldToScreen(p.X0, p.Y0), WorldView.WorldToScreen(p.X0 + pc, p.Y0),
					WorldView.WorldToScreen(p.X0 + pc, p.Y0 + pc), WorldView.WorldToScreen(p.X0, p.Y0 + pc) };
				if (!vis.HasPoint((quad[0] + quad[2]) * 0.5f)) continue;
				float a = 0.5f + 0.5f * p.Dose;
				if (p.Shade) StructuresSplats.Paver(_lotFilet, quad, Vector2.Zero, jf.Tex, jf.Palier, of, StructuresSplats.Code(filet, AlphaFilet * a));
				else StructuresSplats.Paver(_lotVoile, quad, Vector2.Zero, jv.Tex, jv.Palier, ov, StructuresSplats.Code(voile, AlphaVoile * a));
			}
			_lotVoile.Dessiner(this, jv.Tex);
			_lotFilet.Dessiner(this, jf.Tex);
			return true;
		}
	}
}
