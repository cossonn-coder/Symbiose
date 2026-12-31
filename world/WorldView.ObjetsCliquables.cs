// SYMBIOSE — WorldView.ObjetsCliquables.cs (partial de WorldView, sprint RELIQUATS INVENTAIRE ①, R3, D172)
// LES OBJETS QUI S'ALLUMENT : mains libres (aucun geste armé), l'objet cliquable sous la souris
// est SURLIGNÉ (ObjetSurligne, même losange que le plot) — un seul à la fois, et c'est
// EXACTEMENT la cible du clic gauche : le survol et le clic interrogent les mêmes tests de zone
// (BoiteSous, OutilJardinSous, AbriSous), dans l'ORDRE du clic (WorldView.Controls.cs :
// boîte → outil posé → puits → tonne → abri → rivière). Geste armé (Q5) : un outil posé ne s'allume pas, le clic va au
// geste ; boîte et abri s'allument et s'ouvrent quand même (Nico 2026-12-18).
// Tant qu'un objet est surligné, le losange du plot s'efface (une seule cible lisible).
//
// 📖 Pédagogie — mémoïsation (règle « pas de recalcul dans un tick ») : la cible ne se
// recalcule que si la souris, la caméra, le geste ou le snapshot ont bougé (clé de survol T3,
// `_survolSale`), si une silhouette d'outil a été redessinée (OutilNode.Generation : palier,
// objet posé/pris) ou si une pose d'outil commence/finit. Au repos : une comparaison par image.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		/// <summary>Un objet cliquable visé : clé (comparaison), centre et demi-largeur du losange de
		/// surbrillance (px canvas), outil concerné s'il y en a un (prise sous l'abri).</summary>
		private readonly record struct ObjetVise(string Cle, Vector2 Centre, float DemiLargeur, string Outil = null);

		private const float SurligneMargePx = 2f;
		private const int SurligneZ = 40;   // au-dessus des objets et plantes : c'est un signe, pas un objet
		private ObjetSurligne _objetSurligne;
		private int _surligneGeneration = -1;
		private bool _surlignePose;
		private string _surligneCle;

		/// <summary>Demi-largeur du losange iso 2:1 qui ENGLOBE un rectangle w × h centré (ses coins
		/// sur le bord : |x|/a + |y|/(a/2) = 1 → a = w/2 + h), plus la marge.</summary>
		private static float DemiLosange(float w, float h) => w / 2f + h + SurligneMargePx;

		/// <summary>L'objet que le clic gauche prendrait ici ; null sinon. Bâtiments et structures
		/// (boîte, abri) même outil en main (Nico 2026-12-18) ; outils posés : mains libres seules (R2),
		/// sauf la brouette quand la bêche peut y puiser ou y verser (WorldView.TerreBrouette.cs).</summary>
		private ObjetVise? ObjetSous(Vector2 canvas)
		{
			if (_outilAPoser != null || _poseTonne) return null;
			bool mainsLibres = _gesteIndex < 0;
			if (BoiteSous(canvas) is ObjetVise b) return b;
			if ((mainsLibres ? OutilJardinSous(canvas) : BrouetteDeTerre(canvas)) is OutilNode n)
			{
				Rect2 r = n.Silhouette;
				return new ObjetVise("outil:" + n.Outil, n.Position + r.GetCenter(),
					DemiLosange(Mathf.Max(r.Size.X, 2f * OutilPickMinPx), Mathf.Max(r.Size.Y, 2f * OutilPickMinPx)));
			}
			if (PuitsSous(canvas) is ObjetVise p) return p;   // EAU DE L'ARROSOIR ② (WorldView.EauArrosoir.cs)
			if (TonneSous(canvas) is ObjetVise t) return t;   // TONNE À EAU ② (WorldView.Tonne.cs)
			bool ranges = OutilsRangesDehors && mainsLibres;   // PERSPECTIVE ④ : le bâtiment entier, plus ses outils
			return AbriSous(canvas, ranges) ?? AbriJardinSous(canvas, ranges) ?? AtelierSous(canvas) ?? RiviereSous(canvas);   // ABRI ② ; ATELIER ④ (D185) ; EAU DE L'ARROSOIR ②
		}

		/// <summary>Chaque image (_Process, après UpdateCurseur) : surligne l'objet sous la souris
		/// si la clé a changé ; sinon ne fait rien.</summary>
		private void UpdateSurvolObjet()
		{
			bool pose = _outilAPoser != null;
			if (!_survolSale && OutilNode.Generation == _surligneGeneration && pose == _surlignePose) return;
			_surligneGeneration = OutilNode.Generation;
			_surlignePose = pose;
			ObjetVise? vise = _objects == null ? null : ObjetSous(_sourisCanvas);
			if (_objetSurligne == null)
			{
				// Enfant DIRECT du SubViewport (comme le losange du plot) : survit à RebuildWorld.
				_objetSurligne = new ObjetSurligne { Name = "ObjetSurligne", ZIndex = SurligneZ, Visible = false };
				AddWorld(_objetSurligne);
			}
			string cle = vise?.Cle;
			_objetSurligne.Visible = vise != null;
			if (vise is ObjetVise v)
			{
				_objetSurligne.Position = v.Centre.Round();
				_objetSurligne.DemiLargeur = v.DemiLargeur;
				if (_plotHover != null) _plotHover.Visible = false;
			}
			else if (_surligneCle != null && _plotHover != null)   // l'objet quitté rend la main au plot
				_plotHover.Visible = _origins != null && FindPlot(_sourisSol, out _, out _, out _);
			_surligneCle = cle;
		}
	}
}
