// SYMBIOSE — StructuresSplats.cs (sprint STRUCTURES & MAISON EN SPLATS ④, conception §3.3)
// ATELIER COMMUN des cinq adaptateurs `*.Splats.cs` des petites structures (bac à compost, pile,
// ruche, pot, bac de culture, supports, habitat d'auxiliaires, voile, ombrière). Les nœuds gardent
// TOUTE leur logique (jauges, règles de seuil, faces) ; seule leur IMAGE vient d'ici : pièces cuites
// aux ①② (tools/splat/recettes/structure_*.js), lues en palette indexée par objets_sol.gdshader
// (soleil réel), comme les objets épars du sol (PiecesSol).
//
//  • ÉTATS, pas variantes : une variante d'une recette de structure est un ÉTAT choisi par la vue
//    (hausse/toit, godet/grand, paroi gauche/droite) → jeux construits « toutes variantes ».
//  • OBLIQUES : une pièce allongée (rondin, chevron, paroi) est cuite dans les deux sens écran ;
//    `Oblique` choisit celle de l'axe MONDE projeté (rotation D35, comme les faces actuelles).
//  • BOIS SCIÉ (S5) : la bande `piquet` (bois_scie.js) recopiée dans une petite texture, ton cuit
//    gardé, orientation PLATE remplacée par la FACE (moitié gauche = face sud, droite = face est :
//    proposition ① a) → le fût est un ruban vertical coupé à la hauteur du moteur, sans étirement.
//  • PAVÉS (voile, filet, surface de compost/substrat) : un matériau du tapis posé en UV continus
//    (le shader replie le texel) → le motif ne se coupe jamais d'un plot à l'autre.
//  • PASSES : la peinture suit l'ordre d'appel ; une passe par texture CONSÉCUTIVE (paroi arrière →
//    compost → paroi avant = 3 envois, jamais de tri à refaire).
//
// 📖 Pédagogie (embarqué) : c'est un pilote d'affichage à plusieurs « pages » de sprites — chaque
// passe est un DMA vers une page, enchaînés dans l'ordre où l'image doit se composer.
//
// Déterministe (fichiers versionnés, aucun hasard), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal static class StructuresSplats
	{
		/// <summary>Bois d'œuvre des fûts (un seul gabarit cuit, ②e : piquet de 6 cm).</summary>
		private const string BoisManifeste = "struct_bois.json", BoisEssence = "piquet";
		private const int OrientSud = 3, OrientEst = 1;   // faces gauche / droite (lib/codes, base π/4)

		private static readonly Dictionary<string, GDict> _dims = new();
		private static PiecesSol.Jeu _bois;
		private static float _boisPeriodeCm;
		private static readonly Dictionary<string, (PiecesSol.Jeu J, Vector2 Origine)> _paves = new();
		private static readonly HashSet<string> _rates = new();   // « quoi@palier » introuvable : pas relu

		/// <summary>Le jeu `nom` (recettes données, toutes variantes = états) au palier affiché ;
		/// null = interrupteur coupé ou planche absente → l'appelant garde l'ancien dessin.</summary>
		internal static PiecesSol.Jeu Jeu(string nom, string[] recettes) =>
			PiecesSol.JeuDe(nom, recettes, WorldView.ZoomDensite, true);

		/// <summary>Toutes les recettes ont des pièces LISIBLES (≥ 3 texels) au palier du jeu.</summary>
		internal static bool Complet(PiecesSol.Jeu j, params string[] recettes)
		{
			if (j == null) return false;
			foreach (string r in recettes)
				if (!j.A(r) || PiecesSol.PalierLisible(r) > j.Palier) return false;
			return true;
		}

		/// <summary>Signature de vue (interrupteur, LUT, soleil posé, palier) : un nœud se
		/// redessine quand elle change.</summary>
		internal static int Signature() => PiecesSol.Tic() * 64 + Mathf.RoundToInt(WorldView.CurrentZoom * 2f);

		/// <summary>« gauche » ou « droite » : sens écran d'un axe MONDE (dx, dy) — `gauche` = « \ »
		/// (∥ est à l'orientation 0, longe la face avant gauche), `droite` = « / ».</summary>
		internal static string Oblique(float dx, float dy)
		{
			Vector2 o = WorldView.WorldToScreenOffset(dx, dy);
			return o.X * o.Y >= 0f ? "gauche" : "droite";
		}

		/// <summary>Code de sommet d'une couleur : palette indexée de sa teinte, opacité `alpha`.</summary>
		internal static Color Code(Color c, float alpha = 1f) => PiecesSol.Code(PaletteIndexee.Palette(c), alpha);

		/// <summary>Pose TOUTES les couches de l'état `etat` de la recette (null = variante 0), dans
		/// l'ordre du manifeste, teinte de chaque couche par `teinte(nom)` ; false = rien à ce palier.</summary>
		internal static bool Poser(LotTriangles lot, PiecesSol.Jeu j, string r, string etat, Vector2 centre,
			System.Func<string, Color> teinte, float alpha = 1f, string seule = null)
		{
			if (!j.A(r)) return false;
			var m = j.Recettes[r];
			int v = etat == null ? 0 : PiecesSol.Pose(j, r, etat);
			bool pose = false;
			for (int c = 0; c < m.Couches.Length; c++)
				if (seule == null || m.Couches[c] == seule)
					pose |= PiecesSol.Poser(lot, j, new PiecesSol.Cle(r, 100, c, 0, v), centre, Code(teinte(m.Couches[c]), alpha));
			return pose;
		}

		/// <summary>Cote `notes.dims_cm.<cle>[.<sous>]` du manifeste d'une recette (cuisson ①②).</summary>
		internal static float Dim(string recette, string cle, string sous = null)
		{
			if (!_dims.TryGetValue(recette, out var d))
			{
				var m = Json.ParseString(FileAccess.GetFileAsString(SplatPlanches.Dossier + recette + ".json")).AsGodotDictionary();
				_dims[recette] = d = m["notes"].AsGodotDictionary()["dims_cm"].AsGodotDictionary();
			}
			var v = d[cle];
			return (float)(sous == null ? v : v.AsGodotDictionary()[sous]).AsDouble();
		}

		// --- Bois scié : fût en ruban vertical ------------------------------------------------

		/// <summary>Jeu du fût de bois scié au palier affiché (texel (0, 0) = aplat) ; null sous ×1
		/// (bande non cuite : trop étroite, ①) → l'appelant garde l'ancien dessin.</summary>
		internal static PiecesSol.Jeu Bois()
		{
			float z = WorldView.ZoomDensite;
			if (_bois != null && _bois.Palier == z) return _bois;
			if (!PlantRenderer.SplatsActifs || _rates.Contains("bois@" + z)) return null;
			_bois?.Tex.Dispose();
			_bois = null;
			_rates.Add("bois@" + z);   // retiré si la bande est trouvée
			if (!FileAccess.FileExists(SplatPlanches.Dossier + BoisManifeste)) return null;
			var man = Json.ParseString(FileAccess.GetFileAsString(SplatPlanches.Dossier + BoisManifeste)).AsGodotDictionary();
			foreach (var bv in man["bandes"].AsGodotArray())
			{
				var b = bv.AsGodotDictionary();
				if (b["essence"].AsString() != BoisEssence || b["age"].AsString() != "v0" || b["palier"].AsSingle() != z) continue;
				var img = SplatPlanches.LireImage(SplatPlanches.Dossier + man["planches"].AsGodotDictionary()[b["planche"]].AsString());
				if (img == null) return null;
				int[] rc = b["rect"].AsInt32Array();
				byte[] src = img.GetData();
				int w = rc[2], h = rc[3], sw = img.GetWidth();
				var rgba = new byte[w * (h + 1) * 4];
				rgba[1] = PaletteIndexee.OctetB(PaletteIndexee.TonBase, PaletteIndexee.OrientPlat); rgba[3] = 255;
				for (int y = 0; y < h; y++)
					for (int x = 0; x < w; x++)
					{
						int s = ((rc[1] + y) * sw + rc[0] + x) * 4, d = ((y + 1) * w + x) * 4;
						if (src[s + 3] == 0) continue;
						rgba[d + 1] = PaletteIndexee.OctetB((src[s + 1] >> 4) & 7, x < w / 2 ? OrientSud : OrientEst);
						rgba[d + 3] = 255;
					}
				_bois = new PiecesSol.Jeu { Palier = z, Taille = new Vector2(w, h + 1),
					Tex = ImageTexture.CreateFromImage(Image.CreateFromData(w, h + 1, false, Image.Format.Rgba8, rgba)) };
				_boisPeriodeCm = b["periode_cm"].AsSingle();
				_rates.Remove("bois@" + z);
				return _bois;
			}
			return null;
		}

		/// <summary>Fût vertical de bois scié, pied en `pied` (canvas), coupé à `hautCm`, largeur
		/// = celle de la bande × `largeur` (1 = poteau de 6 cm vu par l'arête). Une période par quad,
		/// la dernière coupée en haut (rangée 0 = haut de période, convention RubanTexture).</summary>
		internal static void Fut(LotTriangles lot, PiecesSol.Jeu bois, Vector2 pied, float hautCm, Color code, float largeur = 1f)
		{
			float z = bois.Palier, w = (bois.Taille.X / z) * largeur, bh = bois.Taille.Y - 1f;
			pied = (pied * z).Round() / z;
			for (float v0 = 0f; v0 < hautCm - 0.01f; v0 += _boisPeriodeCm)
			{
				float v1 = Mathf.Min(hautCm, v0 + _boisPeriodeCm), f = (v1 - v0) / _boisPeriodeCm;
				float yb = pied.Y - v0 * WorldView.PxPerCmZ, yh = pied.Y - v1 * WorldView.PxPerCmZ;
				float r0 = 1f + (1f - f) * bh;
				lot.Quad(new Rect2(pied.X - w / 2f, yh, w, yb - yh),
					new Rect2(new Vector2(0f, r0) / bois.Taille, new Vector2(bois.Taille.X, 1f + bh - r0) / bois.Taille), code);
			}
		}

		// --- Matériaux pavés ------------------------------------------------------------------

		/// <summary>Voile (`voile`) ou filet (`filet`) du manifeste du tapis au palier affiché :
		/// la cellule de la variante 0 seule (×32 : 12 Mo au lieu de 50), origine du tore.</summary>
		internal static PiecesSol.Jeu Pave(string geometrie, out Vector2 origine)
		{
			float z = WorldView.ZoomDensite;
			origine = Vector2.Zero;
			if (_paves.TryGetValue(geometrie, out var e) && e.J.Palier == z) { origine = e.Origine; return e.J; }
			if (!PlantRenderer.SplatsActifs || !_rates.Add(geometrie + "@" + z)) return null;
			if (e.J != null) { e.J.Tex.Dispose(); _paves.Remove(geometrie); }
			string cle = z < 1f ? "x0_5" : "x" + Mathf.RoundToInt(z), chemin = SplatPlanches.Dossier + "tapis.json";
			if (!FileAccess.FileExists(chemin)) return null;
			var geo = Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary()["geometries"].AsGodotDictionary();
			if (!geo.ContainsKey(geometrie)) return null;
			var pal = geo[geometrie].AsGodotDictionary()["paliers"].AsGodotDictionary();
			if (!pal.ContainsKey(cle)) return null;
			var p = pal[cle].AsGodotDictionary();
			var img = SplatPlanches.LireImage(SplatPlanches.Dossier + p["planche"].AsString());
			if (img == null) return null;
			int[] cel = p["cellule_px"].AsInt32Array();
			var o = p["origine_px"].AsGodotArray();
			var cell = img.GetRegion(new Rect2I(0, 0, cel[0], cel[1]));
			var j = new PiecesSol.Jeu { Palier = z, Taille = new Vector2(cel[0], cel[1]), Tex = ImageTexture.CreateFromImage(cell) };
			origine = new Vector2((float)o[0], (float)o[1]);
			_paves[geometrie] = (j, origine);
			_rates.Remove(geometrie + "@" + z);
			return j;
		}

		/// <summary>Polygone CONVEXE `pts` (canvas local, `decalage` = position du nœud) pavé par la
		/// texture `tex` (tore : texels par unité `z`, origine `origine`) — UV continus, repliés au shader.</summary>
		internal static void Paver(LotTriangles lot, Vector2[] pts, Vector2 decalage, Texture2D tex, float z,
			Vector2 origine, Color code)
		{
			Vector2 taille = tex.GetSize();
			System.Func<Vector2, Vector2> uv = q => ((q + decalage) * z + origine) / taille;
			for (int i = 1; i + 1 < pts.Length; i++)
				lot.TriangleUv(pts[0], uv(pts[0]), pts[i], uv(pts[i]), pts[i + 1], uv(pts[i + 1]), code);
		}

		/// <summary>Surface d'un tas ou d'un substrat : matériau `geometrie` du TAPIS résident
		/// (TapisMateriaux, (e)) en palette `teinte`, ou aplat si le tapis n'est pas chargé.</summary>
		internal static void Surface(Passes passes, PiecesSol.Jeu atlas, Vector2[] pts, Vector2 decalage,
			string geometrie, Color teinte)
		{
			var t = TapisMateriaux.Courant;
			Color code = Code(teinte, teinte.A);
			if (t != null && t.Tex.TryGetValue(geometrie, out var tex))
				Paver(passes.Lot(tex), pts, decalage, tex, t.Z, t.Origine, code);
			else passes.Lot(atlas.Tex).Polygone(pts, teinte);
		}
	}

	/// <summary>Passes de peinture d'un nœud : un lot par texture CONSÉCUTIVE, envoyés dans l'ordre.
	/// Aplats encodés (texel plat (0, 0)) — à ne verser que dans un lot d'atlas ou de bois.</summary>
	internal sealed class Passes
	{
		private readonly List<LotTriangles> _lots = new();
		private readonly List<Texture2D> _tex = new();
		private int _n;

		/// <summary>Envois GPU du dernier dessin (banc de perf).</summary>
		internal int Envois { get; private set; }

		internal LotTriangles Lot(Texture2D t)
		{
			if (_n > 0 && _tex[_n - 1] == t) return _lots[_n - 1];
			if (_n == _lots.Count) { _lots.Add(new LotTriangles { Encodeur = PiecesSol.EncoderAplat }); _tex.Add(null); }
			_lots[_n].Vider();
			_tex[_n] = t;
			return _lots[_n++];
		}

		/// <summary>Envoie les passes (depuis le _Draw de `ci`) puis repart à vide.</summary>
		internal void Dessiner(CanvasItem ci)
		{
			for (int i = 0; i < _n; i++) _lots[i].Dessiner(ci, _tex[i]);
			Envois = _n;
			_n = 0;
		}
	}
}
