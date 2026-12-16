// SYMBIOSE — PlantShadow.cs
// Ombres-capsules au sol de TOUTES les plantes, en UN LOT (sprint PERF VUE ③).
// Avant ③ : un nœud PlantShadow enfant de chaque plante (t4 volet C, isolé en
// C2) — 272 polygones, chacun son ordre de dessin, intercalés dans le tri en Y
// des plantes, tous redessinés à chaque pas de soleil.
//
// Modèle INCHANGÉ (vérité Python) : disque monde de rayon spread glissé depuis
// le collet le long de la direction d'ombre solaire, sur hauteur × 1/tan(élév.)
// — les ombres-capsules du moteur (fields/light.py §3). Chaque point passe par
// WorldToScreenOffset → l'ombre suit la rotation de la vue (D35). Alpha selon
// SunStrength, comme l'ombre de la maison.
//
// 📖 Pédagogie — pourquoi un lot : pour le GPU, ce qui coûte n'est pas le
// nombre de triangles mais le nombre d'ENVOIS (draw calls) et de changements
// d'état entre eux. Toutes les capsules partent ici en UN maillage (ArrayMesh :
// un tableau de sommets + un tableau d'indices, chaque capsule convexe découpée
// en éventail), dessiné par DrawMesh. C'est le « vertex buffer unique » de
// l'embarqué : on remplit un tampon, on l'envoie une fois. ⚠️ Mesuré au banc E
// (VM, 2026-10-19) : la même géométrie passée par CanvasItemAddTriangleArray
// coûtait +55 ms de rendu par image (chemin lent du pilote) — d'où le maillage. Le nœud vit dans "Objects" avec un ZIndex relatif −2 : SOUS toutes
// les plantes et la maison (ZIndex relatif 0 / −1 derrière la maison, tri Y — D112 ②), au-dessus du sol, de la
// vie macro — hors du tri en Y des plantes, qui ne sont plus coupées en deux
// lots par leurs ombres.
//
// STYLISATION ⑤ (S4, conception §3.3) : l'ombre d'une plante CUITE est sa
// SILHOUETTE — son image (pose de repos) redessinée au sol par une transformation
// affine : un pixel à la hauteur h au-dessus du collet (−v / PxPerCmZ) glisse de
// h × 1/tan(élévation) le long de la direction d'ombre, projetée par la vue
// (WorldToScreenOffset → suit D35) ; l'abscisse écran reste. Le shader
// ombre_silhouette ne garde que la forme, en ton d'ombre. Soleil FIXE (sud, celui
// de la cuisson, WorldView.Soleil.cs) → plus de pas de soleil : le lot se refait à
// la cuisson/libération d'une image (PlantBaker), au tapis, à la marge, à O.
// Approximation assumée : la hauteur se lit sur la LIGNE ÉCRAN du pixel (une image
// cuite n'a plus de 3D), pas organe par organe. Une plante SANS image (naissance,
// dessin direct) garde la capsule d'avant (code gardé) — jamais de trou.
//
// Recalcul (drapeau statique Sale, consommé une fois par image dans _Process) :
// pas de soleil ≥ 2° (WorldView.Soleil.cs), touche O, plante qui change
// d'emprise ou de tapis (PlantRenderer.Invalidate), entrée/sortie de la marge
// (WorldView.CullPlants), retrait d'une plante (snapshot). Seules les plantes
// DANS la marge (Visible, cf. world/MargeVue.cs) et hors tapis portent une ombre.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class PlantShadow : Node2D
	{
		// CASSÉ À L'ÉCRAN ③ : ombre TEINTÉE vert-noir (#071010, brief DA : jamais de
		// noir), alpha 0,2 ≈ même assombrissement qu'un noir à 0,18 sur un sol moyen.
		// RETOURS F5 SPLATS ③ (D146 o) : alpha 0,2 → 0,45 — sur le sol nu devenu brun sombre,
		// 0,2 ne se lisait plus ; 0,45 la détache sans boucher le sol (calé sur planche).
		private static readonly Color ShadowColor = new Color(0.027f, 0.063f, 0.063f, 0.45f);
		private const int N = 8;                     // sommets par demi-cercle (+1)
		private const int SommetsParCapsule = 2 * (N + 1);

		/// <summary>Une ombre au moins a changé : le lot est à refaire.</summary>
		public static bool Sale { get; private set; } = true;
		public static void MarquerSale() => Sale = true;
		/// <summary>Compteur de recalculs du lot : les ombres reçues par les murs
		/// (OmbresRecues, D156 ②) se refont quand il change — jamais par image.</summary>
		public static int Version { get; private set; }

		/// <summary>Ton d'ombre courant (alpha selon la force du soleil) : partagé avec
		/// les ombres reçues, pour qu'une ombre passe du sol au mur sans changer de ton.</summary>
		internal static Color TeinteCourante()
		{
			var col = ShadowColor;
			col.A = ShadowColor.A * Mathf.Clamp(WorldView.SunStrength * 1.4f, 0.3f, 1f);
			return col;
		}

		// Les plantes affichées (vue vivante sur WorldView._plantNodes).
		private readonly IEnumerable<PlantRenderer> _plantes;

		// Tampons réutilisés (pas d'allocation par recalcul hors redimension).
		private readonly List<Vector2> _pts = new();
		private readonly List<int> _idx = new();
		private readonly List<Color> _cols = new();
		private readonly ArrayMesh _mesh = new();
		private readonly Vector2[] _capsule = new Vector2[SommetsParCapsule];
		private readonly List<PlantRenderer> _silhouettes = new();

		// ⑤ : un matériau pour capsules ET silhouettes (forme → ton d'ombre).
		private const string ShaderPath = "res://visuals/ombre_silhouette.gdshader";
		private static ShaderMaterial _mat;

		public PlantShadow(IEnumerable<PlantRenderer> plantes)
		{
			_plantes = plantes;
			Name = "Ombres";
			ZIndex = -2;          // relatif à Objects : sous toutes les plantes ET la maison (−1, D112 ②)
			Material = _mat ??= new ShaderMaterial { Shader = GD.Load<Shader>(ShaderPath) };
			MarquerSale();
		}

		// Godot exige un constructeur sans argument pour instancier un script.
		public PlantShadow() { }

		public override void _Process(double delta)
		{
			if (!Sale) return;
			Sale = false;
			Version++;
			QueueRedraw();
		}

		// Banc PERF VUE ① : chronométré (PerfPostes) — appels/s = recalculs du lot.
		public override void _Draw()
		{
			long t0 = PerfPostes.Debut();
			DessinerOmbres();
			PerfPostes.Fin(PerfPostes.Poste.OmbreDraw, t0);
		}

		private void DessinerOmbres()
		{
			if (!WorldView.ShadowsOn || _plantes == null) return;
			_pts.Clear(); _idx.Clear(); _cols.Clear(); _silhouettes.Clear();
			// Soleil bas → lumière faible → ombre plus pâle (et plus longue).
			var col = TeinteCourante();
			_mat.SetShaderParameter("teinte", col);
			foreach (var p in _plantes)
			{
				if (!IsInstanceValid(p) || !p.Visible || p.EnTapis) continue;
				if (p.HasBakedImage) { _silhouettes.Add(p); continue; }   // ⑤
				Capsule(p.OmbreSpreadCm, p.OmbreHeightCm);
				int b = _pts.Count;
				foreach (var v in _capsule) { _pts.Add(p.Position + v); _cols.Add(col); }
				for (int i = 1; i < SommetsParCapsule - 1; i++)   // éventail convexe
				{
					_idx.Add(b); _idx.Add(b + i); _idx.Add(b + i + 1);
				}
			}
			DessinerSilhouettes();
			if (_idx.Count == 0) return;
			var arrays = new Godot.Collections.Array();
			arrays.Resize((int)Mesh.ArrayType.Max);
			arrays[(int)Mesh.ArrayType.Vertex] = _pts.ToArray();
			arrays[(int)Mesh.ArrayType.Color] = _cols.ToArray();
			arrays[(int)Mesh.ArrayType.Index] = _idx.ToArray();
			_mesh.ClearSurfaces();
			_mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
			DrawMesh(_mesh, null);
		}

		// ⑤ : chaque image cuite, cisaillée au sol. Axe X de l'image gardé ; axe Y
		// (−1 px = +1/PxPerCmZ cm de hauteur) → décalage d'ombre monde projeté.
		// Les images partagent des pages d'atlas (AtlasPages) : envois regroupés.
		private void DessinerSilhouettes()
		{
			if (_silhouettes.Count == 0) return;
			Vector2 d = WorldView.SunShadowDir * WorldView.SunInvTan;
			Vector2 axeY = -WorldView.WorldToScreenOffset(d.X, d.Y) / WorldView.PxPerCmZ;
			foreach (var p in _silhouettes)
			{
				if (!p.OmbreImage(out Texture2D tex, out Rect2 rect, out Rect2 src)) continue;
				DrawSetTransformMatrix(new Transform2D(new Vector2(1f, 0f), axeY, p.Position));
				DrawTextureRectRegion(tex, rect, src);
			}
			DrawSetTransformMatrix(Transform2D.Identity);
		}

		// Contour de la capsule (offsets écran autour du collet) dans _capsule.
		private void Capsule(float spreadCm, float heightCm)
		{
			Vector2 dir = WorldView.SunShadowDir;            // unité, monde
			Vector2 end = dir * (heightCm * WorldView.SunInvTan);
			float a0 = Mathf.Atan2(dir.Y, dir.X);
			int k = 0;
			for (int i = 0; i <= N; i++)                      // arrière (collet)
			{
				float a = a0 + Mathf.Pi / 2f + Mathf.Pi * i / N;
				_capsule[k++] = WorldView.WorldToScreenOffset(
					spreadCm * Mathf.Cos(a), spreadCm * Mathf.Sin(a));
			}
			for (int i = 0; i <= N; i++)                      // avant (bout d'ombre)
			{
				float a = a0 - Mathf.Pi / 2f + Mathf.Pi * i / N;
				_capsule[k++] = WorldView.WorldToScreenOffset(
					end.X + spreadCm * Mathf.Cos(a), end.Y + spreadCm * Mathf.Sin(a));
			}
		}
	}
}
