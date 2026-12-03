// SYMBIOSE — PlantRenderer.EcorceBas.cs (partial, sprint SOL & MÉTÉO ⑦ — écorce sous ×4, décision E3)
// L'ÉCORCE CUITE AUX PALIERS BAS (×0,5/×1/×2). Sous ×4, le jardin ne dessine pas le tube : le bois
// est un trait droit par segment (DrawTigesAssemblees, DrawBoisNu), d'une couleur unie. Ici, sur
// chaque trait assez large pour qu'une bande se lise (EcorceMinPx), on pose la bande d'écorce
// cuite AU PALIER COURANT (Ecorces.Trouver : jamais la bande ×4 réduite → pas de sel, E7), par le
// même pinceau que le tube (PeindreEcorceCuite) : marques seules, le ton de base reste transparent.
//
// Géométrie : un ruban de DEUX points calé sur le trait (mêmes extrémités, demi-largeur = moitié
// du trait), donc aucun débord. Longueur d'arc et phase lues sur le morceau de l'axe (BoisAxes) :
// le motif continue d'un segment au suivant du même axe au lieu de repartir à zéro.
// Bande absente à ce palier (non cuite : trop étroite ou sans marque) → le trait uni d'avant.
//
// 📖 Pédagogie : c'est un décalque posé sur un trait déjà peint — même pochoir que pour le tube,
// simplement collé sur une forme plus simple (un rectangle au lieu d'un cylindre lissé).
//
// Interrupteur Maj+F11 / SYMBIOSE_SPLATS=0 : rien n'est posé (le trait d'avant, intact).
// Déterministe (hash), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		private readonly BoisAxes.Morceau _morceauBas = new()
		{
			Points = new Vector3[2], LargeurCm = new float[2], V = new float[2],
		};
		private readonly Vector2[] _ptsBas = new Vector2[2];
		private readonly float[] _demiBas = new float[2];

		/// <summary>Pose l'écorce cuite du palier courant sur le trait du segment `s` (de `a` à `b`,
		/// repère local, largeur `w` px canvas), dans la palette de `col`.</summary>
		private void EcorceSegmentBas(in Segment s, Vector2 a, Vector2 b, float w, Color col, float lig)
		{
			float wi = w * WorldView.ZoomDensite;
			if (!TubeActif || wi < EcorceMinPx || a.IsEqualApprox(b)) return;
			var axes = BoisAxes.De(_structure);
			int i = axes.IndexDe(s);
			if (i < 0) return;
			var src = axes.Morceaux[i];
			var m = _morceauBas;
			m.Axe = src.Axe;
			m.LargeurCm[0] = m.LargeurCm[1] = s.ThicknessCm;
			m.V[0] = src.V[0];
			m.V[1] = src.V[^1];
			_ptsBas[0] = a;
			_ptsBas[1] = b;
			_demiBas[0] = _demiBas[1] = w * 0.5f;
			PeindreEcorceCuite(m, _ptsBas, _demiBas, RubanTexture.Normales(_ptsBas), col, wi, lig);
		}
	}
}
