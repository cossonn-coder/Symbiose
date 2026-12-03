// SYMBIOSE — MaisonSplats.cs (sprint STRUCTURES & MAISON EN SPLATS ⑤, conception §3.2-3.3)
// CHARGEUR de la maison en splats : les MATÉRIAUX PAVÉS cuits au ③ (maison.json : moellons,
// chaînage, essentage, ardoise du toit) et les PIÈCES (fenêtre, porte, lucarne, cheminée, faîtage),
// au palier affiché. Le dessin (où poser quoi) vit dans HouseNode.Splats.cs ; ce fichier ne fait
// que servir des textures et des teintes.
//
//  • MATÉRIAUX : une CELLULE (cadre × face × variante) = une petite texture, découpée de la planche
//    du palier. Le shader objets_sol replie le texel (modulo) → la cellule se pave en UV continus,
//    sans couture, quelle que soit la taille du mur (dimensions lues au moteur).
//  • COUCHES : un texel de matériau porte son n° de couche en B (granite / granite roux / chaux…).
//    Au lieu de dédoubler la texture par couche, le SOMMET dit quelle couche il peint (octet B de la
//    couleur de sommet = couche + 1, cf. objets_sol.gdshader) : on pose le même polygone une fois par
//    couche, chacun dans sa palette.
//  • PIÈCES : un jeu PiecesSol par pièce (à ×32 une fenêtre seule fait 2 002 × 15 011 px : toutes
//    ensemble dépasseraient la hauteur GPU). Pièce non cuite au palier (lucarne ×32, ③) → la pièce du
//    palier en dessous, texels doublés (repli S9 : jamais d'aplat mêlé aux splats).
//
// 📖 Pédagogie (embarqué) : une texture repliée, c'est un tampon circulaire en 2D — l'adresse
// (col, rangée) est prise modulo la taille, le motif se répète sans qu'on recopie un octet.
//
// Déterministe (fichiers versionnés, aucun hasard), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal static class MaisonSplats
	{
		internal const string Moellons = "maison_mur_moellons", Chainage = "maison_mur_chainage",
			Essentage = "maison_mur_essentage", Toit = "maison_toit_ardoise";
		private static readonly string[] Materiaux = { Moellons, Chainage, Essentage, Toit };

		/// <summary>Une cellule pavable : texture repliée, taille (texels), couches de la palette.</summary>
		internal sealed class Cellule
		{
			public ImageTexture Tex;
			public Vector2 Taille;
			public string[] Couches;
		}

		// Cellules du palier vivant : « matériau|cadre|face|variante » → cellule.
		private static readonly Dictionary<string, Cellule> _cellules = new();
		private static readonly Dictionary<string, int> _variantes = new();
		private static float _palier = float.NaN;
		private static bool _complet;
		private static GDict _manifeste;

		/// <summary>Mémoire vidéo des cellules vivantes (octets RGBA8), comptée par BudgetCuisson.</summary>
		internal static long Octets { get; private set; }

		/// <summary>Les 4 matériaux sont-ils servis au palier `z` (chargés au besoin) ? false =
		/// interrupteur coupé ou planche absente → l'appelant garde l'ancien dessin.</summary>
		internal static bool Charger(float z)
		{
			if (!PlantRenderer.SplatsActifs) return false;
			if (z == _palier) return _complet;
			Vider();
			_palier = z;
			ulong t0 = Time.GetTicksUsec();
			_complet = true;
			foreach (string m in Materiaux) _complet &= ChargerMateriau(m, z);
			if (!_complet) Vider();
			_palier = z;
			GD.Print($"[MaisonSplats] matériaux ×{z} : {(_complet ? "servis" : "absents (ancien dessin)")}, "
				+ $"{_cellules.Count} cellules, {Octets / 1048576f:F1} Mo, {(Time.GetTicksUsec() - t0) / 1000.0:F1} ms");
			return _complet;
		}

		/// <summary>Cellule d'un matériau chargé ; variante prise modulo leur nombre au palier.</summary>
		internal static Cellule De(string materiau, string cadre, string face, int variante = 0) =>
			_cellules[$"{materiau}|{cadre}|{face}|{variante % Variantes(materiau)}"];

		internal static int Variantes(string materiau) => _variantes[materiau];

		/// <summary>Code de SOMMET d'une couche de matériau : palette de sa teinte en R/G, filtre de
		/// couche en B (n° + 1 : le shader ne garde que les texels de cette couche).</summary>
		internal static Color CodeCouche(string couche, int indice)
		{
			Color c = StructuresSplats.Code(Teinte(couche));
			c.B = (indice + 1) / 255f;
			return c;
		}

		/// <summary>Teinte de base d'une couche cuite (couleurs de l'ancien dessin, Palette16).</summary>
		internal static Color Teinte(string couche) => couche switch
		{
			"granite" => Palette16.GraniteMur,
			"granite_roux" => Palette16.GraniteRoux,
			"granite_clair" => Palette16.GraniteClair,
			"chaux" => Palette16.JointChaux,
			"ardoise" => Palette16.Ardoise,
			"brique" => Palette16.BriqueOrange,
			"menuiserie" => Palette16.MenuiserieSombre,
			"vitre" => Palette16.VitreSombre,
			_ => Palette16.GraniteMur,
		};

		// --- Pièces ---------------------------------------------------------------------------

		/// <summary>Jeu de la pièce `recette` (maison_fenetre…) et ses texels par unité de canvas :
		/// le palier affiché, sinon le palier en dessous (texels doublés) ; Jeu null = pas de pièce.</summary>
		internal static (PiecesSol.Jeu J, float Tpu) Piece(string recette)
		{
			float z = WorldView.ZoomDensite;
			// Planche du palier non cuite (lucarne ×32) : droit au repli, sans avertissement de lecture.
			bool cuite = FileAccess.FileExists($"{SplatPlanches.Dossier}{recette}_{(z < 1f ? "x0_5" : "x" + Mathf.RoundToInt(z))}.png");
			var j = cuite ? PiecesSol.JeuDe(recette, new[] { recette }, z, true) : null;
			if (j != null && j.A(recette)) return (j, z);
			if (z < 1f) return (null, z);
			j = PiecesSol.JeuDe(recette + "@repli", new[] { recette }, z / 2f, true);
			return j != null && j.A(recette) ? (j, z / 2f) : (null, z);
		}

		/// <summary>Pose toutes les couches de la pièce, pose `gauche` ou `droite`, attache en `centre`.</summary>
		internal static void PoserPiece(LotTriangles lot, (PiecesSol.Jeu J, float Tpu) p, string recette,
			string pose, Vector2 centre)
		{
			var m = p.J.Recettes[recette];
			int v = PiecesSol.Pose(p.J, recette, pose);
			for (int c = 0; c < m.Couches.Length; c++)
				PiecesSol.Poser(lot, p.J, new PiecesSol.Cle(recette, 100, c, 0, v), centre,
					StructuresSplats.Code(Teinte(m.Couches[c])), p.Tpu);
		}

		/// <summary>Cote `notes.dims_cm.<cle>` d'une pièce de la maison (cuisson ③).</summary>
		internal static float Dim(string recette, string cle) => StructuresSplats.Dim(recette, cle);

		// --- Chargement -----------------------------------------------------------------------

		private static bool ChargerMateriau(string nom, float z)
		{
			if (_manifeste == null)
			{
				string chemin = SplatPlanches.Dossier + "maison.json";
				if (!FileAccess.FileExists(chemin)) return false;
				_manifeste = Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary()["materiaux"].AsGodotDictionary();
			}
			if (!_manifeste.ContainsKey(nom)) return false;
			var mat = _manifeste[nom].AsGodotDictionary();
			var paliers = mat["paliers"].AsGodotDictionary();
			string cle = z < 1f ? "x0_5" : "x" + Mathf.RoundToInt(z);
			if (!paliers.ContainsKey(cle)) return false;
			var p = paliers[cle].AsGodotDictionary();
			var img = SplatPlanches.LireImage(SplatPlanches.Dossier + p["planche"].AsString());
			if (img == null) return false;
			int w = p["cellule_w"].AsInt32(), nv = p["variantes"].AsInt32();
			string[] couches = mat["couches"].AsStringArray();
			_variantes[nom] = nv;
			foreach (var cv in p["cellules"].AsGodotArray())
			{
				var c = cv.AsGodotDictionary();
				int y = c["y"].AsInt32(), h = c["h"].AsInt32();
				for (int v = 0; v < nv; v++)
				{
					var region = img.GetRegion(new Rect2I(v * w, y, w, h));
					_cellules[$"{nom}|{c["cadre"].AsString()}|{c["face"].AsString()}|{v}"] = new Cellule
					{
						Tex = ImageTexture.CreateFromImage(region), Taille = new Vector2(w, h), Couches = couches,
					};
					Octets += (long)w * h * 4;
				}
			}
			return true;
		}

		private static void Vider()
		{
			foreach (var c in _cellules.Values) c.Tex.Dispose();
			_cellules.Clear();
			_variantes.Clear();
			Octets = 0;
			_palier = float.NaN;
			_complet = false;
		}
	}
}
