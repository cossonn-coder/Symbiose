// SYMBIOSE — PiecesSol.cs (sprint SOL & MÉTÉO EN SPLATS ⑤, conception §3.3)
// Les PIÈCES SPLAT des objets épars au sol : feuilles mortes (LeafLitterLayer), tiges
// couchées (StrawLitterLayer), bois mort (DeadWoodLayer), traces de gestes (TracesSolLayer).
// Ces couches gardent TOUTE leur logique (semis au hash, masse, âge, grosseur) ; seule leur
// IMAGE vient d'ici : une pièce cuite au palier (tools/splat/recettes/sol.js, feuille_ovale),
// lue en palette indexée par visuals/objets_sol.gdshader (soleil réel).
//
//  • UN ATLAS PAR COUCHE ET PAR PALIER (« jeu ») : les pièces de ses recettes au palier
//    affiché (inclinaison 0, sans trou), copiées octet pour octet depuis les planches, en
//    étagères. Texel (0, 0) réservé = code « ton de base, plat » : les APLATS de la couche
//    (voile de compost, auréole d'arrosage, grain des paliers bas) pointent leur UV dessus
//    et passent ainsi par la même palette, dans le MÊME lot → un envoi par couche, comme
//    avant (LotTriangles, `Encodeur`). Un seul palier vit à la fois (ancien rendu au GPU).
//  • Pièce posée = quad calé sur la grille des px INTERNES (comme le kit des plantes,
//    PlantRenderer.Assemblee.DrawPieceIndexee) : l'attache de la pièce sur la position.
//  • INTERRUPTEUR : Maj+F11 / SYMBIOSE_SPLATS=0 (PlantRenderer.SplatsActifs). Manifeste ou
//    planche absente → null + avertissement : la couche garde son ANCIEN dessin, entier.
//
// 📖 Pédagogie : c'est l'ADAPTATEUR de PlantRenderer.KitSplats.cs (la nouvelle source remise
// dans la forme qu'attend le consommateur : un lot de triangles texturés), plus un petit
// chargeur à la demande — en embarqué, des sprites lus en flash pour la seule page affichée.
//
// Déterministe (fichiers versionnés), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	internal static class PiecesSol
	{
		private const string ShaderPath = "res://visuals/objets_sol.gdshader";
		private const int LargeurMax = 2048, Jour = 1, HauteurMax = 16384;   // limite d'une texture GPU
		// Dès ce palier, une seule variante par vue : à ×32 les trois variantes du bois mort
		// faisaient un atlas de 2048 × 26 504 px (217 Mo, au-delà de la limite GPU) [n=1 mesure].
		private const float PalierUneVariante = 16f;
		private const int TexelsLisibles = 3;   // ⑥ : plancher de lisibilité d'une pièce de météo
		// Code du texel des aplats : 128 | ton de base << 4 | orientation « plat ».
		private static readonly byte CodePlat = PaletteIndexee.OctetB(PaletteIndexee.TonBase, PaletteIndexee.OrientPlat);

		/// <summary>Clé d'une pièce dans un jeu : recette, classe (échelle ×100), couche, lacet (°), variante.</summary>
		internal readonly record struct Cle(string Recette, int Classe, int Couche, int Lacet, int Variante);

		/// <summary>L'atlas d'une couche au palier affiché.</summary>
		internal sealed class Jeu
		{
			public ImageTexture Tex;
			public Vector2 Taille;
			public float Palier;
			public long Octets;
			public readonly Dictionary<Cle, (Rect2I R, Vector2I A)> Pieces = new();
			// Par recette : lacets, variantes, classes (échelle ×100, taille vue cm), couches.
			public readonly Dictionary<string, Manifeste> Recettes = new();
			/// <summary>La recette a-t-elle des pièces à ce palier (sinon : l'ancien LOD) ?</summary>
			public bool A(string recette) => Recettes.TryGetValue(recette, out var m) && m.Presente;
		}

		internal sealed class Manifeste
		{
			public int Lacets = 1, Variantes = 1;
			public (int Echelle, float Cm)[] Classes = { (100, 0f) };
			public string[] Couches = { "" };
			public bool Presente;
			// STYLISATION ④ : nom de base des fichiers du jeu lu (`recette` ou `recette_o<o>`, SplatRangement.NomVue).
			public string Fichier;
			// FAUNE ⑤ : poses nommées (nom → variante) et teintes par couche ([couleur, ton]) du manifeste.
			public Dictionary<string, int> Poses = new();
			public Dictionary<string, (int Couleur, int Ton)> Teintes = new();
			// (palier ×2, échelle, couche, lacet, variante, planche, rect, attache) — inclinaison 0, sains.
			public readonly List<(int P2, Cle C, string Planche, Rect2I R, Vector2I A)> Entrees = new();
		}

		private static readonly Dictionary<string, Manifeste> _manifestes = new();
		private static readonly Dictionary<string, Jeu> _jeux = new();
		private static readonly HashSet<string> _rates = new();
		private static int _orientationChargee;   // vue D35 des manifestes/atlas en mémoire (STYLISATION ④)
		private static ShaderMaterial _mat;
		private static Vector2 _soleil = new(float.NaN, 0f);

		/// <summary>Mémoire vidéo des atlas vivants (octets RGBA8), comptée par BudgetCuisson.</summary>
		internal static long Octets { get; private set; }

		/// <summary>Matériau des couches en mode splat (partagé : envois regroupés).</summary>
		internal static ShaderMaterial Materiau
		{
			get
			{
				if (_mat != null) return _mat;
				_mat = new ShaderMaterial { Shader = GD.Load<Shader>(ShaderPath) };
				_mat.SetShaderParameter("lut", PaletteIndexee.Lut);
				Lisere.Inscrire(_mat);   // RETOURS F5 ③ : seules les pièces CodeVivant le portent
				return _mat;
			}
		}

		/// <summary>À appeler chaque image par les couches : pose le soleil courant et rend
		/// l'état qui, s'il change, demande un redessin (interrupteur, LUT vidée).</summary>
		internal static int Tic()
		{
			Vector2 s = PaletteIndexee.Soleil;
			if (_mat != null && !float.IsNaN(s.X) && !s.IsEqualApprox(_soleil))
			{
				_soleil = s;
				_mat.SetShaderParameter("soleil", s);
			}
			return (PlantRenderer.SplatsActifs ? 1 : 0) | PaletteIndexee.Generation << 1;
		}

		/// <summary>Couleur de SOMMET d'une pièce : n° de palette en R/G, opacité en A.</summary>
		internal static Color Code(int palette, float alpha = 1f) =>
			new((palette & 255) / 255f, (palette >> 8) / 255f, 0f, alpha);

		/// <summary>RETOURS F5 ③ (R7) : Code d'une pièce VIVANTE — `lisere` lève le bit 7 du canal
		/// B (drapeau lu par objets_sol.gdshader). Couche 0 seulement chez l'appelant : les pièces
		/// d'une bête sont cuites PAR COUCHE (rectangles distincts), la couche 0 (corps, chapeau)
		/// porte la silhouette ; liserer les autres noircirait taches et ailes.</summary>
		internal static Color CodeVivant(int palette, float alpha, bool lisere) =>
			new((palette & 255) / 255f, (palette >> 8) / 255f, lisere ? 128f / 255f : 0f, alpha);

		/// <summary>Hook LotTriangles.Encodeur : un aplat (triangle sans texture) prend la
		/// palette de sa couleur et pointe le texel plat (0, 0) — UvUni du lot.</summary>
		internal static void EncoderAplat(Vector2 p, bool uni, ref Vector2 uv, ref Color c)
		{
			if (uni) c = Code(PaletteIndexee.Palette(new Color(c.R, c.G, c.B)), c.A);
		}

		/// <summary>Le jeu `nom` (recettes données, « recette:classe » pour une seule classe) au palier `z` ; null = interrupteur coupé ou
		/// recette/planche absente (avertissement une fois) → ancien dessin. FAUNE ⑤ : `toutesVariantes`
		/// lève la réduction à une variante dès ×16 — chez la faune, une variante est une POSE (un signal).</summary>
		internal static Jeu JeuDe(string nom, string[] recettes, float z, bool toutesVariantes = false)
		{
			if (!PlantRenderer.SplatsActifs) return null;
			// PASSE PIXEL-ART ① (D145 P1) : plafond de densité, ceinture du point de vérité
			// — aucune planche > DensiteMax n'est lue ; `Poser` pose au grain du jeu.
			// STYLISATION ② : `z` est une DENSITÉ (ZoomDensite, déjà convertie par l'appelant) ;
			// on la BORNE seulement (Densite n'est plus idempotente : Densite(4) = 2).
			z = Mathf.Min(z, WorldView.DensiteMax);
			ChangerDeVue();
			if (_jeux.TryGetValue(nom, out var j) && j.Palier == z) return j;
			if (_rates.Contains(nom + "@" + z)) return null;
			if (j != null) { Octets -= j.Octets; PrecuissonFamilles.Pieces(nom, -j.Octets); j.Tex.Dispose(); _jeux.Remove(nom); }
			ulong t0 = Time.GetTicksUsec();
			j = Construire(recettes, z, toutesVariantes);
			if (j == null) { _rates.Add(nom + "@" + z); return null; }
			_jeux[nom] = j;
			Octets += j.Octets;
			PrecuissonFamilles.Pieces(nom, j.Octets);   // ventilation par famille (RAPPORT PERF ②)
			GD.Print($"[PiecesSol] {nom} ×{z} : {j.Pieces.Count} pièces, atlas {j.Taille.X}×{j.Taille.Y}, {(Time.GetTicksUsec() - t0) / 1000.0:F1} ms");
			return j;
		}

		/// <summary>Classe (échelle ×100) la plus proche, en rapport, d'une taille vue en cm.</summary>
		internal static int Classe(Jeu j, string recette, float tailleCm)
		{
			var cl = j.Recettes[recette].Classes;
			int best = cl[0].Echelle;
			float ecart = float.MaxValue;
			foreach (var (e, cm) in cl)
			{
				float d = cm > 0f ? Mathf.Abs(Mathf.Log(cm / Mathf.Max(tailleCm, 0.01f))) : 0f;
				if (d < ecart) { ecart = d; best = e; }
			}
			return best;
		}

		/// <summary>Lacet cuit le plus proche d'un ANGLE MONDE au sol (rad) : la direction projetée
		/// suit la rotation de la vue (D35), comme les feuilles des plantes.</summary>
		internal static int Lacet(Jeu j, string recette, float angleMonde) =>
			PlantRenderer.LacetEcran(WorldView.WorldToScreenOffset(Mathf.Cos(angleMonde), Mathf.Sin(angleMonde)),
				j.Recettes[recette].Lacets);

		internal static int Variante(Jeu j, string recette, uint h) => (int)(h % (uint)j.Recettes[recette].Variantes);

		/// <summary>FAUNE ⑤ : la recette a-t-elle un manifeste (sinon la couche garde son ancien dessin) ?</summary>
		internal static bool Existe(string recette) => ManifesteDe(recette) != null;

		/// <summary>FAUNE ⑤ : variante de la pose nommée (`repos`, `alerte`, `vol_a`…), 0 si absente.</summary>
		internal static int Pose(Jeu j, string recette, string nom) =>
			j.Recettes[recette].Poses.TryGetValue(nom, out int v) ? v : 0;

		/// <summary>Indice d'une couche nommée (0 si la recette n'en a qu'une).</summary>
		internal static int Couche(Jeu j, string recette, string nom) =>
			Mathf.Max(0, System.Array.IndexOf(j.Recettes[recette].Couches, nom));

		/// <summary>Pose la pièce `cle`, attache en `centre` (px canvas), dans le lot ; false si
		/// elle n'existe pas ou est vide à ce palier. ⑥ : `texelsParUnite` = texels de pièce
		/// par unité du nœud (défaut : le palier du jeu ; une pièce plafonnée à ×8 vue à ×32
		/// passe le zoom courant, la vitre météo 1 / px écran par texel) ; `miroir` = retournée
		/// gauche-droite (goutte sous un vent inverse).</summary>
		internal static bool Poser(LotTriangles lot, Jeu j, Cle cle, Vector2 centre, Color code,
			float texelsParUnite = 0f, bool miroir = false)
		{
			if (!j.Pieces.TryGetValue(cle, out var p) || p.R.Size.X <= 0) return false;
			float z = texelsParUnite > 0f ? texelsParUnite : j.Palier;
			Vector2 a = miroir ? new Vector2(p.R.Size.X - p.A.X, p.A.Y) : (Vector2)p.A;
			Vector2 coin = ((centre * z) - a).Round() / z;
			var uv = new Rect2((Vector2)p.R.Position / j.Taille, (Vector2)p.R.Size / j.Taille);
			if (miroir) uv = new Rect2(uv.Position.X + uv.Size.X, uv.Position.Y, -uv.Size.X, uv.Size.Y);
			lot.Quad(new Rect2(coin, (Vector2)p.R.Size / z), uv, code);
			return true;
		}

		/// <summary>⑥ : plus petit palier où une pièce de la recette se LIT (≥ TexelsLisibles
		/// texels de long : à ×0,5 une goutte réelle n'est qu'un point de 1 texel, la pluie
		/// disparaissait de l'écran) — son plancher ; +∞ si le manifeste manque.</summary>
		internal static float PalierLisible(string recette)
		{
			var m = ManifesteDe(recette);
			if (m == null) return float.PositiveInfinity;
			int min = int.MaxValue;
			foreach (var e in m.Entrees)
				if (Mathf.Max(e.R.Size.X, e.R.Size.Y) >= TexelsLisibles) min = Mathf.Min(min, e.P2);
			return min == int.MaxValue ? float.PositiveInfinity : min / 2f;
		}

		// --- Construction ---------------------------------------------------------------

		private static Jeu Construire(string[] recettes, float z, bool toutesVariantes)
		{
			int p2 = Mathf.RoundToInt(z * 2f);
			var jeu = new Jeu { Palier = z };
			var aCopier = new List<(Cle C, (byte[] Px, int W) Src, Rect2I R, Vector2I A)>();
			// Octets de chaque planche lus UNE fois (Image.GetData copie toute l'image : appelé par
			// pièce, il coûtait 22 s à ×32 [VM chargée, n=1]).
			var images = new Dictionary<string, (byte[] Px, int W)>();
			foreach (string nomClasse in recettes)
			{
				// « recette:classe » = une seule classe de taille (évite une planche ×32 inutile).
				string[] nc = nomClasse.Split(':');
				string r = nc[0];
				int seule = nc.Length > 1 ? nc[1].ToInt() : -1;
				var m = ManifesteDe(r);
				if (m == null) return null;
				bool uneVariante = z >= PalierUneVariante && !toutesVariantes;
				var gardees = m.Entrees.FindAll(e => e.P2 == p2 && (seule < 0 || e.C.Classe == seule)
					&& (!uneVariante || e.C.Variante == 0));
				jeu.Recettes[r] = new Manifeste { Lacets = m.Lacets, Variantes = uneVariante ? 1 : m.Variantes, Classes = m.Classes,
					Couches = m.Couches, Presente = gardees.Count > 0, Poses = m.Poses, Teintes = m.Teintes, Fichier = m.Fichier };
				foreach (var e in gardees)
				{
					string fichier = SplatRangement.Chemin($"{m.Fichier}_{e.Planche}.png");
					if (!images.TryGetValue(fichier, out var img))
					{
						var lue = SplatPlanches.LireImage(fichier);
						if (lue == null) return null;
						images[fichier] = img = (lue.GetData(), lue.GetWidth());
					}
					aCopier.Add((e.C, img, e.R, e.A));
				}
			}
			// Étagères (ordre du manifeste, déterministe) ; la 1ʳᵉ commence après le texel plat.
			int x = 1 + Jour, y = 0, hEt = 1, w = 1;
			var places = new List<Vector2I>();
			foreach (var (_, _, r, _) in aCopier)
			{
				if (x > 0 && x + r.Size.X > LargeurMax) { x = 0; y += hEt + Jour; hEt = 0; }
				places.Add(new Vector2I(x, y));
				x += r.Size.X + Jour;
				w = Mathf.Max(w, x - Jour);
				hEt = Mathf.Max(hEt, r.Size.Y);
			}
			int h = Mathf.Max(1, y + hEt);
			if (h > HauteurMax)
			{
				GD.PushWarning($"[PiecesSol] atlas ×{z} de {h} px de haut (> {HauteurMax}) : ancien dessin.");
				return null;
			}
			var rgba = new byte[w * h * 4];
			rgba[1] = CodePlat; rgba[3] = 255;   // texel (0, 0) des aplats
			for (int k = 0; k < aCopier.Count; k++)
			{
				var (cle, (s, sw), r, a) = aCopier[k];
				for (int yy = 0; yy < r.Size.Y; yy++)
					System.Array.Copy(s, ((r.Position.Y + yy) * sw + r.Position.X) * 4,
						rgba, ((places[k].Y + yy) * w + places[k].X) * 4, r.Size.X * 4);
				jeu.Pieces[cle] = (new Rect2I(places[k], r.Size), a);
			}
			jeu.Tex = ImageTexture.CreateFromImage(Image.CreateFromData(w, h, false, Image.Format.Rgba8, rgba));
			jeu.Taille = new Vector2(w, h);
			jeu.Octets = rgba.Length;
			return jeu;
		}

		// STYLISATION ④ (soleil cuit, 4 orientations de vue D35) : un seul jeu d'orientation en mémoire,
		// comme SplatPlanches.ChangerDeVue. La vue a tourné → manifestes, atlas et échecs oubliés ; les
		// couches redemandent leur jeu au redessin qui suit la rotation (RebuildWorld, signature d'orientation).
		private static void ChangerDeVue()
		{
			int o = WorldView.OrientationVue;
			if (o == _orientationChargee) return;
			_orientationChargee = o;
			foreach (var (nom, j) in _jeux) { PrecuissonFamilles.Pieces(nom, -j.Octets); j.Tex.Dispose(); }
			_jeux.Clear();
			_manifestes.Clear();
			_rates.Clear();
			Octets = 0;
		}

		// Manifeste lu une fois (pièces d'inclinaison 0, saines), null si absent. STYLISATION ④ : celui du
		// jeu de l'orientation de vue courante (`recette_o<o>` s'il est cuit, SplatRangement.NomVue).
		private static Manifeste ManifesteDe(string recette)
		{
			ChangerDeVue();
			if (_manifestes.TryGetValue(recette, out var m)) return m;
			string fichier = SplatRangement.NomVue(recette);
			string chemin = SplatRangement.Chemin(fichier + ".json");
			if (!FileAccess.FileExists(chemin))
			{
				GD.PushWarning($"[PiecesSol] manifeste absent : {chemin} (ancien dessin).");
				_manifestes[recette] = null;
				return null;
			}
			var d = Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary();
			m = new Manifeste { Lacets = d["lacets"].AsInt32(), Variantes = d["variantes"].AsInt32(), Fichier = fichier };
			if (d.TryGetValue("couches", out var cs)) m.Couches = cs.AsStringArray();
			if (d.TryGetValue("poses", out var ps))
				foreach (var kv in ps.AsGodotDictionary()) m.Poses[kv.Key.AsString()] = kv.Value.AsInt32();
			if (d.TryGetValue("teintes", out var ts))
				foreach (var kv in ts.AsGodotDictionary())
				{
					int[] t = kv.Value.AsInt32Array();
					m.Teintes[kv.Key.AsString()] = (t[0], t[1]);
				}
			if (d.TryGetValue("classes", out var cl))
			{
				var t = new List<(int, float)>();
				foreach (var v in cl.AsGodotArray())
				{
					var c = v.AsGodotDictionary();
					t.Add((Mathf.RoundToInt(c["echelle"].AsSingle() * 100f), c["taille_cm"].AsSingle()));
				}
				m.Classes = t.ToArray();
			}
			foreach (var v in d["pieces"].AsGodotArray())
			{
				var p = v.AsGodotDictionary();
				if (p["inclinaison_deg"].AsInt32() != 0 || p.ContainsKey("trou")) continue;
				int[] rc = p["rect"].AsInt32Array(), at = p["attache"].AsInt32Array();
				int couche = p.TryGetValue("couche", out var c) ? Mathf.Max(0, System.Array.IndexOf(m.Couches, c.AsString())) : 0;
				int e = p.TryGetValue("echelle", out var ec) ? Mathf.RoundToInt(ec.AsSingle() * 100f) : 100;
				var cle = new Cle(recette, e, couche, p["lacet_deg"].AsInt32(), p["variante"].AsInt32());
				m.Entrees.Add((Mathf.RoundToInt(p["palier"].AsSingle() * 2f), cle, p["planche"].AsString(),
					new Rect2I(rc[0], rc[1], rc[2], rc[3]), new Vector2I(at[0], at[1])));
			}
			_manifestes[recette] = m;
			return m;
		}
	}
}
