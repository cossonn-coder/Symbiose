// SYMBIOSE — SkyVignette.cs (peintre de l'encart ciel ; pixel-art aux retours F5 splats ⑥)
// Le cartouche de ciel du SkyPanel : fond, nuages, soleil voilé et son anneau, brume
// basse, qui virent au PLOMB ∝ convergence (préavis du composé, sprint effondrement
// météo ④). Mêmes informations qu'avant ; seul le DESSIN change (D146 q, Nico : « ni
// splat ni pixel-art ») : au lieu de cercles et de dégradés vectoriels, l'encart est
// une petite IMAGE de 60×38 pixels d'art affichée ×4 en filtre Nearest — grille nette,
// aplats, quelques teintes seulement.
//
// 📖 Pédagogie Godot/C# :
//  - On peint dans une `Image` (tableau de pixels en RAM, comme un framebuffer en
//    embarqué), on la pousse dans une `ImageTexture` (copie vers le GPU), puis
//    `DrawTextureRect` l'étire ×4. `TextureFilter = Nearest` : chaque pixel d'art
//    devient un carré net de 4×4 px écran, jamais flou.
//  - Les valeurs continues (nébulosité, convergence) sont QUANTIFIÉES en crans
//    (`Crans`) avant de peindre : peu de teintes distinctes (look 16 bits), et l'image
//    n'est repeinte que quand un cran change (pas 60 fois par seconde).
//  - Positions des nuages = HASH d'indice (stables, jamais de Random — philo #3).

using Godot;

namespace Symbiose
{
	public partial class SkyVignette : Node2D
	{
		public const float PanelW = 240f;
		public const float PanelH = 152f;
		public const float MarginPx = 16f;
		public const float TopPx = 100f;   // sous le témoin de version (haut-droit)

		// Grille d'art : 60×38 pixels, affichés ×4 (= PanelW × PanelH).
		private const int Px = 4, W = 60, H = 38;
		private const int Crans = 8;        // crans de nébulosité / convergence
		private const int BandesCiel = 4;   // aplats du fond, du zénith à l'horizon

		// Pôles de teinte du fond de ciel. Le clair (jour bleu) vire au gris couvert
		// avec la nébulosité, puis au PLOMB (gris-violet sourd) avec la convergence.
		private static readonly Color SkyClear    = new Color(0.53f, 0.72f, 0.92f);
		private static readonly Color SkyOvercast = new Color(0.62f, 0.64f, 0.68f);
		private static readonly Color SkyLeaden   = new Color(0.24f, 0.23f, 0.29f);
		private static readonly Color NuageGris   = new Color(0.36f, 0.37f, 0.42f);
		private static readonly Color Astre       = new Color(1f, 0.98f, 0.88f);
		private static readonly Color Brume       = new Color(0.80f, 0.82f, 0.85f);
		private static readonly Color Cadre       = new Color(0.08f, 0.08f, 0.10f);
		private static readonly Color Alerte      = new Color(0.55f, 0.10f, 0.10f);
		// Convergence de RÉFÉRENCE = seuil du composé (sim/ciel.COMPOSE_SEUIL) : à ce
		// niveau, l'encart est PLEINEMENT au plomb. Calibrage F5 (miroir du seuil moteur).
		private const float ConvRef = 1.8f;

		private float _nebul, _conv;
		private bool _compose;
		// Transition douce : les cibles glissent (pas de saut au changement de semaine).
		private float _nebCur, _convCur;
		private Image _img;
		private ImageTexture _tex;
		private (int, int) _cranPeint = (-1, -1);   // crans de la dernière image peinte

		public override void _Ready()
		{
			TextureFilter = TextureFilterEnum.Nearest;
			_img = Image.CreateEmpty(W, H, false, Image.Format.Rgba8);
		}

		public void SetSky(float nebul, float conv, string evenement, bool compose)
		{
			_nebul = Mathf.Clamp(nebul, 0f, 1f);
			_conv = Mathf.Max(0f, conv);
			_compose = compose;
			QueueRedraw();
		}

		public override void _Process(double delta)
		{
			float d = (float)delta;
			float convTarget = Mathf.Clamp(_conv / ConvRef, 0f, 1f);
			_nebCur = Mathf.MoveToward(_nebCur, _nebul, d * 1.2f);
			_convCur = Mathf.MoveToward(_convCur, convTarget, d * 0.9f);
			if (Cran(_nebCur) != _cranPeint.Item1 || Cran(_convCur) != _cranPeint.Item2) QueueRedraw();
		}

		private static int Cran(float v) => Mathf.RoundToInt(Mathf.Clamp(v, 0f, 1f) * Crans);

		public override void _Draw()
		{
			float vw = GetViewport().GetVisibleRect().Size.X;
			var rect = new Rect2(vw - MarginPx - PanelW, TopPx, PanelW, PanelH);
			var cran = (Cran(_nebCur), Cran(_convCur));
			if (cran != _cranPeint || _tex == null)
			{
				Peindre(cran.Item1 / (float)Crans, cran.Item2 / (float)Crans);
				if (_tex == null) _tex = ImageTexture.CreateFromImage(_img);
				else _tex.Update(_img);
				_cranPeint = cran;
			}
			DrawRect(rect.Grow(Px), Cadre);   // cadre d'un pixel d'art, pierre sombre
			DrawTextureRect(_tex, rect, false);

			// Frappe imminente : liseré rouge sourd qui bat quand un composé approche —
			// l'urgence sans chiffre ni icône (le cadre « respire »), d'un pixel d'art.
			if (_compose)
			{
				float pulse = 0.35f + 0.35f * Mathf.Sin(Time.GetTicksMsec() / 260f);
				var c = new Color(Alerte, pulse);
				DrawRect(new Rect2(rect.Position.X - Px, rect.Position.Y - Px, PanelW + 2 * Px, Px), c);
				DrawRect(new Rect2(rect.Position.X - Px, rect.End.Y, PanelW + 2 * Px, Px), c);
				DrawRect(new Rect2(rect.Position.X - Px, rect.Position.Y, Px, PanelH), c);
				DrawRect(new Rect2(rect.End.X, rect.Position.Y, Px, PanelH), c);
				QueueRedraw();   // entretient le battement
			}
		}

		// Peint l'image d'art pour une nébulosité et une convergence (quantifiées).
		private void Peindre(float neb, float conv)
		{
			// Fond : BandesCiel aplats, l'horizon (bas) un cran plus sombre → profondeur.
			Color sky = SkyClear.Lerp(SkyOvercast, neb).Lerp(SkyLeaden, conv * 0.9f);
			for (int y = 0; y < H; y++)
			{
				Color c = sky.Darkened(0.12f * (y * BandesCiel / H) / (BandesCiel - 1));
				for (int x = 0; x < W; x++) _img.SetPixel(x, y, c);
			}

			// Bancs de nuages : plus NOMBREUX et plus SOURDS avec nébulosité et convergence ;
			// un aplat + un pixel clair au bord haut (le volume, en pixel-art).
			int n = Mathf.RoundToInt(1 + 7 * Mathf.Clamp(neb + conv * 0.5f, 0f, 1f));
			Color nuage = sky.Lerp(NuageGris.Lerp(SkyLeaden, conv), 0.35f + 0.45f * Mathf.Clamp(neb + conv, 0f, 1f));
			Color bord = nuage.Lightened(0.18f);
			for (int i = 0; i < n; i++)
			{
				uint h = Hash((uint)i);
				int cx = (int)(h % W), cy = 2 + (int)((h >> 8) % (uint)(H * 0.55f));
				float rx = 6f + (h >> 16) % 7, ry = Mathf.Max(2f, rx * 0.42f);
				PeindreNuage(cx, cy, rx, ry, nuage, bord);
			}

			// Soleil voilé et son anneau (signe météo classique, §4) : ciel à demi couvert. Peint
			// APRÈS les nuages : c'est le signe à lire, aucun banc ne doit le cacher.
			if (neb > 0.18f && neb < 0.72f)
			{
				float halo = 1f - Mathf.Abs(neb - 0.45f) / 0.27f;   // pic à 0.45
				Peindre(43, 11, 7.5f, 6.5f, sky.Lerp(Astre, 0.30f + 0.25f * halo));   // anneau
				Peindre(43, 11, 3.2f, -1f, sky.Lerp(Astre, 0.75f));                  // disque
			}

			// Brume basse : aplat clair qui monte de l'horizon (ciel chargé ou air plombé),
			// sa lisière tramée un pixel sur deux (damier, pas de flou).
			float brume = Mathf.Clamp((neb - 0.4f) / 0.6f + conv * 0.5f, 0f, 1f);
			if (brume <= 0.02f) return;
			int hh = Mathf.RoundToInt(H * (0.20f + 0.20f * brume));
			for (int y = H - hh; y < H; y++)
				for (int x = 0; x < W; x++)
					if (y > H - hh || (x + y) % 2 == 0)
						_img.SetPixel(x, y, _img.GetPixel(x, y).Lerp(Brume, 0.35f * brume + 0.1f));
		}

		// Disque (rIn < 0) ou anneau (rIn ≤ d < rOut) d'aplat, centré au pixel (cx, cy).
		private void Peindre(int cx, int cy, float rOut, float rIn, Color c)
		{
			for (int y = cy - (int)rOut; y <= cy + (int)rOut; y++)
				for (int x = cx - (int)rOut; x <= cx + (int)rOut; x++)
				{
					if (x < 0 || y < 0 || x >= W || y >= H) continue;
					float d = Mathf.Sqrt((x - cx) * (x - cx) + (y - cy) * (y - cy));
					if (d < rOut && d >= rIn) _img.SetPixel(x, y, c);
				}
		}

		// Ellipse d'aplat ; le pixel dont le voisin du dessus est hors ellipse = bord clair.
		private void PeindreNuage(int cx, int cy, float rx, float ry, Color c, Color bord)
		{
			bool Dedans(int x, int y) =>
				(x - cx) * (x - cx) / (rx * rx) + (y - cy) * (y - cy) / (ry * ry) < 1f;
			for (int y = cy - (int)ry; y <= cy + (int)ry; y++)
				for (int x = cx - (int)rx; x <= cx + (int)rx; x++)
				{
					if (x < 0 || y < 0 || x >= W || y >= H || !Dedans(x, y)) continue;
					_img.SetPixel(x, y, Dedans(x, y - 1) ? c : bord);
				}
		}

		// Hash entier (mélange multiplicatif, type « lowbias32 ») : visuel stable et bien
		// réparti même pour des indices consécutifs (l'ancien djb2 sur l'octet bas
		// empilait les nuages au même endroit).
		private static uint Hash(uint i)
		{
			uint h = i * 0x9E3779B9u + 0x7F4A7C15u;
			h ^= h >> 16; h *= 0x7FEB352Du;
			h ^= h >> 15; h *= 0x846CA68Bu;
			h ^= h >> 16;
			return h;
		}
	}
}
