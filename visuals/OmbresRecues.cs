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

		public static Recepteur FacadeSud(Vector2[] poly, float y0, float xa, float xb) =>
			new() { Poly = poly, Facade = true, Y0 = y0, Xa = xa, Xb = xb };

		public static Recepteur Plan(Vector2[] poly, float y0, float z0, float pente, float xa, float xb) =>
			new() { Poly = poly, Y0 = y0, Z0 = z0, Pente = pente, Xa = xa, Xb = xb };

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
					Dessiner(Affine(p.Position - _ancre, dir, tanE, a, b), r.Poly, tex, rect, src);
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

		/// <summary>Découpe le quad de l'image (passé par `m`) au polygone `poly` et
		/// dessine le morceau, UV retrouvés par l'affine inverse.</summary>
		private void Dessiner(Transform2D m, Vector2[] poly, Texture2D tex, Rect2 rect, Rect2 src)
		{
			_a.Clear();
			_a.Add(m * rect.Position);
			_a.Add(m * new Vector2(rect.End.X, rect.Position.Y));
			_a.Add(m * rect.End);
			_a.Add(m * new Vector2(rect.Position.X, rect.End.Y));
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
