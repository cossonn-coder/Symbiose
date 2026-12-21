// SYMBIOSE — ToileInterieure.cs (sprint INTÉRIEUR APPENTIS ④, D166)
// La TOILE d'une pièce intérieure : un tampon RGBA de W × H pixels d'art où l'on POSE les pièces
// splat (InterieurSplats) par leur attache, couche par couche, chacune recolorée par une RAMPE de
// 5 tons tirée d'une couleur de base (même formule que la planche de contrôle du ②,
// tools/splat/controle_faune.js `rampe` : ombre froide, clair chaud). Une pose peut aussi être
// posée en MASQUE d'une seule couleur (la silhouette d'un outil absent, I5).
//
// Le tampon d'IDENTITÉS (`Ids`) retient, pixel par pixel, l'objet posé en dernier (−1 = décor) :
// la pièce y lit l'objet sous la souris (survol, clic) sans aucune géométrie. Chaque objet garde
// aussi sa boîte (`Bornes`) pour qu'un surlignage ne balaie que son rectangle.
//
// 📖 Pédagogie : un « framebuffer + z-buffer » réduit à l'ordre du peintre : ce qui est posé après
// passe devant. L'ordre de pose est donc la profondeur (décor → stock → outils → cadre).
//
// Purement visuel, déterministe : golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal sealed class ToileInterieure
	{
		public readonly int W, H;
		public readonly byte[] Rgba;
		public readonly int[] Ids;
		public readonly Dictionary<int, Rect2I> Bornes = new();
		/// <summary>Objets de FOND (l'établi) : à la visée, un objet proche posé dessus passe avant eux.</summary>
		public readonly HashSet<int> Fonds = new();

		private static readonly Color Froid = Color.Color8(0x14, 0x1c, 0x34), Chaud = Color.Color8(0xff, 0xf4, 0xc0);

		public ToileInterieure(int w, int h, Color fond)
		{
			W = w; H = h;
			Rgba = new byte[w * h * 4];
			Ids = new int[w * h];
			for (int i = 0; i < w * h; i++)
			{
				Ids[i] = -1;
				Rgba[i * 4] = (byte)fond.R8; Rgba[i * 4 + 1] = (byte)fond.G8; Rgba[i * 4 + 2] = (byte)fond.B8; Rgba[i * 4 + 3] = 255;
			}
		}

		/// <summary>Rampe de 5 tons (0 = ombre … 4 = éclat) autour d'une couleur de base.</summary>
		public static Color[] Rampe(Color c) =>
			new[] { c.Lerp(Froid, 0.6f), c.Lerp(Froid, 0.3f), c, c.Lerp(Chaud, 0.3f), c.Lerp(Chaud, 0.6f) };

		/// <summary>Pose la pose `pose` de `r`, attache sur `at` (pixel d'art). `teinte` donne la base
		/// d'une couche ; `masque` (non null) remplace toute couleur (silhouette). `id` ≥ 0 marque
		/// l'objet au tampon d'identités ; −1 = décor (efface l'identité de ce qu'il recouvre).
		/// Rend false si la pose n'existe pas (rien posé).</summary>
		public bool Poser(InterieurSplats.Recette r, string pose, Vector2I at, System.Func<string, Color> teinte,
			int id, Color? masque = null)
		{
			if (r == null || pose == null || !r.Poses.TryGetValue(pose, out var pieces)) return false;
			var rampes = new Dictionary<string, Color[]>();
			foreach (var pc in pieces)
			{
				if (!rampes.TryGetValue(pc.Couche, out var rp)) rampes[pc.Couche] = rp = Rampe(teinte(pc.Couche));
				int x0 = at.X - pc.AttX, y0 = at.Y - pc.AttY;
				for (int y = 0; y < pc.H; y++)
				{
					int Y = y0 + y;
					if (Y < 0 || Y >= H) continue;
					for (int x = 0; x < pc.W; x++)
					{
						byte t = pc.Tons[y * pc.W + x];
						int X = x0 + x;
						if (t == InterieurSplats.Vide || X < 0 || X >= W) continue;
						Color c = masque ?? rp[t];
						int i = Y * W + X;
						Rgba[i * 4] = (byte)c.R8; Rgba[i * 4 + 1] = (byte)c.G8; Rgba[i * 4 + 2] = (byte)c.B8;
						Ids[i] = id;
					}
				}
				if (id >= 0) Etendre(id, new Rect2I(x0, y0, pc.W, pc.H));
			}
			return true;
		}

		private void Etendre(int id, Rect2I r)
		{
			r = r.Intersection(new Rect2I(0, 0, W, H));
			Bornes[id] = Bornes.TryGetValue(id, out var b) ? b.Merge(r) : r;
		}

		/// <summary>L'objet sous le pixel d'art `p` (−1 = décor ou hors toile).</summary>
		public int IdEn(Vector2I p) => p.X < 0 || p.Y < 0 || p.X >= W || p.Y >= H ? -1 : Ids[p.Y * W + p.X];

		/// <summary>L'objet VISÉ au pixel `p` : celui du pixel exact, sinon le plus proche à `rayon` pixels d'art
		/// au plus (PERSPECTIVE ④ : un greffoir ne fait que 3 px de large). Un FOND ne répond qu'à défaut d'objet
		/// proche. −1 si rien d'assez près.</summary>
		public int IdProche(Vector2I p, int rayon)
		{
			int id = IdEn(p), best = rayon * rayon + 1;
			if (id >= 0 && !Fonds.Contains(id)) return id;
			int fond = id;   // −1 (décor) ou l'établi
			for (int dy = -rayon; dy <= rayon; dy++)
				for (int dx = -rayon; dx <= rayon; dx++)
				{
					int d = dx * dx + dy * dy;
					if (d >= best) continue;
					int i = IdEn(p + new Vector2I(dx, dy));
					if (i < 0 || i == fond || (fond >= 0 && Fonds.Contains(i))) continue;
					best = d;
					id = i;
				}
			return id;
		}

		/// <summary>Image de la toile (une copie : la toile peut être jetée).</summary>
		public Image Image() => Godot.Image.CreateFromData(W, H, false, Godot.Image.Format.Rgba8, Rgba);

		/// <summary>Voile de surlignage de l'objet `id` : ses seuls pixels VISIBLES (non recouverts),
		/// en blanc translucide, sur une image transparente de la taille de la toile.</summary>
		public Image Surlignage(int id)
		{
			var img = Godot.Image.CreateEmpty(W, H, false, Godot.Image.Format.Rgba8);
			if (id < 0 || !Bornes.TryGetValue(id, out var b)) return img;
			var c = new Color(1f, 1f, 0.9f, 0.28f);
			for (int y = b.Position.Y; y < b.End.Y; y++)
				for (int x = b.Position.X; x < b.End.X; x++)
					if (Ids[y * W + x] == id) img.SetPixel(x, y, c);
			return img;
		}
	}
}
