// SYMBIOSE — DeadWoodLayer.Splats.cs (partial, sprint SOL & MÉTÉO EN SPLATS ⑤)
// Le bois mort en PIÈCES SPLAT (tools/splat/recettes/sol.js). La couche garde sa logique :
// la GROSSEUR choisit la pièce (brindilles < 1 cm, branche 1-10 cm, souche ≥ 10 cm), la
// MASSE sa taille (classe de taille la plus proche de la longueur de l'ancien dessin), l'ÂGE
// le stade — qui n'est qu'une PALETTE (fraîche → grise → moussue), plus la couche `mousse`
// posée dès le stade moussu ; au stade miettes, la pièce `sol_fragments` (tronçons épars).
// Orientation et jitter : le même hash du plot. L'ombre portée d'1 px de l'ancien dessin
// n'a plus lieu d'être : la pièce cuite porte son propre modelé (occlusion, revers).
// Pièce absente → ancien dessin de CETTE pièce de bois. Atlas, matériau : PiecesSol.cs.
//
// Déterministe (hash du plot, fichiers versionnés), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class DeadWoodLayer
	{
		private const string RBrindille = "sol_brindille", RBranche = "sol_branche",
			RSouche = "sol_souche", RFragments = "sol_fragments";
		private static readonly string[] RecettesBois = { RBrindille, RBranche, RSouche, RFragments };
		private const float StadeMousse = 1.6f, StadeMiettes = 2.5f;
		private int _versionSplats = -1;

		/// <summary>Jeu du palier (null = ancien dessin) ; règle matériau et encodeur du lot.</summary>
		private PiecesSol.Jeu JeuSplats()
		{
			var jeu = PiecesSol.JeuDe("bois_mort", RecettesBois, WorldView.ZoomDensite);
			Material = jeu != null ? PiecesSol.Materiau : null;
			_lot.Encodeur = jeu != null ? PiecesSol.EncoderAplat : null;
			return jeu;
		}

		/// <summary>La pièce de bois `p` en splats ; false = pas de pièce à ce palier.</summary>
		private bool PoserBois(PiecesSol.Jeu jeu, Piece p, Vector2 centre)
		{
			if (jeu == null) return false;
			bool miettes = p.Stade >= StadeMiettes;
			if (p.Diam >= DiamSouche)
				return miettes ? Poser(jeu, RFragments, Mathf.Min(p.Diam, DiamDessinMax) * 1.4f, p, centre, p.Ang)
					: Poser(jeu, RSouche, Mathf.Min(p.Diam, DiamDessinMax), p, centre, p.Ang);
			if (p.Diam >= DiamBranche)
			{
				float lon = 20f + 25f * p.Sat;   // même longueur que Branche()
				return Poser(jeu, miettes ? RFragments : RBranche, lon, p, centre, p.Ang);
			}
			if (miettes) return Poser(jeu, RFragments, 10f, p, centre, p.Ang);
			// Brindilles : mêmes tirages que Brindilles() (nombre ∝ masse, angle, décalage).
			int n = 2 + Mathf.RoundToInt(3f * p.Sat);
			for (int i = 0; i < n; i++)
			{
				uint hi = p.Hash * 2654435761u + (uint)(i * 40503);
				float ang = p.Ang + (hi & 0xff) / 255f * Mathf.Pi;
				Vector2 off = Dir(ang + 1.3f, 6f * ((hi >> 16 & 0xff) / 255f));
				if (!Poser(jeu, RBrindille, 12f, p, centre + off, ang, hi >> 8)) return i > 0;
			}
			return true;
		}

		// Toutes les couches d'une pièce : bois (palette du stade), cœur clair d'une souche,
		// mousse dès le stade moussu. `tailleCm` choisit la classe de taille.
		private bool Poser(PiecesSol.Jeu jeu, string rec, float tailleCm, Piece p, Vector2 c, float ang, uint hv = 0)
		{
			if (!jeu.A(rec)) return false;
			int classe = PiecesSol.Classe(jeu, rec, tailleCm);
			int lacet = PiecesSol.Lacet(jeu, rec, ang);
			int v = PiecesSol.Variante(jeu, rec, hv != 0 ? hv : p.Hash >> 24);
			if (!PiecesSol.Poser(_lot, jeu, new PiecesSol.Cle(rec, classe, 0, lacet, v), c,
					PiecesSol.Code(PaletteIndexee.Palette(Teinte(p.Stade))))) return false;
			if (rec == RSouche)
				PiecesSol.Poser(_lot, jeu, new PiecesSol.Cle(rec, classe, PiecesSol.Couche(jeu, rec, "coeur"), lacet, v), c,
					PiecesSol.Code(PaletteIndexee.Palette(Coeur.Lerp(Grise, Mathf.Min(1f, p.Stade)))));
			if (p.Stade >= StadeMousse && rec != RBrindille)
				PiecesSol.Poser(_lot, jeu, new PiecesSol.Cle(rec, classe, PiecesSol.Couche(jeu, rec, "mousse"), lacet, v), c,
					PiecesSol.Code(PaletteIndexee.Palette(Mousse)));
			return true;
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
