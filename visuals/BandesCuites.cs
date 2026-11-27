// SYMBIOSE — BandesCuites.cs (sprint BOIS & ARBRES ③ — chargeur commun des bandes de tons)
// Le CHARGEUR d'un jeu de BANDES PÉRIODIQUES cuites par tools/splat/cuire_ecorces.js : les
// écorces (②, `ecorces.json`) et les limbes des graminées (③, `limbes.json`). Extrait d'Ecorces.cs
// au ③ : même code, un jeu par instance. Une bande = (nom, âge) × palier, rangée dans une planche
// par palier (`<jeu>_x<z>.png`) ; sa période en cm est dans le manifeste. Paliers servis = ceux
// du manifeste : ×4 → ×32 pour les limbes, ×0,5 → ×32 pour les écorces (sprint SOL & MÉTÉO ⑦).
// Sous ×4, JAMAIS de bande d'un autre palier (E7 : une bande réduite tourne au sel) : la bande
// du palier exact, ou rien (une bande trop étroite pour se lire n'est pas cuite).
//
// Les bandes ne portent que des TONS (marques), en orientation « plate ». Le ton de base (2) est
// rendu TRANSPARENT : la bande se pose PAR-DESSUS une pièce déjà teinte et modelée (tube, brin).
//
// Texture construite au chargement (une par palier, seul le palier courant est gardé) :
//   rangées 0-1 = BLANC opaque (③) : le texel (0, 0) sert d'UV « uni ». Un aplat posé dans le
//                 même lot que les bandes (âme du petit bois, brin de graminée) lit ce blanc :
//                 couleur de sommet × blanc = sa couleur → aplats et marques en UN seul envoi ;
//   moitié haute = CODES (255, 255, code, 255) → × modulate (palette, palette, 1, 1), comme les
//                  pièces splat (SplatPlanches.cs) — lue par le shader de la LUT ;
//   moitié basse = gris LITTÉRAL (part de l'éclat par ton, `PlantRenderer.GrisTon`) → × la teinte
//                  d'éclat de la rampe : le dessin direct (repli, F11 OFF) montre le même motif.
//
// 📖 Pédagogie (embarqué) : c'est un masque de sérigraphie posé sur une pièce déjà peinte —
// le masque ne dit QUE où mettre l'encre sombre ; la couleur de la pièce et son éclairage
// restent ceux d'en dessous.
//
// Déterministe (fichiers versionnés), purement visuel : golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal sealed class BandesCuites
	{
		private const int RangeesBlanches = 2;
		private const float PalierHaut = 4f;   // au-dessus : le plus grand palier cuit ≤ zoom (comme avant ⑦)

		/// <summary>Une bande prête à plaquer : texture du palier, rectangle des CODES et du
		/// LITTÉRAL (texels), période en cm.</summary>
		internal readonly record struct Bande(ImageTexture Tex, Rect2 Codes, Rect2 Litteral, float PeriodeCm);

		private readonly record struct Brute(Rect2I Rect, float PeriodeCm, float DCm);

		private readonly string _manifeste;
		private readonly string[] _ages;
		private Dictionary<(string Nom, int Age, float Palier), Brute> _bandes;
		private Dictionary<float, string> _fichiers;
		private float[] _paliers;   // paliers du manifeste, croissants
		private float _palier = -1f;
		private ImageTexture _tex;
		private int _hPlanche;

		/// <summary>`manifeste` : nom du JSON dans assets/splats ; `ages` : noms d'âges du
		/// manifeste, dans l'ordre des indices passés à `Trouver`.</summary>
		public BandesCuites(string manifeste, params string[] ages)
		{
			_manifeste = manifeste;
			_ages = ages;
		}

		/// <summary>La bande `nom` × `age` au palier servi pour `zoom` (le plus grand palier cuit
		/// ≤ zoom, le plus petit à défaut — ×4 pour les limbes). Sous ×4 : le palier exact seulement.
		/// Faux si elle n'est pas cuite (manifeste, planche ou bande de ce palier absents).</summary>
		public bool Trouver(string nom, int age, float zoom, out Bande b)
		{
			b = default;
			if (!Manifeste()) return false;
			float z = _paliers[0];
			foreach (float p in _paliers) if (p <= zoom + 1e-3f) z = p;
			if (z < PalierHaut && Mathf.Abs(z - zoom) > 1e-3f) return false;   // palier bas absent : pas de réduction
			if (!_bandes.TryGetValue((nom, age, z), out var br) || !Charger(z)) return false;
			var r = new Rect2(br.Rect.Position + new Vector2I(0, RangeesBlanches), br.Rect.Size);
			b = new Bande(_tex, r, new Rect2(r.Position + new Vector2(0f, _hPlanche), r.Size), br.PeriodeCm);
			return true;
		}

		// Planche brute gardée pour CodesBruts (un palier ; relue au changement).
		// Octets lus UNE fois par planche (⑤ : `GetData()` recopie toute l'image à chaque appel).
		private byte[] _srcBrute;
		private int _wBrute;
		private float _palierBrute = -1f;

		/// <summary>LISIÈRE ② : les CODES bruts de la bande `nom` × `age` au palier `z` (un octet de
		/// palette par texel, rangée par rangée ; ton de base et vide → 0 = transparent), sa taille, sa
		/// période et son diamètre de cuisson (cm) — pour la RECOPIER dans un autre atlas (décor de
		/// lisière, DecorLayer.Charpente.cs). Faux si elle n'est pas cuite.</summary>
		public bool CodesBruts(string nom, int age, float z, out byte[] codes, out Vector2I taille, out float periodeCm, out float dCm)
		{
			codes = null; taille = default; periodeCm = dCm = 0f;
			if (!Manifeste() || !_bandes.TryGetValue((nom, age, z), out var br) || !_fichiers.TryGetValue(z, out string f)) return false;
			if (_palierBrute != z)
			{
				var img = SplatPlanches.LireImage(SplatPlanches.Dossier + f);
				_srcBrute = img?.GetData();
				_wBrute = img?.GetWidth() ?? 0;
				_palierBrute = z;
			}
			if (_srcBrute == null) return false;
			byte[] src = _srcBrute;
			int w = _wBrute;
			taille = br.Rect.Size;
			codes = new byte[taille.X * taille.Y];
			for (int py = 0; py < taille.Y; py++)
				for (int px = 0; px < taille.X; px++)
				{
					int i = ((br.Rect.Position.Y + py) * w + br.Rect.Position.X + px) * 4;
					if (src[i + 3] >= 128 && ((src[i + 1] >> 4) & 7) != PaletteIndexee.TonBase) codes[py * taille.X + px] = src[i + 1];
				}
			periodeCm = br.PeriodeCm;
			dCm = br.DCm;
			return true;
		}

		private bool Manifeste()
		{
			if (_bandes != null) return _bandes.Count > 0;
			_bandes = new();
			_fichiers = new();
			string chemin = SplatPlanches.Dossier + _manifeste;
			if (!FileAccess.FileExists(chemin)) { GD.PushWarning($"[BandesCuites] manifeste absent : {chemin}"); return false; }
			var m = Json.ParseString(FileAccess.GetFileAsString(chemin)).AsGodotDictionary();
			// Clé « x0_5 » → 0,5 (le point du nombre est un « _ » dans les noms de fichiers).
			foreach (var (k, v) in m["planches"].AsGodotDictionary())
				_fichiers[float.Parse(k.AsString().TrimStart('x').Replace('_', '.'), System.Globalization.CultureInfo.InvariantCulture)] = v.AsString();
			_paliers = new List<float>(_fichiers.Keys).ToArray();
			System.Array.Sort(_paliers);
			foreach (var v in m["bandes"].AsGodotArray())
			{
				var d = v.AsGodotDictionary();
				int[] rect = d["rect"].AsInt32Array();
				int age = System.Array.IndexOf(_ages, d["age"].AsString());
				_bandes[(d["essence"].AsString(), age, d["palier"].AsSingle())] =
					new Brute(new Rect2I(rect[0], rect[1], rect[2], rect[3]), d["periode_cm"].AsSingle(),
							  d.TryGetValue("d_cm", out var dc) ? dc.AsSingle() : 0f);
			}
			return _bandes.Count > 0;
		}

		// Texture du palier `z` : blanc, codes, littéral (cf. en-tête). Un seul palier gardé : au
		// changement de zoom, l'ancien est libéré (mémoïsé tant que le palier tient).
		private bool Charger(float z)
		{
			if (_palier == z) return _tex != null;
			_palier = z;
			_tex = null;
			if (!_fichiers.TryGetValue(z, out string f)) return false;
			var img = SplatPlanches.LireImage(SplatPlanches.Dossier + f);
			if (img == null) return false;
			int w = img.GetWidth(), h = img.GetHeight();
			int blanc = w * RangeesBlanches * 4, moitie = w * h * 4;
			byte[] src = img.GetData(), dst = new byte[blanc + 2 * moitie];
			System.Array.Fill(dst, (byte)255, 0, blanc);
			for (int i = 0; i < moitie; i += 4)
			{
				int ton = (src[i + 1] >> 4) & 7;
				if (src[i + 3] < 128 || ton == PaletteIndexee.TonBase) continue;   // base : transparent
				int c = blanc + i, l = blanc + moitie + i;
				dst[c] = 255; dst[c + 1] = 255; dst[c + 2] = src[i + 1]; dst[c + 3] = 255;
				byte gris = (byte)(255f * PlantRenderer.GrisTon[Mathf.Clamp(ton, 0, 4)]);
				dst[l] = gris; dst[l + 1] = gris; dst[l + 2] = gris; dst[l + 3] = 255;
			}
			_tex = ImageTexture.CreateFromImage(Image.CreateFromData(w, RangeesBlanches + h * 2, false, Image.Format.Rgba8, dst));
			_hPlanche = h;
			return true;
		}
	}
}
