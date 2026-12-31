// SYMBIOSE — TapisMateriaux.cs (sprint SOL & MÉTÉO EN SPLATS ③)
// Les MATÉRIAUX DU TAPIS résidents : un jeu de planches (une par géométrie) pour le
// SEUL palier de zoom affiché. Les planches sont cuites à chaque palier (E7 : jamais
// réduire une cuisson fine), décrites par `assets/splats/tapis.json` (②).
//
// 📖 Pédagogie (analogie embarqué) : un banc de mémoire qu'on recharge selon le mode.
// Au changement de palier, le jeu suivant se DÉCODE en tâche de fond (PNG → octets,
// patron DecorLayer.Hauts.cs) pendant que l'ancien reste affiché — le palier voisin
// tient lieu de repli : son grain est simplement grossi/réduit par la caméra le temps
// de la tâche. Puis on PERMUTE ; l'ancien jeu est rendu au GPU à l'image suivante (une
// tuile peut encore le citer dans l'image en cours). Seul le tout premier jeu se
// charge sur le fil principal (rien d'autre à montrer).
//
// Mémoire : comptée dans BudgetCuisson (Octets). Déterministe (fichiers versionnés),
// purement visuel : golden non concerné.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	internal static class TapisMateriaux
	{
		/// <summary>Géométries lues par la vue (③ ; craquelé depuis ④).</summary>
		public static readonly string[] Geometries =
		{
			"terre_fine", "terre_motteuse", "sable_gravier", "herbe_rase", "feuilles_mortes",
			"paille", "brf", "aiguilles", "neige", "flanc", "craquele", "sable_fin",
		};

		// Les tores, empilés dans UNE texture à étages (`Jeu.Tores`) : l'étage d'une géométrie est son
		// rang ici, écrit à l'identique dans tapis_sol.gdshader (constantes COUCHE_…).
		// 📖 Pourquoi : une carte graphique n'a parfois que 16 prises de texture par shader, et Godot
		// en réserve aux dernières. Avec une prise par matériau, le tapis en prenait 13 : sur le PC de
		// Nico, la carte des champs tombait sur une prise de Godot, était lue BLANCHE, et tout le
		// jardin se couvrait de paille (31/12/2026). La VM a 32 prises et ne montrait rien.
		private static readonly string[] OrdreTores =
		{
			"terre_fine", "sable_gravier", "herbe_rase", "feuilles_mortes", "paille", "brf",
			"aiguilles", "neige", "craquele", "sable_fin", "terre_motteuse",
		};
		/// <summary>Étage d'une géométrie dans `Jeu.Tores`.</summary>
		public static int Couche(string geometrie) => System.Array.IndexOf(OrdreTores, geometrie);
		// Chaque géométrie reste AUSSI une texture seule (`Jeu.Tex`) : la lisière (RiviereEau) et les
		// pots, bacs et tas (StructuresSplats) les lisent une par une.

		/// <summary>Un jeu de matériaux d'un palier : textures + géométrie de la cellule
		/// (commune à tous les tores d'un palier, vérifiée à la lecture).</summary>
		public sealed class Jeu
		{
			public float Z;
			public readonly Dictionary<string, ImageTexture> Tex = new();
			public Texture2DArray Tores;
			public Vector2 Cellule, Origine, Flanc;
			public int Variantes;
			public long Octets;
		}

		// Planche, cellule, variantes et origine par (géométrie, palier) — tapis.json.
		private readonly record struct Fiche(string Planche, Vector2 Cellule, int Variantes, Vector2 Origine);
		private static Dictionary<(string, string), Fiche> _fiches;
		private static bool _lu;

		private static Jeu _courant;
		private static readonly List<Jeu> _aRendre = new();
		private static Task<Dictionary<string, Image>> _tache;
		private static float _zTache;
		private static ulong _t0;

		/// <summary>Le jeu affiché (null avant le premier Pomper).</summary>
		public static Jeu Courant => _courant;

		/// <summary>Incrémenté à chaque permutation (les tuiles reposent leurs textures).</summary>
		public static int Version { get; private set; }

		/// <summary>Octets GPU des matériaux résidents (BudgetCuisson).</summary>
		public static long Octets => _courant?.Octets ?? 0;

		/// <summary>Manifeste présent et complet pour les géométries de la vue.</summary>
		public static bool Disponible { get { Lire(); return _fiches != null; } }

		/// <summary>Chaque image : vise le palier `z`, permute quand son jeu est prêt.</summary>
		public static void Pomper(float z)
		{
			foreach (var j in _aRendre)
			{
				foreach (var t in j.Tex.Values) t.Dispose();
				j.Tores.Dispose();
			}
			_aRendre.Clear();
			if (!Disponible) return;
			if (_courant == null) { Permuter(z, Decoder(z, LireFichiers(z))); return; }
			if (_courant.Z == z) { _tache = null; return; }
			if (_tache == null || _zTache != z)
			{
				var fichiers = LireFichiers(z);
				_zTache = z;
				_t0 = Time.GetTicksUsec();
				_tache = Task.Run(() => Decoder(z, fichiers));
			}
			if (!_tache.IsCompleted) return;
			var images = _tache.Result;
			_tache = null;
			ulong pret = Time.GetTicksUsec() - _t0;
			_aRendre.Add(_courant);
			Permuter(z, images);
			GD.Print($"[TapisSol] matériaux ×{z} : {_courant.Octets / 1048576.0:F1} Mo, prêts en {pret / 1000.0:F0} ms (tâche de fond).");
		}

		// Fil principal : octets des fichiers PNG du palier (lecture rapide, ~1 Mo par planche à ×32).
		private static Dictionary<string, byte[]> LireFichiers(float z)
		{
			var res = new Dictionary<string, byte[]>();
			foreach (string g in Geometries)
				res[g] = FileAccess.GetFileAsBytes(_fiches[(g, Cle(z))].Planche);
			return res;
		}

		// Tâche de fond (ou premier jeu) : décodage PNG seul, aucun appel de rendu.
		private static Dictionary<string, Image> Decoder(float z, Dictionary<string, byte[]> fichiers)
		{
			var res = new Dictionary<string, Image>();
			foreach (var (g, o) in fichiers)
			{
				var img = new Image();
				img.LoadPngFromBuffer(o);
				if (img.GetFormat() != Image.Format.Rgba8) img.Convert(Image.Format.Rgba8);
				res[g] = img;
			}
			return res;
		}

		// Fil principal : envoi au GPU et nouvelle géométrie de cellule.
		private static void Permuter(float z, Dictionary<string, Image> images)
		{
			string cle = Cle(z);
			var tore = _fiches[("terre_fine", cle)];
			var j = new Jeu
			{
				Z = z, Cellule = tore.Cellule, Origine = tore.Origine, Variantes = tore.Variantes,
				Flanc = _fiches[("flanc", cle)].Cellule,
			};
			foreach (var (g, img) in images)
			{
				j.Tex[g] = ImageTexture.CreateFromImage(img);
				j.Octets += (long)img.GetWidth() * img.GetHeight() * 4;
			}
			var etages = new Godot.Collections.Array<Image>();
			foreach (string g in OrdreTores)
			{
				etages.Add(images[g]);
				j.Octets += (long)images[g].GetWidth() * images[g].GetHeight() * 4;
			}
			j.Tores = new Texture2DArray();
			Error err = j.Tores.CreateFromImages(etages);
			if (err != Error.Ok) GD.PushError($"[TapisSol] matériaux ×{z} non empilés ({err}) : planches de tailles différentes ?");
			_courant = j;
			Version++;
		}

		/// <summary>Clé de palier du manifeste : 0,5 → « x0_5 », 4 → « x4 ».</summary>
		private static string Cle(float z) => z < 1f ? "x0_5" : "x" + Mathf.RoundToInt(z);

		// Lecture unique du manifeste. Une géométrie ou un palier manquant, ou une cellule
		// de tore différente d'une géométrie à l'autre → tapis indisponible (repli : l'ancien
		// sol, avertissement), jamais un tapis à moitié faux.
		private static void Lire()
		{
			if (_lu) return;
			_lu = true;
			string chemin = SplatRangement.Chemin("tapis.json");
			if (!FileAccess.FileExists(chemin)) { GD.PushWarning($"[TapisSol] manifeste absent : {chemin} (ancien sol)."); return; }
			var geo = LireGeometries(chemin);
			var fiches = new Dictionary<(string, string), Fiche>();
			foreach (float z in WorldView.ZoomPaliers)
				foreach (string g in Geometries)
				{
					// PASSE PIXEL-ART ① (D145 P1) : Pomper ne vise que la densité (≤ ×8) ; les paliers
					// au-delà ne sont ni lus ni exigés (purgés au ②). Le repli ×64 ci-dessous reste.
					if (z > WorldView.DensiteMax) continue;
					if (z > 32f) { fiches[(g, Cle(z))] = FicheX64(g, fiches[(g, "x32")]); continue; }
					if (!geo.ContainsKey(g) || !geo[g].AsGodotDictionary()["paliers"].AsGodotDictionary().ContainsKey(Cle(z)))
					{
						GD.PushWarning($"[TapisSol] {g} {Cle(z)} absent du manifeste (ancien sol).");
						return;
					}
					var p = geo[g].AsGodotDictionary()["paliers"].AsGodotDictionary()[Cle(z)].AsGodotDictionary();
					var c = p["cellule_px"].AsGodotArray();
					var o = p["origine_px"].AsGodotArray();
					var f = new Fiche(SplatRangement.Chemin(p["planche"].AsString()), new Vector2((float)c[0], (float)c[1]),
						p["variantes"].AsInt32(), new Vector2((float)o[0], (float)o[1]));
					if (g != "flanc" && fiches.TryGetValue(("terre_fine", Cle(z)), out var ref_)
						&& (ref_.Cellule != f.Cellule || ref_.Variantes != f.Variantes || ref_.Origine != f.Origine))
					{
						GD.PushWarning($"[TapisSol] cellule de {g} {Cle(z)} ≠ terre fine (ancien sol).");
						return;
					}
					fiches[(g, Cle(z))] = f;
				}
			_fiches = fiches;
		}

		private static Godot.Collections.Dictionary LireGeometries(string chemin) =>
			Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary()["geometries"].AsGodotDictionary();

		// SOL & MÉTÉO ⑧ — palier ×64 (banc SYMBIOSE_X64=1 seulement) : la géométrie cuite à ×64
		// pour la scène du POC (`assets/splats_x64/tapis.json`, P = 50 cm). À défaut, la planche
		// ×32 (P = 1 m) : même cellule en px (période ½, échelle ×2), donc même tore pour le
		// shader, mais un grain moitié trop petit — repli journalisé, jamais vu dans la scène.
		private static Fiche FicheX64(string g, Fiche x32)
		{
			string chemin = SplatPlanches.DossierX64 + "tapis.json";
			var geo = FileAccess.FileExists(chemin) ? LireGeometries(chemin) : null;
			if (geo == null || !geo.ContainsKey(g))
			{
				GD.Print($"[TapisSol] ×64 : {g} non cuite, planche ×32 en repli (grain ½).");
				return x32;
			}
			var p = geo[g].AsGodotDictionary()["paliers"].AsGodotDictionary()["x64"].AsGodotDictionary();
			var c = p["cellule_px"].AsGodotArray();
			var o = p["origine_px"].AsGodotArray();
			var f = new Fiche(SplatPlanches.DossierX64 + p["planche"].AsString(), new Vector2((float)c[0], (float)c[1]),
				p["variantes"].AsInt32(), new Vector2((float)o[0], (float)o[1]));
			if (g != "flanc" && (f.Cellule != x32.Cellule || f.Variantes != x32.Variantes || f.Origine != x32.Origine))
				GD.PushWarning($"[TapisSol] ×64 : cellule de {g} ≠ ×32 (le shader n'a qu'une cellule par jeu).");
			return f;
		}
	}
}
