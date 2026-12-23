// SYMBIOSE — TonneFantome.cs (sprint TONNE À EAU ②, D153 §7)
// Les REPÈRES de la pose d'une tonne : un trait au pied de chaque mur à gouttière (vert si le moteur accepte, rouge s'il
// refuse), un rond à la place qu'elle y prendrait, et au mur visé la tonne elle-même en transparence.
// Le nœud ne JUGE rien : WorldView.PoseTonne.cs lui donne les murs, les verdicts du moteur et le mur visé.
//
// 📖 Pédagogie Godot : un Node2D qui ne fait que `_Draw`, comme AtelierFantome ; `QueueRedraw()` seulement quand le mur
// visé, la vue ou les verdicts changent. En iso, un cercle posé au sol est une ellipse deux fois plus large que haute.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class TonneFantome : Node2D
	{
		/// <summary>Un mur : son pied (px canvas), le verdict, la place de la tonne (null si refus), et s'il est visé.</summary>
		public readonly record struct Mur(Vector2 A, Vector2 B, bool Possible, Vector2? Place, bool Vise);

		private static readonly Color Vert = new(0.55f, 0.85f, 0.45f), Rouge = new(0.9f, 0.35f, 0.3f), Trait = new(0.15f, 0.12f, 0.1f, 0.8f);
		private List<Mur> _murs = new();

		public void Poser(List<Mur> murs) { _murs = murs; QueueRedraw(); }

		public override void _Draw()
		{
			foreach (var m in _murs)
			{
				Color c = m.Possible ? Vert : Rouge;
				DrawLine(m.A, m.B, Trait, m.Vise ? 5f : 3f);
				DrawLine(m.A, m.B, c with { A = m.Vise ? 1f : 0.7f }, m.Vise ? 3f : 1.5f);
				if (m.Place is not Vector2 p) continue;
				if (m.Vise) Fut(p, c);
				else DrawColoredPolygon(Ellipse(p, 0f, 1f), c with { A = 0.6f });
			}
		}

		// Le fût : du demi-cercle avant du pied au demi-cercle arrière du bord, puis le dessus.
		private void Fut(Vector2 p, Color c)
		{
			Vector2[] bas = Ellipse(p, 0f, 0.9f), haut = Ellipse(p, TonneNode.HautCm, 0.9f);
			var tour = new List<Vector2>();
			int n = bas.Length;
			for (int i = 0; i <= n / 2; i++) tour.Add(bas[i]);
			for (int i = n / 2; i <= n; i++) tour.Add(haut[i % n]);
			DrawColoredPolygon(tour.ToArray(), c with { A = 0.45f });
			DrawPolyline(Ferme(tour.ToArray()), Trait, 1f);
			DrawPolyline(Ferme(haut), Trait, 1f);
		}

		private static Vector2[] Ellipse(Vector2 p, float hautCm, float part)
		{
			const int N = 24;
			float rx = TonneNode.RayonCm * Mathf.Sqrt2 * WorldView.PxPerCmX * part;
			var e = new Vector2[N];
			for (int i = 0; i < N; i++)
			{
				float t = i * Mathf.Tau / N;
				e[i] = p + new Vector2(Mathf.Cos(t) * rx, Mathf.Sin(t) * rx / 2f - hautCm * WorldView.PxPerCmZ);
			}
			return e;
		}

		private static Vector2[] Ferme(Vector2[] pts)
		{
			var f = new Vector2[pts.Length + 1];
			pts.CopyTo(f, 0);
			f[^1] = pts[0];
			return f;
		}
	}
}
