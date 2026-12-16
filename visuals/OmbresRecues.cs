// SYMBIOSE — OmbresRecues.cs (sprint OMBRES MURS ②, D156, conception §3)
// Les ombres des plantes REÇUES par une surface (façade, pan de toit, dessus d'une
// structure) : au lieu de disparaître sous la maison, l'ombre d'un pommier planté
// contre la façade sud MONTE sur le mur. Vue pure : le moteur (fields/mur_ombre.py)
// a déjà sa vérité, ici on ne fait que la montrer. Golden non concerné.
//
// 📖 LE MODÈLE — une affine par couple plante × récepteur. Le soleil de l'image est
// FIXE (sud, 45°, WorldView.Soleil.cs) : un pixel de la silhouette à la hauteur h
// au-dessus du collet C suit le rayon solaire — position horizontale C + dir·t,
// hauteur h − t·tan(e). Le rayon touche le plan du récepteur pour un t AFFINE en h :
//   · façade verticale y = Y₀ (tournée vers le sud) : t = (Y₀ − Cy)/dir.y → a = 0 ;
//   · plan « montant vers le nord » z = Z₀ + pente·(Y₀ − y) (pan de toit sud ;
//     pente 0 = dessus horizontal, ③) : t = (h − Z₀ − pente·(Y₀ − Cy)) / (tan e − pente·dir.y).
// Avec t = a·h + b, le point touché, projeté à l'écran, est lui aussi affine en h,
// donc en la ligne v du pixel dans l'image (h = −v / PxPerCmZ) : l'ombre reçue est
// l'IMAGE CUITE passée par une Transform2D (axe X de l'image gardé, comme l'ombre au
// sol de PlantShadow — même approximation assumée). Pour la façade, cette affine est
// une simple TRANSLATION ; au pied du mur elle coïncide avec l'ombre au sol : c'est
// le DÉCOUPAGE au polygone de la face qui fait seul la jonction sol → mur.
//
// 📖 LE DÉCOUPAGE — en CPU, pas au GPU. Le projet tourne en gl_compatibility, où le
// « clip children » de Godot n'est pas garanti ; on découpe donc le quad de l'image
// (4 coins écran) par le polygone CONVEXE du récepteur (algorithme de
// Sutherland-Hodgman : on rabote le polygone arête par arête), on retrouve l'UV de
// chaque sommet par l'affine inverse, et on envoie le morceau par DrawPolygon avec la
// texture d'atlas. Le shader ombre_silhouette (même ton que le sol) garde la forme.
//
// Ordre de dessin : ce nœud est un ENFANT du récepteur (la maison, ③ les structures),
// posé juste après son dessin → il est trié avec lui en Y (tout ce qui est devant la
// maison le recouvre) et suit sa transparence (touche H, lue sur le Modulate du
// parent). Touche O : rien. Banc --capture-heure (soleil mobile) : rien.
//
// ③ STRUCTURES (bac/pile/ruche, pot/bac de culture, boîte aux lettres) : chacune est
// vue comme une BOÎTE (Recepteur.Boite : dessus horizontal + face sud si visible),
// dimensions fournies par la structure elle-même (BoiteOmbre). Seules les plantes du
// monde ombrent (comme au sol : PlantShadow ignore les plantes en pot) ; une plante
// dont le collet est dans l'emprise ne s'ombre pas elle-même.
// Recalcul : quand le lot d'ombres au sol se refait (PlantShadow.Version) ou que la
// transparence change ; le récepteur est reconstruit avec sa maison (rotation D35).

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	/// <summary>Une surface qui reçoit les ombres : un plan monde + son polygone écran
	/// (convexe, repère local du nœud OmbresRecues) + son étendue en x monde.</summary>
	public sealed class Recepteur
	{
		public Vector2[] Poly;       // polygone écran convexe (découpage)
		public bool Facade;          // vrai : façade verticale y = Y0 ; faux : plan z(y)
		public float Y0, Z0, Pente;  // plan : z = Z0 + Pente·(Y0 − y) (cm)
		public float Xa, Xb;         // étendue en x monde (cm), pour l'élagage
		// Bord NORD de l'emprise (③ structures) : une plante dont le collet est DANS
		// [Xa,Xb]×[Yn,Y0] (posée sur/dans la structure) ne s'ombre pas elle-même.
		// +∞ par défaut (maison : aucune plante dans son emprise).
		public float Yn = float.PositiveInfinity;

		public static Recepteur FacadeSud(Vector2[] poly, float y0, float xa, float xb) =>
			new() { Poly = poly, Facade = true, Y0 = y0, Xa = xa, Xb = xb };

		public static Recepteur Plan(Vector2[] poly, float y0, float z0, float pente, float xa, float xb) =>
			new() { Poly = poly, Y0 = y0, Z0 = z0, Pente = pente, Xa = xa, Xb = xb };

		/// <summary>③ — les faces receveuses d'une STRUCTURE vue comme une boîte (axes
		/// monde) : centre `centreCm`, demi-côtés hx (est-ouest) × hy (nord-sud), volume
		/// entre zBas et zHaut (cm). Polygones en repère LOCAL du nœud posé en
		/// WorldToScreen(centre) : le DESSUS (plan horizontal, pente 0) toujours, la face
		/// SUD verticale seulement si elle regarde la caméra (mêmes index que la maison :
		/// coins nw→ne→se→sw, mur 2 = sud, visible si le coin avant est 2 ou 3).</summary>
		public static List<Recepteur> Boite(Vector2 centreCm, float hx, float hy, float zBas, float zHaut)
		{
			Vector2[] g = Coins(hx, hy);
			Vector2 bas = new(0f, -zBas * WorldView.PxPerCmZ), haut = new(0f, -zHaut * WorldView.PxPerCmZ);
			float ys = centreCm.Y + hy, xa = centreCm.X - hx, xb = centreCm.X + hx, yn = centreCm.Y - hy;
			var dessus = Plan(new[] { g[0] + haut, g[1] + haut, g[2] + haut, g[3] + haut }, ys, zHaut, 0f, xa, xb);
			dessus.Yn = yn;
			var faces = new List<Recepteur> { dessus };
			if (SudVisible(g))
			{
				var sud = FacadeSud(new[] { g[2] + bas, g[3] + bas, g[3] + haut, g[2] + haut }, ys, xa, xb);
				sud.Yn = yn;
				faces.Add(sud);
			}
			return faces;
		}

		/// <summary>③ — un POT (tronc-cône, axe vertical) : une boîte y déborderait de la
		/// silhouette ronde. Deux morceaux CONVEXES qui ne se recouvrent pas : la moitié
		/// HAUTE (à l'écran) du disque de la lèvre, plan horizontal à zHaut ; et le flanc
		/// = trapèze sous le diamètre écran de la lèvre jusqu'à l'arc bas de la base,
		/// traité comme une façade verticale au rayon moyen (approximation : le flanc
		/// est courbe). Flanc seulement si la caméra voit le côté sud (comme Boite).</summary>
		public static List<Recepteur> Cylindre(Vector2 centreCm, float rBase, float rLevre, float zHaut)
		{
			Vector2 haut = new(0f, -zHaut * WorldView.PxPerCmZ);
			var levre = Ellipse(rLevre, haut);
			var socle = Ellipse(rBase, Vector2.Zero);
			float xa = centreCm.X - rLevre, xb = centreCm.X + rLevre;
			var dessus = Plan(Arc(levre, true).ToArray(), centreCm.Y + rLevre, zHaut, 0f, xa, xb);
			dessus.Yn = centreCm.Y - rLevre;
			var faces = new List<Recepteur> { dessus };
			if (SudVisible(Coins(1f, 1f)))
			{
				var bas = Arc(socle, false);                          // de l'extrême gauche à l'extrême droit
				var poly = new List<Vector2> { levre[IndexX(levre, false)], levre[IndexX(levre, true)] };
				for (int i = bas.Count - 1; i >= 0; i--) poly.Add(bas[i]);
				var flanc = FacadeSud(poly.ToArray(), centreCm.Y + (rBase + rLevre) / 2f, xa, xb);
				flanc.Yn = dessus.Yn;
				faces.Add(flanc);
			}
			return faces;
		}

		/// <summary>Coins écran (offsets) d'une emprise hx × hy, ordre nw→ne→se→sw.</summary>
		private static Vector2[] Coins(float hx, float hy) => new[]
		{
			WorldView.WorldToScreenOffset(-hx, -hy), WorldView.WorldToScreenOffset(hx, -hy),
			WorldView.WorldToScreenOffset(hx, hy), WorldView.WorldToScreenOffset(-hx, hy),
		};

		/// <summary>La face sud (coins 2→3) regarde-t-elle la caméra ? Oui si le coin
		/// avant (le plus bas à l'écran) est 2 ou 3 — même test que la maison.</summary>
		private static bool SudVisible(Vector2[] g)
		{
			int front = 0;
			for (int i = 1; i < 4; i++) if (g[i].Y > g[front].Y) front = i;
			return front == 2 || front == 3;
		}

		private const int NEllipse = 24;

		private static Vector2[] Ellipse(float r, Vector2 decalage)
		{
			var e = new Vector2[NEllipse];
			for (int i = 0; i < NEllipse; i++)
			{
				float a = i * Mathf.Tau / NEllipse;
				e[i] = decalage + WorldView.WorldToScreenOffset(r * Mathf.Cos(a), r * Mathf.Sin(a));
			}
			return e;
		}

		private static int IndexX(Vector2[] e, bool max)
		{
			int k = 0;
			for (int i = 1; i < e.Length; i++)
				if (max ? e[i].X > e[k].X : e[i].X < e[k].X) k = i;
			return k;
		}

		/// <summary>Arc de l'ellipse entre ses extrêmes gauche → droit, côté HAUT
		/// (petits Y écran) ou BAS, extrémités incluses.</summary>
		private static List<Vector2> Arc(Vector2[] e, bool coteHaut)
		{
			int g = IndexX(e, false), d = IndexX(e, true);
			var a1 = new List<Vector2>(); var a2 = new List<Vector2>();
			for (int i = g; ; i = (i + 1) % e.Length) { a1.Add(e[i]); if (i == d) break; }
			for (int i = g; ; i = (i + e.Length - 1) % e.Length) { a2.Add(e[i]); if (i == d) break; }
			float y1 = 0f, y2 = 0f;
			foreach (var p in a1) y1 += p.Y / a1.Count;
			foreach (var p in a2) y2 += p.Y / a2.Count;
			return (y1 < y2) == coteHaut ? a1 : a2;
		}

		/// <summary>Coefficients du rayon t = a·h + b qui touche le plan depuis le collet
		/// `c` (monde, cm). Faux si la plante ne peut pas l'atteindre (élagage grossier :
		/// le découpage au polygone fait le reste).</summary>
		public bool Rayon(Vector2 c, float hCm, float spreadCm, Vector2 dir, float tanE,
						  out float a, out float b)
		{
			a = b = 0f;
			if (dir.Y >= 0f) return false;   // l'ombre doit aller vers le nord (le soleil fixe le fait)
			float marge = spreadCm + hCm / tanE * Mathf.Abs(dir.X) + 50f;
			if (c.X + marge < Xa || c.X - marge > Xb) return false;
			if (c.X >= Xa && c.X <= Xb && c.Y >= Yn && c.Y <= Y0) return false;   // plante sur/dans la structure
			if (Facade)
			{
				b = (Y0 - c.Y) / dir.Y;                  // distance horizontale au mur, le long du rayon
				return b > 0f && hCm > b * tanE;         // au sud du mur, assez haute pour l'atteindre
			}
			if (hCm <= Z0) return false;                 // plus basse que l'égout / le dessus
			a = 1f / (tanE - Pente * dir.Y);
			b = -(Z0 + Pente * (Y0 - c.Y)) * a;
			return true;
		}
	}

	public partial class OmbresRecues : Node2D
	{
		private const string ShaderPath = "res://visuals/ombre_silhouette.gdshader";

		private readonly IEnumerable<PlantRenderer> _plantes;
		private readonly List<Recepteur> _recepteurs;
		private readonly Vector2 _ancre;      // position du parent dans "Objects" (repère des plantes)
		private readonly ShaderMaterial _mat;
		private int _version = -1;
		private float _alphaParent = -1f;

		// Tampons réutilisés du découpage (pas d'allocation par sommet).
		private readonly List<Vector2> _a = new(), _b = new();

		public OmbresRecues(IEnumerable<PlantRenderer> plantes, List<Recepteur> recepteurs, Vector2 ancre)
		{
			_plantes = plantes; _recepteurs = recepteurs; _ancre = ancre;
			Name = "OmbresRecues";
			_mat = new ShaderMaterial { Shader = GD.Load<Shader>(ShaderPath) };
			Material = _mat;
		}

		// Godot exige un constructeur sans argument pour instancier un script.
		public OmbresRecues() { }

		/// <summary>③ — accroche à une structure `hote` (déjà posée, Position = son pied
		/// à l'écran) le nœud de ses ombres reçues (faces = une boîte, ou fournies).</summary>
		public static void Poser(Node2D hote, IEnumerable<PlantRenderer> plantes, Vector2 centreCm,
								 float hx, float hy, float zBas, float zHaut) =>
			Poser(hote, plantes, Recepteur.Boite(centreCm, hx, hy, zBas, zHaut));

		public static void Poser(Node2D hote, IEnumerable<PlantRenderer> plantes, List<Recepteur> faces) =>
			hote.AddChild(new OmbresRecues(plantes, faces, hote.Position));

		public override void _Process(double delta)
		{
			// Le shader réécrit COLOR : le Modulate hérité (touche H) n'y passe pas →
			// on le relit ici et on le replie dans la teinte au prochain dessin.
			float alpha = (GetParent() as CanvasItem)?.Modulate.A ?? 1f;
			if (PlantShadow.Version == _version && alpha == _alphaParent) return;
			_version = PlantShadow.Version; _alphaParent = alpha;
			QueueRedraw();
		}

		public override void _Draw()
		{
			if (_plantes == null || !WorldView.ShadowsOn || WorldView.SoleilMobile) return;
			var col = PlantShadow.TeinteCourante();
			col.A *= _alphaParent;
			_mat.SetShaderParameter("teinte", col);
			Vector2 dir = WorldView.SunShadowDir;
			if (WorldView.SunInvTan <= 0f) return;
			float tanE = 1f / WorldView.SunInvTan;
			foreach (var p in _plantes)
			{
				if (!IsInstanceValid(p) || !p.Visible || p.EnTapis || !p.HasBakedImage) continue;
				if (!p.OmbreImage(out Texture2D tex, out Rect2 rect, out Rect2 src)) continue;
				foreach (var r in _recepteurs)
				{
					if (!r.Rayon(p.ColletMondeCm, p.OmbreHeightCm, p.OmbreSpreadCm, dir, tanE,
								 out float a, out float b)) continue;
					// Plan (pan, dessus) : seule la part de l'image AU-DESSUS du plan peut
					// l'atteindre (en dessous, le rayon remonterait vers le soleil, t < 0) —
					// sans ce rabot, le pied d'une plante au NORD d'une structure basse
					// « tomberait » sur son dessus. Ligne v = −h·PxPerCmZ.
					Rect2 quad = rect;
					if (!r.Facade)
					{
						float vPlan = -r.Z0 * WorldView.PxPerCmZ;
						if (rect.Position.Y >= vPlan) continue;
						quad.End = new Vector2(rect.End.X, Mathf.Min(rect.End.Y, vPlan));
					}
					Dessiner(Affine(p.Position - _ancre, dir, tanE, a, b), r.Poly, tex, quad, rect, src);
				}
			}
		}

		/// <summary>Affine image → écran pour un rayon t = a·h + b. Le décalage écran
		/// du point touché vaut Off(dir)·t − ŷ·PxPerCmZ·(h − tan e·t) ; avec
		/// h = −v / PxPerCmZ, la colonne Y de l'affine est sa dérivée en v.</summary>
		private static Transform2D Affine(Vector2 p, Vector2 dir, float tanE, float a, float b)
		{
			float k = WorldView.PxPerCmZ;
			Vector2 off = WorldView.WorldToScreenOffset(dir.X, dir.Y);   // déplacement écran par cm de rayon
			Vector2 axeY = -(off * a - new Vector2(0f, k * (1f - tanE * a))) / k;
			Vector2 origine = p + off * b + new Vector2(0f, k * tanE * b);
			return new Transform2D(new Vector2(1f, 0f), axeY, origine);
		}

		/// <summary>Découpe le quad `quad` de l'image (passé par `m`) au polygone `poly` et
		/// dessine le morceau, UV retrouvés par l'affine inverse.</summary>
		private void Dessiner(Transform2D m, Vector2[] poly, Texture2D tex, Rect2 quad, Rect2 rect, Rect2 src)
		{
			_a.Clear();   // `quad` = part de l'image envoyée ; `rect` = l'image entière (UV)
			_a.Add(m * quad.Position);
			_a.Add(m * new Vector2(quad.End.X, quad.Position.Y));
			_a.Add(m * quad.End);
			_a.Add(m * new Vector2(quad.Position.X, quad.End.Y));
			if (!Decouper(_a, poly, _b)) return;
			Transform2D inv = m.AffineInverse();
			Vector2 taille = tex.GetSize();
			var pts = _b.ToArray();
			var uvs = new Vector2[pts.Length];
			var cols = new Color[pts.Length];
			for (int i = 0; i < pts.Length; i++)
			{
				Vector2 q = inv * pts[i];   // retour dans l'image (repère de la plante)
				uvs[i] = (src.Position + (q - rect.Position) * src.Size / rect.Size) / taille;
				cols[i] = Colors.White;
			}
			DrawPolygon(pts, cols, uvs, tex);
		}

		/// <summary>Sutherland-Hodgman : `sujet` raboté par chaque arête du polygone
		/// convexe `clip`. Résultat dans `sortie` ; faux s'il reste moins qu'un triangle.</summary>
		private static bool Decouper(List<Vector2> sujet, Vector2[] clip, List<Vector2> sortie)
		{
			// Sens du polygone de découpe (horaire ou non) : « dedans » = même côté que son aire.
			float aire = 0f;
			for (int i = 0; i < clip.Length; i++)
				aire += clip[i].Cross(clip[(i + 1) % clip.Length]);
			float sens = aire >= 0f ? 1f : -1f;
			var entree = new List<Vector2>(sujet);
			for (int e = 0; e < clip.Length && entree.Count > 0; e++)
			{
				Vector2 c0 = clip[e], c1 = clip[(e + 1) % clip.Length];
				sortie.Clear();
				for (int i = 0; i < entree.Count; i++)
				{
					Vector2 p = entree[i], q = entree[(i + 1) % entree.Count];
					float dp = sens * (c1 - c0).Cross(p - c0), dq = sens * (c1 - c0).Cross(q - c0);
					if (dp >= 0f) sortie.Add(p);
					if ((dp >= 0f) != (dq >= 0f))
						sortie.Add(p.Lerp(q, dp / (dp - dq)));   // point de traversée de l'arête
				}
				entree.Clear(); entree.AddRange(sortie);
			}
			if (sortie.Count < 3) return false;
			float a2 = 0f;   // morceau dégénéré (filet d'un pixel) : DrawPolygon refuserait de le trianguler
			for (int i = 0; i < sortie.Count; i++) a2 += sortie[i].Cross(sortie[(i + 1) % sortie.Count]);
			return Mathf.Abs(a2) > 0.5f;
		}
	}
}
