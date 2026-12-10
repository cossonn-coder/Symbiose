// SYMBIOSE — CielSplats.cs (sprint FENÊTRE MÉTÉO & GIROUETTE ⑤)
// CHARGEUR des pièces splat du CIEL cuites au ④ (`assets/splats/ciel/ciel_*.json` + planches) :
// cumulus, banc, lambeau, brume (2 variantes chacune), astre, halo (1 variante). L'encart du ciel
// (world/SkyVignette.cs) les compose dans sa petite image de 60×38 pixels d'art.
//
// Palier lu : ×8 (densité 8) — un texel de la planche ×8 = UN pixel d'art de l'encart, lui-même
// affiché ×4 Nearest (= le grain ×32 voulu, conception §3.5). La planche ×4 (ajoutée par
// `plafonner` à la cuisson) n'est pas lue.
//
// Format d'un texel de kit (en-tête des manifestes) : R = niveau, G = 128 | ton << 4 | orientation,
// A = posé. La teinte N'EST PAS cuite : on ne garde que le TON (0..4) par pixel ; la couleur vient
// d'une rampe choisie par la vue à la peinture (virage au plomb = changer la couleur de base,
// 0 recuisson). Les pièces du ciel sont cuites « plates » (orientation 8) : le ton est déjà éclairé.
//
// 📖 Pédagogie (embarqué) : c'est un sprite 2 bpp + palette : on stocke des INDICES de ton, la
// couleur se décide au blit. Chargé une fois (mémoïsé), jamais relu.
//
// Déterministe (fichiers versionnés), purement visuel : golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal static class CielSplats
	{
		/// <summary>Une pièce : tons par pixel (255 = vide), taille, attache (px de la pièce).</summary>
		internal sealed class Piece
		{
			public byte[] Tons;
			public int W, H, AttX, AttY;
		}

		public const byte Vide = 255;
		private static readonly Dictionary<string, Piece[]> _pieces = new();

		/// <summary>Variantes de la recette `ciel_<forme>` au palier ×8 ; tableau vide si non cuite
		/// (l'encart peint alors son fond seul — jamais d'aplat de remplacement mêlé aux splats).</summary>
		internal static Piece[] De(string forme)
		{
			string recette = "ciel_" + forme;
			if (_pieces.TryGetValue(recette, out var p)) return p;
			p = Charger(recette);
			_pieces[recette] = p;
			return p;
		}

		private static Piece[] Charger(string recette)
		{
			string chemin = SplatRangement.Chemin(recette + ".json");
			if (!FileAccess.FileExists(chemin)) return System.Array.Empty<Piece>();
			var man = Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary();
			var planches = man["planches"].AsGodotDictionary();
			if (!planches.ContainsKey("x8")) return System.Array.Empty<Piece>();
			var img = SplatPlanches.LireImage(SplatRangement.Chemin(planches["x8"].AsString()));
			if (img == null) return System.Array.Empty<Piece>();
			int lw = img.GetWidth();
			byte[] src = img.GetData();
			var liste = new SortedDictionary<int, Piece>();   // par n° de variante
			foreach (var ev in man["pieces"].AsGodotArray())
			{
				var e = ev.AsGodotDictionary();
				if (e["palier"].AsInt32() != 8) continue;
				var r = e["rect"].AsInt32Array();
				var a = e["attache"].AsInt32Array();
				var pc = new Piece { W = r[2], H = r[3], AttX = a[0], AttY = a[1], Tons = new byte[r[2] * r[3]] };
				for (int y = 0; y < pc.H; y++)
					for (int x = 0; x < pc.W; x++)
					{
						int q = ((r[1] + y) * lw + r[0] + x) * 4;
						pc.Tons[y * pc.W + x] = src[q + 3] < 128 ? Vide
							: (byte)Mathf.Min(4, (src[q + 1] >> 4) & 7);
					}
				liste[e["variante"].AsInt32()] = pc;
			}
			var res = new Piece[liste.Count];
			liste.Values.CopyTo(res, 0);
			return res;
		}
	}
}
