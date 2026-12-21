// SYMBIOSE — ToileMiniJeu.cs (sprint MINI-JEUX DE L'ATELIER ②, D185)
// La toile d'un médaillon de mini-jeu : W × H pixels d'art, redessinés à chaque image, et les quelques formes
// pleines dont un mini-jeu a besoin (rectangle, disque, polygone, trait). Aucun anti-aliasing : le grain est
// celui de la pièce (ToileInterieure), agrandi en Nearest par world/MiniJeu.cs.
//
// 📖 Pédagogie : le polygone est rempli ligne par ligne (« scanline ») : sur chaque ligne on cherche où elle
// coupe les côtés, et on peint entre deux coupures. C'est ce que fait un GPU, en plus parallèle.

using System;
using Godot;

namespace Symbiose
{
	internal sealed class ToileMiniJeu
	{
		private static readonly Color Bord = new("6a4c30"), Fond = new("4c4450"), Lueur = new("94796a"),
			Planche = new("4e3c34"), PlancheClaire = new("5e483a"), Joint = new("3c2e2c");
		public readonly int W, H;
		private readonly byte[] _rgba;
		private readonly ImageTexture _texture;

		public ToileMiniJeu(int w, int h)
		{
			W = w; H = h;
			_rgba = new byte[w * h * 4];
			_texture = ImageTexture.CreateFromImage(Image());
		}

		public Texture2D Texture => _texture;

		private Image Image() => Godot.Image.CreateFromData(W, H, false, Godot.Image.Format.Rgba8, _rgba);

		/// <summary>Envoie le dessin à l'écran.</summary>
		public void Montrer() => _texture.Update(Image());

		public void Effacer() => Array.Clear(_rgba);

		/// <summary>Le fond commun des mini-jeux : cadre de bois aux coins coupés, et la lueur d'une lampe centrée en
		/// `lampe`, coupée sous la ligne `bas`. Son bord est tramé, comme la pièce.</summary>
		public void Medaillon(Vector2 lampe, int bas)
		{
			Rect(3, 0, W - 6, H, Bord); Rect(0, 3, W, H - 6, Bord);
			Rect(3, 3, W - 6, H - 6, Fond);
			for (int y = 4; y < bas; y++)
				for (int x = 4; x < W - 4; x++)
				{
					float d = lampe.DistanceTo(new Vector2(x, y));
					if (d < 46f || d < 58f && (x + y) % 2 == 0) Point(x, y, Lueur);
				}
		}

		/// <summary>L'autre fond : l'établi vu de DESSUS, planches et lueur de lampe, quand la pièce est posée à plat.</summary>
		public void Etabli(Vector2 lampe)
		{
			Rect(3, 0, W - 6, H, Bord); Rect(0, 3, W, H - 6, Bord);
			for (int y = 3; y < H - 3; y++)
				for (int x = 3; x < W - 3; x++)
				{
					float d = lampe.DistanceTo(new Vector2(x, y));
					bool clair = d < 74f || d < 92f && (x + y) % 2 == 0, fil = (x + y / 7 * 53) % 61 < 17 && y % 7 == 3;
					Point(x, y, y % 39 == 38 ? Joint : clair ? (fil ? Planche : PlancheClaire) : fil ? Joint : Planche);
				}
		}

		public void Point(int x, int y, Color c)
		{
			if (x < 0 || y < 0 || x >= W || y >= H) return;
			int i = (y * W + x) * 4;
			_rgba[i] = (byte)c.R8; _rgba[i + 1] = (byte)c.G8; _rgba[i + 2] = (byte)c.B8; _rgba[i + 3] = 255;
		}

		public void Rect(int x, int y, int w, int h, Color c)
		{
			for (int j = y; j < y + h; j++) for (int i = x; i < x + w; i++) Point(i, j, c);
		}

		/// <summary>Disque plein ; `yMax` coupe le bas (exclu), ex. une roue qui sort d'un bâti.</summary>
		public void Disque(Vector2 o, float r, Color c, int yMax = int.MaxValue)
		{
			for (int y = Mathf.FloorToInt(o.Y - r); y <= o.Y + r && y < yMax; y++)
				for (int x = Mathf.FloorToInt(o.X - r); x <= o.X + r; x++)
					if (o.DistanceSquaredTo(new Vector2(x, y)) <= r * r) Point(x, y, c);
		}

		public void Trait(Vector2 a, Vector2 b, Color c)
		{
			int n = Mathf.Max(1, Mathf.CeilToInt(Mathf.Max(Mathf.Abs(b.X - a.X), Mathf.Abs(b.Y - a.Y))));
			for (int i = 0; i <= n; i++)
			{
				Vector2 p = a.Lerp(b, (float)i / n);
				Point(Mathf.RoundToInt(p.X), Mathf.RoundToInt(p.Y), c);
			}
		}

		public void Polygone(Color c, params Vector2[] pts)
		{
			float y0 = float.MaxValue, y1 = float.MinValue;
			foreach (var p in pts) { y0 = Mathf.Min(y0, p.Y); y1 = Mathf.Max(y1, p.Y); }
			var coupes = new float[pts.Length];
			for (int y = Mathf.FloorToInt(y0); y <= y1; y++)
			{
				float yc = y + 0.5f;
				int n = 0;
				for (int i = 0; i < pts.Length; i++)
				{
					Vector2 a = pts[i], b = pts[(i + 1) % pts.Length];
					if (a.Y <= yc != b.Y <= yc) coupes[n++] = a.X + (yc - a.Y) / (b.Y - a.Y) * (b.X - a.X);
				}
				Array.Sort(coupes, 0, n);
				for (int k = 0; k + 1 < n; k += 2)
					for (int x = Mathf.RoundToInt(coupes[k]); x < Mathf.RoundToInt(coupes[k + 1]); x++) Point(x, y, c);
			}
		}
	}
}
