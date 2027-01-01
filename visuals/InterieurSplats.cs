// SYMBIOSE — InterieurSplats.cs (sprint INTÉRIEUR APPENTIS ④, D166)
// CHARGEUR des pièces splat des INTÉRIEURS cuites aux ②③ (`assets/splats/interieur/interieur_*.json`
// + planches `*_x2_66.png`) : décor de la pièce en panneaux, outils debout de face, stock (fagots,
// osier, bois mêlé, feuilles, objets d'étagère). La pièce (world/PieceInterieure.cs) les compose
// dans son image de 480 × 270 pixels d'art.
//
// Palier lu : celui de la cuisson (2,66) — un texel de la planche = UN pixel d'art, affiché ×4
// Nearest par la pièce (patron visuals/CielSplats.cs, qui lit le ×8 du ciel).
//
// Format d'un texel (en-tête des manifestes) : G = 128 | ton << 4 | orientation, A = posé. Les
// intérieurs sont cuits au SOLEIL FIXE (`recette.soleilFixe`) : orientation 8 partout (« plate »,
// vérifié au ④ sur décor, bêche et fagots), le ton est déjà éclairé → on garde le TON seul (0..4).
// La couleur vient d'une rampe choisie par la vue PAR COUCHE (rouille, vert/sec = changer la base).
//
// 📖 Pédagogie (embarqué) : sprite 3 bpp + palette par couche. Une pose (= `variante`) a une pièce
// PAR COUCHE, toutes à la même attache. Chargé une fois (mémoïsé), jamais relu.
//
// Déterministe (fichiers versionnés), purement visuel : golden non concerné.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal static class InterieurSplats
	{
		public const byte Vide = 255;

		/// <summary>Une pièce (une couche d'une pose) : tons par pixel (255 = vide), taille, attache.</summary>
		internal sealed class Piece
		{
			public string Couche;
			public byte[] Tons;
			public int W, H, AttX, AttY;
		}

		/// <summary>Une recette : ses poses (nom → pièces par couche, dans l'ordre du manifeste) et ses notes.</summary>
		internal sealed class Recette
		{
			public readonly Dictionary<string, List<Piece>> Poses = new();
			public GDict Notes;

			/// <summary>PERSPECTIVE ④ (D185) : pixel d'art où poser l'attache de `pose`. Un objet cuit À SA
			/// PLACE la porte dans `notes.ancre_px` : [x, y] pour toute la recette, ou un dictionnaire
			/// pose → [x, y]. null si la recette n'en a pas (cuissons de face, D166).</summary>
			public Vector2I? Ancre(string pose)
			{
				if (Notes == null || !Notes.ContainsKey("ancre_px")) return null;
				var a = Notes["ancre_px"];
				if (a.VariantType == Variant.Type.Dictionary)
				{
					var d = a.AsGodotDictionary();
					if (!d.ContainsKey(pose)) return null;
					a = d[pose];
				}
				var p = a.AsInt32Array();
				return new Vector2I(p[0], p[1]);
			}
		}

		private static readonly Dictionary<string, Recette> _cache = new();

		/// <summary>La recette `nom` (ex. `interieur_fagot`), ou null si non cuite / illisible
		/// (la pièce n'en dessine alors rien — jamais d'aplat de remplacement).</summary>
		internal static Recette De(string nom)
		{
			if (_cache.TryGetValue(nom, out var r)) return r;
			r = Charger(nom);
			_cache[nom] = r;
			if (r == null) GD.PushWarning($"[InterieurSplats] recette absente : {nom}");
			return r;
		}

		private static Recette Charger(string nom)
		{
			string chemin = SplatRangement.Chemin(nom + ".json");
			if (!FileAccess.FileExists(chemin)) return null;
			var man = Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary();
			var planches = man["planches"].AsGodotDictionary();
			// Octets de chaque planche, copiés UNE fois : GetData() recopie toute l'image à chaque appel.
			var images = new Dictionary<string, (byte[] src, int largeur)>();
			var nomsPose = new Dictionary<int, string>();
			foreach (var kv in man["poses"].AsGodotDictionary()) nomsPose[kv.Value.AsInt32()] = kv.Key.AsString();
			var rec = new Recette { Notes = man.ContainsKey("notes") ? man["notes"].AsGodotDictionary() : new GDict() };
			foreach (var ev in man["pieces"].AsGodotArray())
			{
				var e = ev.AsGodotDictionary();
				var rc = e["rect"].AsInt32Array();
				if (rc[2] == 0 || rc[3] == 0) continue;   // couche vide pour cette pose
				string pl = e["planche"].AsString();
				if (!images.TryGetValue(pl, out var im))
				{
					var img = SplatPlanches.LireImage(SplatRangement.Chemin(planches[pl].AsString()));
					if (img == null) return null;
					images[pl] = im = (img.GetData(), img.GetWidth());
				}
				if (!nomsPose.TryGetValue(e["variante"].AsInt32(), out string pose)) continue;
				var a = e["attache"].AsInt32Array();
				var pc = new Piece { Couche = e["couche"].AsString(), W = rc[2], H = rc[3], AttX = a[0], AttY = a[1] };
				pc.Tons = new byte[pc.W * pc.H];
				var (src, lw) = im;
				for (int y = 0; y < pc.H; y++)
					for (int x = 0; x < pc.W; x++)
					{
						int q = ((rc[1] + y) * lw + rc[0] + x) * 4;
						pc.Tons[y * pc.W + x] = src[q + 3] < 128 ? Vide : (byte)Mathf.Min(4, (src[q + 1] >> 4) & 7);
					}
				if (!rec.Poses.TryGetValue(pose, out var l)) rec.Poses[pose] = l = new List<Piece>();
				l.Add(pc);
			}
			return rec;
		}
	}
}
