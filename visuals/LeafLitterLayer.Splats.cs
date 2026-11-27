// SYMBIOSE — LeafLitterLayer.Splats.cs (partial, sprint SOL & MÉTÉO EN SPLATS ⑤)
// Le tapis de feuilles mortes en PIÈCES SPLAT : chaque feuille du semis (même hash, même
// place, même nombre ∝ masse, même ton tiré parmi TonsSemis[stade]) devient la feuille
// `feuille_ovale` du jardin cuite au palier, posée à plat (inclinaison 0), tournée au lacet
// de son angle au sol, en palette « feuille morte » (le stade = la palette, pas la forme).
// L'espèce n'est pas traçable (D50) : forme par défaut, comme l'ancien dessin.
// Le grain des paliers bas et les silhouettes ×16 se taisent : la pièce est lisible de ×1
// (≈ 3,5 px pour 9 cm) à ×32. Patron d'adaptateur : PlantRenderer.KitSplats.cs ; atlas,
// matériau et pose : visuals/PiecesSol.cs. Pièce absente → ancien dessin entier.
//
// Déterministe (hash du plot, fichiers versionnés), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class LeafLitterLayer
	{
		internal const string RecetteFeuille = "feuille_ovale";   // ⑥ : partagée avec LeafFallLayer
		// Classe 100 (9 cm) seule : une feuille de litière, sans charger la planche ×32 de 18 cm.
		internal static readonly string[] RecettesFeuilles = { RecetteFeuille + ":100" };
		private int _versionSplats = -1;

		/// <summary>Tapis en pièces splat (true) ; false = interrupteur coupé ou pièce absente,
		/// la couche reprend son ancien dessin (matériau et encodeur retirés).</summary>
		private bool DessinerSplats(Rect2 vis)
		{
			var jeu = PiecesSol.JeuDe("litiere_feuilles", RecettesFeuilles, WorldView.CurrentZoom);
			bool ok = jeu != null && jeu.A(RecetteFeuille);
			Material = ok ? PiecesSol.Materiau : null;
			if (!ok) return false;
			Vector2 bx = WorldView.WorldToScreenOffset(1f, 0f);
			Vector2 by = WorldView.WorldToScreenOffset(0f, 1f);
			foreach (var p in _patches)
			{
				Vector2 center = WorldView.WorldToScreen(p.Cx, p.Cy);
				if (!vis.HasPoint(center)) continue;
				int semis = Mathf.Max(1, Mathf.RoundToInt(MaxFeuilles * p.Sat));
				for (int i = 0; i < semis; i++)
				{
					// Mêmes tirages que DessinerSemis : la feuille est à la même place.
					uint h = LeafFallLayer.Melange(p.Hash + (uint)i * 0x9e3779b1u);
					float dx = SemisDemiCm * ((h & 0xff) / 127.5f - 1f);
					float dy = SemisDemiCm * ((h >> 8 & 0xff) / 127.5f - 1f);
					Color ton = TonsSemis[p.Stade, (h >> 16) % (uint)TonsFrais.Length];
					float a = (h >> 18 & 0xff) * (Mathf.Tau / 256f);
					var cle = new PiecesSol.Cle(RecetteFeuille, 100, 0, PiecesSol.Lacet(jeu, RecetteFeuille, a),
						PiecesSol.Variante(jeu, RecetteFeuille, h >> 26));
					PiecesSol.Poser(_lot, jeu, cle, center + bx * dx + by * dy,
						PiecesSol.Code(PaletteIndexee.Palette(ton)));
				}
			}
			_lot.Dessiner(this, jeu.Tex);
			return true;
		}

		// Interrupteur basculé ou LUT vidée (n° de palette changés) → redessin ; pose le soleil.
		private bool SplatsChanges()
		{
			int v = PiecesSol.Tic();
			if (v == _versionSplats) return false;
			_versionSplats = v;
			return true;
		}
	}
}
