// SYMBIOSE — ParoisTrou.cs (LIRE SOUS TERRE ④, EX-43)
// LE TROU OUVERT : on regarde dans la parcelle creusée, et l'on voit ses deux parois du fond, à la
// projection du jeu. Trois bandes de terre (le haut plus grand que le fond), leur eau, puis les
// racines et les fils (ParoisTrou.Racines.cs). Aucun mot, aucun chiffre : tout vient de la `coupe`
// du pont (core/CoupeTrou.cs), qui dit QUOI ; ce fichier dit seulement à quoi ça ressemble.
//
// 📖 Forme — l'ouverture est un losange posé au ras du sol. Depuis notre point de vue, on n'y voit
// que les deux parois du fond, et le bord de devant cache le reste : la paroi se voit sur toute sa
// hauteur au milieu, presque plus aux deux coins. Les bandes suivent l'arête du haut, d'où leur
// dessin en chevrons. Un point de paroi se repère par (s, d) : `s` = px à gauche (−) ou à droite
// (+) du coin du fond, `d` = profondeur en px. Les épaisseurs ne sont pas à l'échelle : le fond
// (1,40 m) écraserait le haut (20 cm), où tout se passe.
//
// 📖 Grain — on peint d'abord dans une GRILLE de pixels à la densité du palier, puis on envoie les
// pixels voisins de même couleur en une seule barre. Ni flou ni demi-pixel, un seul envoi au GPU,
// et le dessin ne se refait que si la coupe, le palier ou la vue change. Même matière que les
// mottes (PiecesSol) : la palette indexée l'éclaire comme la terre autour.
//
// Le hasard est un dé déterministe tiré de la parcelle : même trou, même dessin (philo #3).

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class ParoisTrou : Node2D
	{
		private const float MinZoom = 1f;            // comme les traces : sous ×1, trop petit
		private const float DemiPlotCm = 22.5f;      // l'ouverture laisse un bord de terre
		private const float DemiL = DemiPlotCm * 2f * WorldView.PxPerCmX;   // demi-largeur, px canvas
		private const float DemiH = DemiPlotCm * 2f * WorldView.PxPerCmY;   // demi-hauteur
		// Bas de chaque bande (px sous l'arête) ; dessous, le sol du trou.
		private static readonly float[] Bas = { 6.8f, 11.6f, 15.2f };
		private const int Sol = 3, Dehors = -1;
		private const float Bord = 0.5f;             // liseré de terre autour de l'ouverture

		private readonly LotTriangles _lot = new();
		private CoupeTrou _coupe;
		private float _relief;
		private uint _graine;
		private (float, int, Vector2) _cle;          // palier, matière, orientation dessinés

		/// <summary>Coût du dernier dessin (ms), lu par le banc.</summary>
		public double DernierDessinMs { get; private set; }

		// La grille du dessin en cours : couleur et bande de chaque pixel.
		private float _grain;
		private int _larg, _haut;
		private Color[] _pixels;
		private int[] _bandes;

		/// <summary>Montre cette coupe ; `reliefPx` = hauteur du sol à cet endroit.</summary>
		public void Montrer(CoupeTrou coupe, float reliefPx)
		{
			_coupe = coupe;
			_relief = reliefPx;
			_graine = TracesSolMotifs.Hash($"{coupe.Tuile}|{coupe.R}|{coupe.C}|trou");
			Visible = true;
			QueueRedraw();
		}

		private static (float, int, Vector2) Cle() =>
			(WorldView.CurrentZoom, PiecesSol.Tic(), WorldView.WorldToScreen(0f, 0f));

		public override void _Process(double delta)
		{
			if (Visible && _cle != Cle()) QueueRedraw();
		}

		public override void _Draw()
		{
			_cle = Cle();
			if (_coupe == null || WorldView.CurrentZoom < MinZoom) return;
			ulong t0 = Time.GetTicksUsec();
			var jeu = TracesSolMotifs.JeuDuPalier();
			Material = jeu != null ? PiecesSol.Materiau : null;
			_lot.Vider();
			PreparerGrille();
			for (int e = 0; e < 3; e++) PeindreTerre(e);
			PeindreRacines();
			PeindreFils();
			for (int e = 0; e < 3; e++) if (_coupe.Etages[e].Gorge) PeindreEau(e);
			EnvoyerGrille(jeu != null);
			_lot.Dessiner(this, jeu?.Tex);
			DernierDessinMs = (Time.GetTicksUsec() - t0) / 1000.0;
		}

		// --- La grille ----------------------------------------------------------------------

		private void PreparerGrille()
		{
			_grain = Mathf.Max(1f, WorldView.ZoomDensite);
			_larg = 2 * Mathf.CeilToInt((DemiL + Bord * 2f) * _grain);
			_haut = 2 * Mathf.CeilToInt((DemiH + Bord * 2f) * _grain);
			_pixels = new Color[_larg * _haut];
			_bandes = new int[_larg * _haut];
			Color fond = Teinte(2);
			for (int j = 0; j < _haut; j++)
				for (int i = 0; i < _larg; i++)
				{
					Vector2 p = Canvas(i, j);
					float demi = DemiH * (1f - Mathf.Abs(p.X) / DemiL);   // demi-ouverture à cet endroit
					int k = j * _larg + i;
					_bandes[k] = Dehors;
					if (Mathf.Abs(p.Y) > demi)
					{
						// Le bord : terre sèche devant (elle accroche le jour), humus au fond.
						if (Mathf.Abs(p.Y) <= demi + Bord && demi > -Bord)
							_pixels[k] = p.Y > 0f ? Palette16.SolAmeubli : Palette16.SolHumus;
						continue;
					}
					float d = p.Y + demi;
					int e = d < Limite(0, p.X) ? 0 : d < Limite(1, p.X) ? 1 : d < Bas[2] ? 2 : Sol;
					_bandes[k] = e;
					if (e == Sol) _pixels[k] = fond.Darkened(0.35f);
				}
		}

		// Bas d'une bande : une ligne qui ondule un peu, comme une vraie limite de terre.
		private float Limite(int e, float s) => e == 2 ? Bas[2]
			: Bas[e] + 0.3f * Mathf.Sin(s * 0.9f + (_graine >> (8 * e) & 255)) + 0.15f * Mathf.Sin(s * 2.3f);

		private Vector2 Canvas(int i, int j) =>
			new((i + 0.5f - _larg / 2) / _grain, (j + 0.5f - _haut / 2) / _grain);

		/// <summary>Pixel de la paroi au point (s, d).</summary>
		private Vector2I Pixel(float s, float d)
		{
			float y = d - DemiH * (1f - Mathf.Abs(s) / DemiL);
			return new Vector2I(Mathf.FloorToInt(s * _grain) + _larg / 2, Mathf.FloorToInt(y * _grain) + _haut / 2);
		}

		/// <summary>Bande d'un pixel, `Dehors` hors de l'ouverture.</summary>
		private int Bande(Vector2I p) =>
			p.X < 0 || p.Y < 0 || p.X >= _larg || p.Y >= _haut ? Dehors : _bandes[p.Y * _larg + p.X];

		private void Poser(Vector2I p, Color col) => _pixels[p.Y * _larg + p.X] = col;

		// Barres de pixels de même couleur, ligne par ligne. `indexee` : la couleur part comme un n° de
		// palette (texel plat (0, 0) de l'atlas des mottes) ; cherché une fois par teinte et non à
		// chaque sommet, car un sable à ×16 fait des milliers de barres.
		private void EnvoyerGrille(bool indexee)
		{
			var codes = new Dictionary<Color, Color>();
			Vector2 centre = WorldView.WorldToScreen(_coupe.Centre.X, _coupe.Centre.Y) - new Vector2(0f, _relief);
			Vector2 coin = (centre * _grain).Floor() - new Vector2(_larg / 2, _haut / 2);
			for (int j = 0; j < _haut; j++)
				for (int i = 0, fin; i < _larg; i = fin)
				{
					Color col = _pixels[j * _larg + i];
					for (fin = i + 1; fin < _larg && _pixels[j * _larg + fin] == col; fin++) { }
					if (col.A == 0f) continue;
					Vector2 a = (coin + new Vector2(i, j)) / _grain, b = (coin + new Vector2(fin, j + 1)) / _grain;
					if (!codes.TryGetValue(col, out Color code))
						codes[col] = code = indexee ? PiecesSol.Code(PaletteIndexee.Palette(col)) : col;
					_lot.Quad(new Rect2(a, b - a), default, code);
				}
		}

		// --- La terre -----------------------------------------------------------------------

		// Nature, puis eau en quatre crans. La roche ne tient presque pas d'eau : son `eau` vaut
		// toujours 1 et ne dit rien, elle garde sa teinte.
		private Color Teinte(int e)
		{
			var et = _coupe.Etages[e];
			Color nue = et.Terre switch
			{
				"argile" => Palette16.ParoiArgile,
				"sable" => Palette16.ParoiSable,
				"roche" => Palette16.ParoiRoche,
				_ => Palette16.ParoiTerre,
			};
			if (et.Terre == "roche") return nue;
			int cran = et.Eau < 0.15f ? 0 : et.Eau < 0.5f ? 1 : et.Eau < 0.85f ? 2 : 3;
			return nue.Darkened(0.16f * cran);
		}

		private void PeindreTerre(int e)
		{
			string terre = _coupe.Etages[e].Terre;
			Color nue = Teinte(e);
			float haut = e == 0 ? 0f : Bas[e - 1];
			for (int j = 0; j < _haut; j++)
				for (int i = 0; i < _larg; i++)
				{
					if (_bandes[j * _larg + i] != e) continue;
					Vector2 p = Canvas(i, j);
					float d = p.Y + DemiH * (1f - Mathf.Abs(p.X) / DemiL);
					float ton = Grain(terre, p.X, d - haut, Bruit(i, j));
					// La paroi de droite est un peu dans l'ombre, et l'arête du fond marquée.
					if (p.X > 0f) ton -= 0.1f;
					if (Mathf.Abs(p.X) < 0.75f / _grain) ton -= 0.18f;
					// L'ombre portée du bord, puis celle de chaque étage sur le suivant.
					if (d - (e == 0 ? 0f : Limite(e - 1, p.X)) < 0.3f) ton -= 0.3f;
					Poser(new Vector2I(i, j), Nuance(nue, ton));
				}
			if (terre == "terre") Mottes(e, haut, nue);
			if (terre == "argile" && _coupe.Etages[e].Eau < 0.15f) Fentes(e, haut, nue);
		}

		private static Color Nuance(Color c, float ton) => ton < 0f ? c.Darkened(-ton) : c.Lightened(ton);

		private uint Bruit(int i, int j)
		{
			uint h = _graine ^ (uint)i * 0x9e3779b1u ^ (uint)j * 0x85ebca77u;
			h ^= h >> 15; h *= 0x2c1b3c6du; h ^= h >> 12;
			return h;
		}

		// Le grain propre à chaque terre : c'est lui, autant que la couleur, qui la fait reconnaître.
		private float Grain(string terre, float s, float d, uint h)
		{
			switch (terre)
			{
				case "sable":   // semé de grains, en lits minces
					if (Mathf.PosMod(d + 0.25f * Mathf.Sin(s * 0.7f), 1.7f) < 0.16f) return -0.14f;
					return h % 6 == 0 ? 0.16f : h % 7 == 0 ? -0.12f : 0f;
				case "argile":  // lisse, étirée en lames
					float lame = Mathf.Sin(d * 4.1f + Mathf.Sin(s * 0.45f + d) * 1.4f);
					return lame > 0.86f ? 0.1f : lame < -0.9f ? -0.1f : 0f;
				case "roche":   // des blocs, un joint sombre, une arête claire
					const float hBloc = 1.8f, lBloc = 4.2f;
					int rang = Mathf.FloorToInt(d / hBloc);
					float x = s + rang * 1.9f + 0.4f * Mathf.Sin(d * 1.7f), dansBloc = Mathf.PosMod(x, lBloc);
					float y = Mathf.PosMod(d, hBloc);
					if (y < 0.22f || dansBloc < 0.22f) return -0.45f;
					if (y < 0.45f) return 0.22f;
					return (Bruit(rang, Mathf.FloorToInt(x / lBloc)) % 3) * 0.07f - 0.07f;
				default:        // terre : grumeleuse
					return h % 13 == 0 ? 0.1f : h % 11 == 0 ? -0.14f : 0f;
			}
		}

		// Mottes et cailloux d'une terre franche : clair dessus, sombre dessous.
		private void Mottes(int e, float haut, Color nue)
		{
			var d = new TracesSolMotifs.Des(_graine + (uint)e * 977u);
			for (int n = 0; n < 34; n++)
			{
				float s = d.Pm(DemiL), p = haut + d.Suivant() * (Bas[e] - haut), r = 0.3f + 0.5f * d.Suivant();
				Color col = n % 9 == 0 ? Palette16.MaitreGranite.Darkened(0.25f) : nue.Lightened(0.09f);
				Ovale(e, s, p, r, col, nue.Darkened(0.28f));
			}
		}

		private void Ovale(int e, float s, float d, float r, Color col, Color ombre)
		{
			for (float y = -r; y <= r; y += 0.5f / _grain)
				for (float x = -r * 1.5f; x <= r * 1.5f; x += 0.5f / _grain)
				{
					if (x * x / 2.25f + y * y > r * r) continue;
					Vector2I p = Pixel(s + x, d + y);
					if (Bande(p) == e) Poser(p, y > r * 0.45f ? ombre : col);
				}
		}

		// L'argile sèche se fend de haut en bas.
		private void Fentes(int e, float haut, Color nue)
		{
			var d = new TracesSolMotifs.Des(_graine + (uint)e * 613u);
			for (int n = 0; n < 9; n++)
			{
				float s = d.Pm(DemiL * 0.95f), fin = haut + (Bas[e] - haut) * (0.45f + 0.5f * d.Suivant());
				for (float p = haut; p < fin; p += 0.5f / _grain)
				{
					if (d.Suivant() < 0.15f) s += d.Pm(0.4f);
					Vector2I px = Pixel(s, p);
					if (Bande(px) == e) Poser(px, nue.Darkened(0.5f));
				}
			}
		}

		// Une terre gorgée rend son eau : un filet au pied de sa bande, et une flaque au fond.
		private void PeindreEau(int e)
		{
			for (int j = 0; j < _haut; j++)
				for (int i = 0; i < _larg; i++)
				{
					int b = _bandes[j * _larg + i];
					Vector2 p = Canvas(i, j);
					float d = p.Y + DemiH * (1f - Mathf.Abs(p.X) / DemiL), pied = Limite(e, p.X) - d;
					bool flaque = e == 2 && b == Sol;
					if (!flaque && (b != e || pied > 0.75f)) continue;
					bool reflet = flaque ? Bruit(i / 5, j) % 7 == 0 : pied > 0.5f;
					Poser(new Vector2I(i, j), reflet ? Palette16.Eclaboussure : Palette16.ParoiEau);
				}
		}
	}
}
