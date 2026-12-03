// SYMBIOSE — SupportRenderer.Splats.cs (partial, sprint STRUCTURES & MAISON EN SPLATS ④)
// Tuteur, treillis, pergola et perchoir en PIÈCES SPLAT (atelier : StructuresSplats.cs). La hauteur
// reste celle du MOTEUR (variable) : le fût est un ruban de BOIS SCIÉ coupé à cette hauteur — la
// bande se répète (période 40 cm), jamais étirée (S5). Pièces de tête cuites :
//  • TUTEUR : fût jusqu'à h − tête, puis la tête taillée (pointe 4 pans, ①) ;
//  • PERCHOIR : le tuteur + la traverse cuite en tête (oblique selon l'axe monde nord-sud) ;
//  • TREILLIS : 2 montants en fût, lattes et montants internes en traits (comme le contrôle ②),
//    nœuds liés au fil de fer cuits aux croisements internes ;
//  • PERGOLA : ombre au sol GARDÉE (aplat translucide), 2 poteaux en fût (×1,5 : poteau de 9 cm),
//    poutre en trait clair, 3 chevrons cuits.
// Sous ×1 (bande non cuite), planche absente ou Maj+F11 → l'ancien dessin, entier.
//
// Déterministe, purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class SupportRenderer
	{
		private const string RSupports = "struct_supports", RTete = "struct_tete_tuteur";
		private static readonly string[] RecettesSplats = { RSupports, RTete };
		private const float PoteauPergola = 1.5f;   // largeur du poteau de pergola, en bandes de piquet
		private static readonly Color Fer = new Color("3a3a40");   // fil de fer des nœuds de treillis

		private readonly Passes _passes = new();
		private int _signature = int.MinValue;

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		private Color Teinte(string couche) => couche == "fer" ? Fer : BoisClair;

		/// <summary>Dessin en pièces ; false = repli (ancien dessin, matériau coupé).</summary>
		private bool DessinerSplats()
		{
			var j = StructuresSplats.Jeu("structures_supports", RecettesSplats);
			var bois = StructuresSplats.Bois();
			if (bois == null || !StructuresSplats.Complet(j, RSupports, RTete)) { Material = null; return false; }
			Material = PiecesSol.Materiau;
			Color code = StructuresSplats.Code(BoisClair);
			switch (_kind)
			{
				case "treillis": TreillisSplats(j, bois, code); break;
				case "pergola": PergolaSplats(j, bois, code); break;
				default:
					TuteurSplats(j, bois, code);
					if (_kind == "perchoir")
						StructuresSplats.Poser(_passes.Lot(j.Tex), j, RSupports, "traverse_" + StructuresSplats.Oblique(0f, 1f),
							Up(_heightCm), Teinte);
					break;
			}
			_passes.Dessiner(this);
			return true;
		}

		private void TuteurSplats(PiecesSol.Jeu j, PiecesSol.Jeu bois, Color code)
		{
			float fut = Mathf.Max(0f, _heightCm - StructuresSplats.Dim(RTete, "tete"));
			StructuresSplats.Fut(_passes.Lot(bois.Tex), bois, Vector2.Zero, fut, code);
			StructuresSplats.Poser(_passes.Lot(j.Tex), j, RTete, null, Up(fut), Teinte);
		}

		private void TreillisSplats(PiecesSol.Jeu j, PiecesSol.Jeu bois, Color code)
		{
			Vector2 half = WorldView.WorldToScreenOffset(TreillisHalfCm, 0f), top = Up(_heightCm);
			var lot = _passes.Lot(bois.Tex);
			StructuresSplats.Fut(lot, bois, -half, _heightCm, code);
			StructuresSplats.Fut(lot, bois, half, _heightCm, code);
			for (int i = 1; i <= 5; i++)
			{
				Vector2 lvl = Up(_heightCm * i / 6f);
				lot.Ligne(-half + lvl, half + lvl, BoisClair, 1.3f);
			}
			foreach (float f in new[] { -0.33f, 0.33f }) lot.Ligne(half * f, half * f + top, BoisClair, 1.1f);
			string noeud = "noeud_" + StructuresSplats.Oblique(1f, 0f);
			var lp = _passes.Lot(j.Tex);
			foreach (float f in new[] { -0.33f, 0.33f })
				for (int i = 1; i <= 5; i++)
					StructuresSplats.Poser(lp, j, RSupports, noeud, half * f + Up(_heightCm * i / 6f), Teinte);
		}

		private void PergolaSplats(PiecesSol.Jeu j, PiecesSol.Jeu bois, Color code)
		{
			Vector2 span = WorldView.WorldToScreenOffset(PergolaHalfCm, 0f), top = Up(_heightCm);
			Vector2 depth = WorldView.WorldToScreenOffset(0f, PergolaHalfCm);
			var lot = _passes.Lot(bois.Tex);
			lot.Polygone(new[] { -span - depth, span - depth, span + depth, -span + depth }, new Color(0f, 0f, 0f, 0.18f));
			StructuresSplats.Fut(lot, bois, -span, _heightCm, code, PoteauPergola);
			StructuresSplats.Fut(lot, bois, span, _heightCm, code, PoteauPergola);
			lot.Ligne(-span + top, span + top, BoisClair, 3f);
			string chevron = "chevron_" + StructuresSplats.Oblique(0f, 1f);
			var lp = _passes.Lot(j.Tex);
			for (int i = -1; i <= 1; i++)
				StructuresSplats.Poser(lp, j, RSupports, chevron, span * (i * 0.5f) + top, Teinte);
		}
	}
}
