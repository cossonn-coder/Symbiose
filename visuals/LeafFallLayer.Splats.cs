// SYMBIOSE — LeafFallLayer.Splats.cs (partial, sprint SOL & MÉTÉO EN SPLATS ⑥, conception §3.4)
// Les feuilles EN CHUTE en PIÈCES SPLAT : la même feuille cuite que la litière au sol
// (⑤, LeafLitterLayer.Splats.cs : `feuille_ovale` classe 9 cm, MÊME jeu « litiere_feuilles »
// → aucun atlas de plus), dans les tons d'automne de l'espèce (`Tons`, n° de palette dans le
// sommet). Trajectoire, nombre, fondu : inchangés (LeafFallLayer.cs). Le RETOURNEMENT de la
// feuille (deux triangles dont la largeur suivait l'oscillation) devient une ROTATION : le
// lacet cuit suit l'angle d'oscillation. Taille réelle à tous les paliers, comme la feuille
// posée (une feuille n'est pas de la météo : pas de plafond ×8) ; lisible dès ×1.
// Interrupteur Maj+F11 ou pièce absente → grain / deux triangles d'avant.
//
// Déterministe (hash de l'émetteur), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class LeafFallLayer
	{
		private const string RecetteFeuille = LeafLitterLayer.RecetteFeuille;
		private PiecesSol.Jeu _jeu;   // jeu de l'image ; null = ancien dessin

		// À l'ouverture de _Draw : le jeu du palier (null = ancien dessin) et le matériau qui va avec.
		private void PreparerPieces(float z)
		{
			PiecesSol.Tic();
			_jeu = PiecesSol.JeuDe("litiere_feuilles", LeafLitterLayer.RecettesFeuilles, z);
			if (_jeu != null && !_jeu.A(RecetteFeuille)) _jeu = null;
			Material = _jeu != null ? PiecesSol.Materiau : null;
		}

		// Une feuille en l'air : pièce tournée au lacet de son oscillation, ou false (ancien dessin).
		private bool PoserFeuille(Vector2 p, float osc, Color col, uint hc)
		{
			if (_jeu == null) return false;
			float angle = 0.6f * Mathf.Sin(osc) + osc * 0.15f;
			var cle = new PiecesSol.Cle(RecetteFeuille, 100, 0, PiecesSol.Lacet(_jeu, RecetteFeuille, angle),
				PiecesSol.Variante(_jeu, RecetteFeuille, hc >> 3));
			PiecesSol.Poser(_lot, _jeu, cle, p,
				PiecesSol.Code(PaletteIndexee.Palette(new Color(col.R, col.G, col.B)), col.A));
			return true;
		}
	}
}
