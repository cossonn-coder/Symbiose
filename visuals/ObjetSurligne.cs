// SYMBIOSE — ObjetSurligne.cs (sprint RELIQUATS INVENTAIRE ①, R3, D172)
// La SURBRILLANCE d'un objet cliquable sous la souris, mains libres (outil posé au jardin,
// outil rangé sous l'abri, boîte aux lettres, abri) : « ici, un clic fait quelque chose ».
// Même langage que le losange du plot (PlotHover) — trait blanc chaux + ombre sombre 1 px
// dessous, losange iso 2:1 — mais à la taille de l'objet : on lit d'un coup d'œil qu'il
// s'agit de la même famille de signe (une cible), pas d'un nouveau widget.
// WorldView.ObjetsCliquables.cs le place et le dimensionne ; ce nœud ne fait que DESSINER.
//
// 📖 Pédagogie Godot : on ne redessine (QueueRedraw) que si la taille change ; un simple
// déplacement ne touche que `Position`, le GPU réutilise le dessin en cache.

using Godot;

namespace Symbiose
{
	public partial class ObjetSurligne : Node2D
	{
		private static readonly Color Trait = Palette16.MaitreBlanc;
		private static readonly Color Ombre = Palette16.MaitreSombre;
		private float _demiLargeur;

		/// <summary>Demi-largeur (px canvas) du losange ; la demi-hauteur en est la moitié (iso 2:1).</summary>
		public float DemiLargeur
		{
			get => _demiLargeur;
			set
			{
				if (Mathf.IsEqualApprox(value, _demiLargeur)) return;
				_demiLargeur = value;
				QueueRedraw();
			}
		}

		public override void _Draw()
		{
			float hw = Mathf.Round(_demiLargeur), hh = Mathf.Round(_demiLargeur / 2f);
			var pts = new[]
			{
				new Vector2(0f, -hh), new Vector2(hw, 0f),
				new Vector2(0f, hh), new Vector2(-hw, 0f), new Vector2(0f, -hh),
			};
			DrawSetTransform(new Vector2(0f, 1f));
			DrawPolyline(pts, Ombre, -1f);
			DrawSetTransform(Vector2.Zero);
			DrawPolyline(pts, Trait, -1f);
		}
	}
}
