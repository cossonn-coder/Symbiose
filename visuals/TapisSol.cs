// SYMBIOSE — TapisSol.cs (sprint SOL & MÉTÉO EN SPLATS ③)
// La CARTE DES CHAMPS de chaque tuile et son MATÉRIAU de tapis (tapis_sol.gdshader).
// Le dessus des plots devient un tapis de matériaux pavables au pixel natif du palier
// (TapisMateriaux) ; ce qui les mêle vient du snapshot, LU ici, jamais recalculé :
//   · `couverture` + l'agrégat des petites plantes (WorldView.Tapis.cs) → tapis vert ;
//   · `litiere` (feuilles, fruits, fleurs tombés) → litière fine ; l'herbe sèche et le bois
//     n'y peignent RIEN (DEC-65 : la terre avait l'air paillée), leurs objets les montrent ;
//   · `paillage` (profondeur, nature) → paillis de sa géométrie ;
//   · `temperature[tile].snow` (un scalaire par tuile) → neige (uniform) ;
//   · ④ eau, marais, berge, sol sec → 3ᵉ carte `carte_e` (TapisSol.Eau.cs).
//
// 📖 La carte = DEUX petites images d'1 texel par plot :
//   · carte_q (filtrée) : quantités 0..1 (R couverture, G litière, B paillis,
//     A terre mouillée : TapisSol.Eau.cs). Le filtrage bilinéaire fond un plot dans
//     l'autre → avec le seuil par hauteur du shader, les bords deviennent organiques
//     au lieu de suivre le losange ;
//   · carte_c (au plus proche) : catégories (RG n° de palette du tapis vert = teinte
//     de l'espèce dominante comme CouvertureLayer la calcule ; B tissu ; A nature).
// Réécrites seulement quand un bloc du snapshot arrive ET que leurs octets changent
// (comparaison) — jamais par image (mémoire « pas de recalcul dans un tick »).
//
// INTERRUPTEUR : Maj+F11 / SYMBIOSE_SPLATS=0 (PlantRenderer.SplatsActifs) → l'ancien
// sol (SolTexture) et les anciennes couches, intacts. Les couches fusionnées (couverture,
// litière en amas, paillis, neige) gardent leurs données (picking, info-bulle).
// Déterministe, purement visuel : golden non concerné.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class TapisSol : Node
	{
		private const string ShaderPath = "res://visuals/tapis_sol.gdshader";
		private static Shader _shader;

		/// <summary>Le tapis peint le sol (splats allumés et manifeste complet).</summary>
		public static bool Actif => PlantRenderer.SplatsActifs && TapisMateriaux.Disponible;

		/// <summary>Index des tissus de litière et des natures de paillis (carte_c B / A).</summary>
		public static readonly string[] Tissus = { "feuille", "fleur", "herbace", "fruit", "bois" };
		public static readonly string[] Natures = { "paille", "brf", "aiguilles", "feuilles" };

		// Quantité plancher d'une présence : même une trace se lit (philo #5), sur les bosses.
		private const float PlancherLitiere = 0.25f, PlancherPaillis = 0.3f, PlancherPetites = 0.55f;

		// Feuilles mortes : masse de feuilles qui fait un tapis plein (LeafLitterLayer.MasseRef) et
		// part du sol qu'il couvre alors ; sans plancher, trois feuilles d'été restent trois feuilles.
		private const float MasseFeuilles = 0.20f, PartFeuilles = 0.5f;
		// Sous cette masse, un reste de fruits ou de fleurs n'est plus qu'un souvenir : terre nue.
		private const float MasseTrace = 0.15f;

		private sealed partial class Tuile
		{
			public string Sol;
			public Vector2 Origine;
			public int Rows, Cols;
			public ShaderMaterial Mat;
			public float[] Cov, Pet, Lit, Pail;
			public Color[] Teinte;
			public byte[] Tissu, Nature;
			public float Neige;
			public byte[] Q, C;
			public ImageTexture TexQ, TexC;
		}

		private readonly Dictionary<string, Tuile> _tuiles = new();
		private bool _sale;
		private int _version = -1, _gen = -1, _orient = -1;
		private bool _palettesSales;
		private Vector2 _soleil = new(float.NaN, 0f);
		private int _ecritures;
		/// <summary>Dernière réécriture des cartes (ms) et nombre de tuiles réécrites.</summary>
		public double DerniereMs { get; private set; }
		public int DernieresTuiles { get; private set; }

		/// <summary>Matériau d'une tuile (créé une fois, réutilisé à chaque rotation).</summary>
		public ShaderMaterial Materiau(string id, string sol, Vector2 origine, int rows, int cols)
		{
			if (_tuiles.TryGetValue(id, out var t) && t.Rows == rows && t.Cols == cols && t.Sol == sol)
			{ t.Origine = origine; t.Mat.SetShaderParameter("origine_cm", origine); return t.Mat; }
			_shader ??= GD.Load<Shader>(ShaderPath);
			int n = rows * cols;
			t = new Tuile
			{
				Sol = sol, Origine = origine, Rows = rows, Cols = cols, Mat = new ShaderMaterial { Shader = _shader },
				Cov = new float[n], Pet = new float[n], Lit = new float[n], Pail = new float[n],
				Teinte = new Color[n], Tissu = new byte[n], Nature = new byte[n], Mouille = new bool[n],
			};
			t.Mat.SetShaderParameter("origine_cm", origine);
			t.Mat.SetShaderParameter("taille_plots", new Vector2(cols, rows));
			_tuiles[id] = t;
			_version = -1; _sale = true; _palettesSales = true;   // textures, palettes, cartes à poser
			_saleEau = true;   // ④ : carte de l'eau posée même vide (sinon l'échantillonneur lit du blanc)
			return t.Mat;
		}

		// --- Données du snapshot (mêmes formats que les anciennes couches) ----------

		public void SetCouverture(GDict bloc) => Lire(bloc, t => System.Array.Clear(t.Cov), (t, i, e) =>
			t.Cov[i] = Mathf.Clamp((float)e[2].AsDouble(), 0f, 1f));

		public void SetLitiere(GDict bloc) => Lire(bloc, t => System.Array.Clear(t.Lit), (t, i, e) =>
		{
			// [r, c, tissu dominant, masse, …, masse de feuilles (index 8), …].
			// DEC-65 : les tiges sèches et le bois mort, tissus dominants de presque tout le jardin
			// en été, teintaient la terre de jaune paille ou d'ocre et noyaient les fentes. Ils
			// gardent leurs OBJETS (StrawLitterLayer, DeadWoodLayer) ; la terre reste de la terre.
			string tissu = e[2].AsString();
			if (tissu is "herbace" or "bois") return;
			float masse = (float)e[3].AsDouble();
			if (tissu == "feuille" && e.Count > 8)
				t.Lit[i] = PartFeuilles * Mathf.Clamp((float)e[8].AsDouble() / MasseFeuilles, 0f, 1f);
			else if (masse >= MasseTrace)   // saturation comme LitterLayer (MasseRef 2,5)
				t.Lit[i] = PlancherLitiere + (1f - PlancherLitiere) * Mathf.Clamp(masse / 2.5f, 0f, 1f);
			t.Tissu[i] = (byte)Index(Tissus, tissu);
		});

		public void SetPaillage(GDict bloc) => Lire(bloc, t => System.Array.Clear(t.Pail), (t, i, e) =>
		{
			// [r, c, profondeur, nature].
			float d = Mathf.Clamp((float)e[2].AsDouble(), 0f, 1f);
			t.Pail[i] = d > 0f ? PlancherPaillis + (1f - PlancherPaillis) * d : 0f;
			t.Nature[i] = (byte)Index(Natures, e[3].AsString());
		});

		/// <summary>Bloc `temperature` : `snow` par tuile (uniform, pas de carte).</summary>
		public void SetNeige(GDict temperature)
		{
			// RETOURS F5 ③ (idée du stash « pixelart④ ») : une tuile hors du bloc (les allées,
			// non simulées) prend le plus épais manteau des tuiles — la neige ne s'arrête pas
			// au bord du gravier.
			float max = 0f;
			foreach (var kv in temperature)
			{
				var td = kv.Value.AsGodotDictionary();
				if (td.ContainsKey("snow")) max = Mathf.Max(max, Mathf.Clamp((float)td["snow"].AsDouble(), 0f, 1f));
			}
			foreach (var (id, t) in _tuiles)
			{
				float s = max;
				if (temperature.ContainsKey(id))
				{
					var td = temperature[id].AsGodotDictionary();
					s = td.ContainsKey("snow") ? Mathf.Clamp((float)td["snow"].AsDouble(), 0f, 1f) : 0f;
				}
				if (s != t.Neige) { t.Neige = s; t.Mat.SetShaderParameter("neige", s); }
			}
		}

		/// <summary>Agrégat des petites plantes par plot (WorldView.Tapis.cs).</summary>
		public void SetPetites(List<CouvertureLayer.Petites> petites)
		{
			foreach (var t in _tuiles.Values) System.Array.Clear(t.Pet);
			foreach (var p in petites)
			{
				if (!_tuiles.TryGetValue(p.Tile, out var t) || p.R < 0 || p.R >= t.Rows || p.C < 0 || p.C >= t.Cols) continue;
				int i = p.R * t.Cols + p.C;
				t.Pet[i] = Mathf.Max(p.Fraction, PlancherPetites);
				t.Teinte[i] = p.Teinte;
			}
			_sale = true;
		}

		// Bloc creux par tuile `[[r, c, …], …]` : vide la grille du champ puis la remplit.
		private void Lire(GDict bloc, System.Action<Tuile> vider, System.Action<Tuile, int, Godot.Collections.Array> poser)
		{
			foreach (var t in _tuiles.Values) vider(t);
			foreach (var kv in bloc)
			{
				if (!_tuiles.TryGetValue(kv.Key.AsString(), out var t)) continue;
				foreach (var pv in kv.Value.AsGodotArray())
				{
					var e = pv.AsGodotArray();
					int r = e[0].AsInt32(), c = e[1].AsInt32();
					if (r >= 0 && r < t.Rows && c >= 0 && c < t.Cols) poser(t, r * t.Cols + c, e);
				}
			}
			_sale = true;
		}

		private static int Index(string[] noms, string nom)
		{
			int i = System.Array.IndexOf(noms, nom);
			return i < 0 ? noms.Length : i;   // inconnu = dernier index (palette de repli)
		}

		// --- Chaque image : palier, soleil, rotation, cartes salies ------------------

		public override void _Process(double delta)
		{
			if (!Actif || _tuiles.Count == 0) return;
			TapisMateriaux.Pomper(WorldView.ZoomDensite);
			if (_version != TapisMateriaux.Version) PoserMateriaux();
			if (_gen != PaletteIndexee.Generation || _palettesSales)
			{
				_gen = PaletteIndexee.Generation; _palettesSales = false; _sale = true;
				PoserPalettes();
			}
			Vector2 s = PaletteIndexee.Soleil;
			if (!float.IsNaN(s.X) && !s.IsEqualApprox(_soleil)) { _soleil = s; Partout("soleil", s); }
			if (_orient != WorldView.OrientationVue) { _orient = WorldView.OrientationVue; Partout("orientation", _orient); }
			if (_sale) EcrireCartes();
			MajCiel();                          // ④ : pluie (ronds d'impact)
			if (_saleEau) EcrireCartesEau();    // ④ : flaque, marais, sec, berge
		}

		private void Partout(string nom, Variant v)
		{
			foreach (var t in _tuiles.Values) t.Mat.SetShaderParameter(nom, v);
		}

		// Nouveau jeu de matériaux (palier) : textures et géométrie de cellule sur chaque tuile.
		private void PoserMateriaux()
		{
			var j = TapisMateriaux.Courant;
			if (j == null) return;
			_version = TapisMateriaux.Version;
			Partout("z_mat", j.Z);
			Partout("cellule", j.Cellule);
			Partout("origine_px", j.Origine);
			Partout("variantes", j.Variantes);
			Partout("flanc_taille", j.Flanc);
			Partout("lut", PaletteIndexee.Lut);
			foreach (var (u, g) in new[] { ("mat_herbe", "herbe_rase"), ("mat_litiere", "feuilles_mortes"),
				("mat_paille", "paille"), ("mat_brf", "brf"), ("mat_aiguilles", "aiguilles"),
				("mat_neige", "neige"), ("mat_flanc", "flanc"), ("mat_craquele", "craquele") })
				Partout(u, j.Tex[g]);
			foreach (var t in _tuiles.Values) t.Mat.SetShaderParameter("mat_terre", j.Tex[GeometrieSol(t.Sol)]);
		}

		/// <summary>E5 : une géométrie par famille de sol, la palette fait la teinte.
		/// RETOURS F5 ③ (D146 c) : la terre NUE est de la terre FINE (la motteuse la faisait
		/// paraître paillée partout ; elle reste au compost et aux pots) ; les allées
		/// (WorldView.PoserAllees) sont du gravier (géométrie sable_gravier, palette pierre).</summary>
		private static string GeometrieSol(string sol) => sol switch
		{
			"sable" or WorldView.SolAllee => "sable_gravier",
			_ => "terre_fine",
		};

		// Palettes par tuile (LUT neuve ou tuile neuve) : sol, tissus, natures, neige.
		private void PoserPalettes()
		{
			var lit = new int[Tissus.Length + 1];
			var litMouillee = new int[Tissus.Length + 1];
			for (int i = 0; i <= Tissus.Length; i++)
			{
				Color tissu = LitterLayer.CouleurTissu(i < Tissus.Length ? Tissus[i] : "");
				lit[i] = PaletteIndexee.Palette(tissu);
				litMouillee[i] = PaletteIndexee.Palette(tissu.Darkened(OmbreMouille));
			}
			var pail = new int[Natures.Length + 1];
			for (int i = 0; i <= Natures.Length; i++)
				pail[i] = PaletteIndexee.Palette(MulchLayer.CouleurNature(i < Natures.Length ? Natures[i] : ""));
			int neige = PaletteIndexee.PaletteNommee("lisiere_neige");
			Partout("pal_litiere", lit);
			Partout("pal_litiere_mouillee", litMouillee);
			Partout("pal_paillis", pail);
			Partout("pal_neige", neige);
			foreach (var t in _tuiles.Values)
				t.Mat.SetShaderParameter("pal_terre", t.Sol == WorldView.SolAllee
					? PaletteIndexee.PaletteNommee("pierre")   // allées : gravier gris chaud (RETOURS F5 ③)
					: PaletteTerre(t.Sol, "nue"));
			PoserPalettesEau();   // ④ : sol sec, tourbe, vase, eau
		}

		// Réécrit les cartes dont les octets ont changé (mesuré : DerniereMs).
		private void EcrireCartes()
		{
			_sale = false;
			ulong t0 = Time.GetTicksUsec();
			int defaut = PaletteIndexee.Palette(CouvertureLayer.CouleurTapis);
			int n = 0, nCov = 0, nLit = 0, nPail = 0;
			foreach (var t in _tuiles.Values)
			{
				int np = t.Rows * t.Cols;
				var q = new byte[np * 4];
				var c = new byte[np * 4];
				for (int i = 0; i < np; i++)
				{
					float cov = Mathf.Clamp(t.Cov[i] + t.Pet[i], 0f, 1f);
					if (cov > 0f) nCov++;
					if (t.Lit[i] > 0f) nLit++;
					if (t.Pail[i] > 0f) nPail++;
					int pal = t.Pet[i] > 0f ? PaletteIndexee.Palette(t.Teinte[i]) : defaut;
					q[i * 4] = Octet(cov); q[i * 4 + 1] = Octet(t.Lit[i]); q[i * 4 + 2] = Octet(t.Pail[i]);
					q[i * 4 + 3] = t.Mouille[i] ? (byte)255 : (byte)0;
					c[i * 4] = (byte)(pal & 255); c[i * 4 + 1] = (byte)(pal >> 8); c[i * 4 + 2] = t.Tissu[i]; c[i * 4 + 3] = t.Nature[i];
				}
				if (t.TexQ != null && Egaux(q, t.Q) && Egaux(c, t.C)) continue;
				t.Q = q; t.C = c;
				t.TexQ = Envoyer(t.TexQ, q, t.Cols, t.Rows);
				t.TexC = Envoyer(t.TexC, c, t.Cols, t.Rows);
				t.Mat.SetShaderParameter("carte_q", t.TexQ);
				t.Mat.SetShaderParameter("carte_c", t.TexC);
				n++;
			}
			DerniereMs = (Time.GetTicksUsec() - t0) / 1000.0;
			DernieresTuiles = n;
			if (n > 0 && _ecritures++ < 6)
				GD.Print($"[TapisSol] cartes réécrites : {n}/{_tuiles.Count} tuiles en {DerniereMs:F2} ms"
					+ $" (plots : tapis vert {nCov}, litière {nLit}, paillis {nPail}).");
		}

		private static ImageTexture Envoyer(ImageTexture tex, byte[] o, int w, int h)
		{
			var img = Image.CreateFromData(w, h, false, Image.Format.Rgba8, o);
			if (tex == null) return ImageTexture.CreateFromImage(img);
			tex.Update(img);
			return tex;
		}

		private static bool Egaux(byte[] a, byte[] b) =>
			b != null && System.MemoryExtensions.SequenceEqual(new System.ReadOnlySpan<byte>(a), b);
		private static byte Octet(float v) => (byte)Mathf.Clamp(Mathf.RoundToInt(v * 255f), 0, 255);
	}
}
