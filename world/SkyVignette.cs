// SYMBIOSE — SkyVignette.cs (peintre de l'encart ciel ; splats au FENÊTRE MÉTÉO ⑤)
// Le cartouche de ciel du SkyPanel : fond, nuages, soleil voilé et son halo, brume basse,
// qui virent au PLOMB ∝ convergence (préavis du composé, sprint effondrement météo ④).
// Mêmes informations qu'avant ; seul le DESSIN change (D146 q) : l'encart reste une petite
// IMAGE de 60×38 pixels d'art affichée ×4 en filtre Nearest, mais nuages, astre, halo et
// brume y sont désormais les PIÈCES SPLAT cuites au ④ (visuals/CielSplats.cs), recolorées
// par une rampe de 5 tons (RampesDa.Deriver) — la palette du jeu.
//
// 📖 Pédagogie Godot/C# :
//  - On peint dans une `Image` (tableau de pixels en RAM, comme un framebuffer en
//    embarqué), on la pousse dans une `ImageTexture` (copie vers le GPU), puis
//    `DrawTextureRect` l'étire ×4. `TextureFilter = Nearest` : chaque pixel d'art
//    devient un carré net de 4×4 px écran, jamais flou.
//  - Une pièce cuite ne porte qu'un TON par pixel (0 creux … 4 éclat) ; la couleur se
//    décide ici : rampe dérivée d'une couleur de base qui glisse vers le gris puis le
//    plomb. Le ciel qui se plombe = une autre base, jamais une recuisson.
//  - Les valeurs continues (nébulosité, convergence) sont QUANTIFIÉES en crans avant de
//    peindre : l'image n'est repeinte que quand un cran change (pas 60 fois par seconde).
//  - Nombre, forme et position des nuages = HASH d'indice (stables, jamais de Random —
//    philo #3) : un nuage de plus au cran suivant, les autres ne bougent pas.
//  - LANGUETTE (⑤ B) : repliée, l'encart n'est plus qu'un onglet de 3 pixels d'art contre
//    le bord droit, qui montre la tranche droite du ciel courant (sa couleur reste lue).

using Godot;
using Piece = Symbiose.CielSplats.Piece;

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
		private const int OngletArt = 3;    // largeur de la languette, en pixels d'art
		// Tons des 4 bandes du fond, du zénith à l'horizon (le quart bas un ton plus sombre).
		private static readonly int[] TonsBandes = { 2, 2, 2, 1 };

		// Pôles de teinte du fond de ciel. Le clair (jour bleu) vire au gris couvert
		// avec la nébulosité, puis au PLOMB (gris-violet sourd) avec la convergence.
		private static readonly Color SkyClear    = new Color(0.53f, 0.72f, 0.92f);
		private static readonly Color SkyOvercast = new Color(0.62f, 0.64f, 0.68f);
		private static readonly Color SkyLeaden   = new Color(0.24f, 0.23f, 0.29f);
		// Bases des nuages : assez sombres au ciel clair pour que les tons 3-4 restent
		// distincts (note F5 du ④), plus SOURDES avec nébulosité puis convergence.
		private static readonly Color NuageClair  = new Color(0.80f, 0.82f, 0.88f);
		private static readonly Color NuageGris   = new Color(0.50f, 0.52f, 0.57f);
		private static readonly Color NuagePlomb  = new Color(0.30f, 0.29f, 0.36f);
		private static readonly Color Astre       = new Color(1f, 0.98f, 0.88f);
		// Soleil plein du beau temps : plus chaud et plus franc que l'astre voilé, posé tel
		// quel (pas mélangé au ciel) — c'est lui qui dit « il fait beau ».
		private static readonly Color SoleilPlein = new Color(1f, 0.93f, 0.62f);
		private static readonly Color Brume       = new Color(0.80f, 0.82f, 0.85f);
		private static readonly Color Cadre       = new Color(0.08f, 0.08f, 0.10f);
		private static readonly Color Alerte      = new Color(0.55f, 0.10f, 0.10f);
		// Convergence de RÉFÉRENCE = seuil du composé (sim/ciel.COMPOSE_SEUIL) : à ce
		// niveau, l'encart est PLEINEMENT au plomb. Calibrage F5 (miroir du seuil moteur).
		private const float ConvRef = 1.8f;
		// BEAU TEMPS (sprint beau temps & anémomètre ①) : sous ce seuil, ciel NU (charge des
		// nuages) et soleil PLEIN sans halo (nébulosité). Même valeur que la borne basse du
		// soleil voilé : les deux astres se relaient sans trou ni chevauchement.
		private const float BeauTempsSeuil = 0.18f;
		// HALO du soleil voilé (ENCART MUET ②) : il culmine à `PicHalo` et s'éteint à `FinHalo`.
		// Bornes PARTAGÉES par le dessin (`Peindre`) et les mots (`Lire`) : le texte ne peut
		// pas dire « voilé » quand l'image montre un ciel couvert. `DemiHalo` = FinHalo − PicHalo,
		// gardé en littéral : la soustraction en float tombe un ulp à côté et l'image changerait.
		private const float PicHalo = 0.45f, FinHalo = 0.72f, DemiHalo = 0.27f;

		private float _nebul, _conv;
		private bool _compose;
		// Transition douce : les cibles glissent (pas de saut au changement de semaine).
		private float _nebCur, _convCur;
		private Image _img;
		private ImageTexture _tex;
		private (int, int) _cranPeint = (-1, -1);   // crans de la dernière image peinte
		private bool _repliee;

		/// <summary>Émis quand l'image vient d'être REPEINTE (un cran a changé) : le texte
		/// qui la décrit se relit à ce moment-là, ni avant ni à chaque image.</summary>
		public event System.Action Repeinte;

		/// <summary>Ce que montre la DERNIÈRE image peinte, en mots (vide avant la 1ʳᵉ).</summary>
		public string Lecture => _cranPeint.Item1 < 0 ? ""
			: Lire(_cranPeint.Item1 / (float)Crans, _cranPeint.Item2 / (float)Crans);

		// Nom du ciel PEINT pour des crans (neb, conv normalisée) — mêmes seuils que `Peindre`.
		private static string Lire(float neb, float conv)
		{
			if (Mathf.Clamp(neb + conv * 0.5f, 0f, 1f) < BeauTempsSeuil) return "grand ciel bleu";
			if (neb < BeauTempsSeuil) return "beau, quelques nuages";   // soleil plein, nuages revenus
			if (neb < PicHalo) return "ciel voilé";
			if (neb < FinHalo) return "ciel couvert";
			return "ciel bas et lourd";
		}

		/// <summary>Languette : repliée = petit onglet contre le bord droit (état de session,
		/// tenu par le SkyPanel).</summary>
		public bool Repliee
		{
			get => _repliee;
			set { _repliee = value; QueueRedraw(); }
		}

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

		// Rectangle de l'image (encart déplié ou onglet), en coordonnées locales du nœud.
		private Rect2 RectImage()
		{
			float vw = GetViewport().GetVisibleRect().Size.X;
			float w = _repliee ? OngletArt * Px : PanelW;
			return new Rect2(vw - MarginPx - w, TopPx, w, PanelH);
		}

		/// <summary>Zone cliquable (cadre compris), en coordonnées du CanvasLayer.</summary>
		public Rect2 ZoneClic() => new Rect2(RectImage().Position + Position, RectImage().Size).Grow(Px);

		public override void _Draw()
		{
			var rect = RectImage();
			var cran = (Cran(_nebCur), Cran(_convCur));
			if (cran != _cranPeint || _tex == null)
			{
				Peindre(cran.Item1 / (float)Crans, cran.Item2 / (float)Crans);
				if (_tex == null) _tex = ImageTexture.CreateFromImage(_img);
				else _tex.Update(_img);
				_cranPeint = cran;
				Repeinte?.Invoke();
			}
			DrawRect(rect.Grow(Px), Cadre);   // cadre d'un pixel d'art, pierre sombre
			if (_repliee)   // l'onglet montre la tranche droite du ciel courant
				DrawTextureRectRegion(_tex, rect, new Rect2(W - OngletArt, 0, OngletArt, H));
			else
				DrawTextureRect(_tex, rect, false);

			// Frappe imminente : liseré rouge sourd qui bat quand un composé approche —
			// l'urgence sans chiffre ni icône (le cadre « respire »), d'un pixel d'art.
			// Il bat AUSSI autour de l'onglet : replier l'encart ne cache pas l'alerte.
			if (_compose)
			{
				float pulse = 0.35f + 0.35f * Mathf.Sin(Time.GetTicksMsec() / 260f);
				var c = new Color(Alerte, pulse);
				float w = rect.Size.X;
				DrawRect(new Rect2(rect.Position.X - Px, rect.Position.Y - Px, w + 2 * Px, Px), c);
				DrawRect(new Rect2(rect.Position.X - Px, rect.End.Y, w + 2 * Px, Px), c);
				DrawRect(new Rect2(rect.Position.X - Px, rect.Position.Y, Px, PanelH), c);
				DrawRect(new Rect2(rect.End.X, rect.Position.Y, Px, PanelH), c);
				QueueRedraw();   // entretient le battement
			}
		}

		// Peint l'image d'art pour une nébulosité et une convergence (quantifiées).
		private void Peindre(float neb, float conv)
		{
			// Fond : 4 aplats en bandes, tons de la rampe du ciel (palette du jeu).
			Color sky = SkyClear.Lerp(SkyOvercast, neb).Lerp(SkyLeaden, conv * 0.9f);
			Color[] rampeCiel = RampesDa.Deriver(sky);
			for (int y = 0; y < H; y++)
			{
				Color c = rampeCiel[TonsBandes[y * TonsBandes.Length / H]];
				for (int x = 0; x < W; x++) _img.SetPixel(x, y, c);
			}

			// Nuages : plus NOMBREUX et plus SOURDS avec nébulosité et convergence. Forme par
			// hash : cumulus au beau temps, bancs étirés quand le ciel se charge, lambeaux partout.
			// Sous le seuil du beau temps : AUCUN nuage. `charge` mêle la convergence : un air
			// qui converge ramène les nuages même par beau temps (préavis du composé, voulu).
			float charge = Mathf.Clamp(neb + conv * 0.5f, 0f, 1f);
			int n = charge < BeauTempsSeuil ? 0 : Mathf.RoundToInt(1 + 7 * charge);
			Color[] rampeNuage = RampesDa.Deriver(NuageClair.Lerp(NuageGris, neb).Lerp(NuagePlomb, conv));
			float pBanc = 0.8f * Mathf.Clamp((charge - 0.35f) / 0.6f, 0f, 1f);
			for (int i = 0; i < n; i++)
			{
				uint h = Hash((uint)i);
				float u = ((h >> 24) & 255) / 255f;
				string forme = u < pBanc ? "banc" : u < pBanc + 0.3f ? "lambeau" : "cumulus";
				int cx = (int)(h % W), cy = 5 + (int)((h >> 8) % (uint)(H * 0.55f));
				Poser(CielSplats.De(forme), (int)(h >> 20), cx, cy, rampeNuage);
			}

			// Soleil PLEIN du beau temps : gros disque franc, sans halo (un ciel nu ne diffracte
			// rien), posé après les nuages. Pièce non cuite → l'astre (jamais de beau temps sans astre).
			if (neb < BeauTempsSeuil)
			{
				var soleil = CielSplats.De("soleil");
				Poser(soleil.Length > 0 ? soleil : CielSplats.De("astre"), 0, 44, 11, RampesDa.Deriver(SoleilPlein));
			}

			// Soleil voilé et son halo (signe météo classique, §4) : ciel à demi couvert. Posé
			// APRÈS les nuages : c'est le signe à lire, aucun banc ne doit le cacher.
			if (neb > BeauTempsSeuil && neb < FinHalo)
			{
				float halo = 1f - Mathf.Abs(neb - PicHalo) / DemiHalo;   // pic à PicHalo
				Poser(CielSplats.De("halo"), 0, 43, 11, RampesDa.Deriver(sky.Lerp(Astre, 0.05f + 0.15f * halo)));
				Poser(CielSplats.De("astre"), 0, 43, 11, RampesDa.Deriver(sky.Lerp(Astre, 0.60f)));
			}

			// Brume basse : 1 à 3 bandes de brume qui montent de l'horizon (ciel chargé ou
			// air plombé), plus claires et plus hautes quand elle s'épaissit. Pièce cuite surtout
			// en tons clairs (3-4) : la base reste PROCHE du ciel, sinon la brume tourne au blanc.
			float brume = Mathf.Clamp((neb - 0.4f) / 0.6f + conv * 0.5f, 0f, 1f);
			if (brume <= 0.02f) return;
			Color[] rampeBrume = RampesDa.Deriver(sky.Lerp(Brume, 0.10f + 0.30f * brume));
			int rangs = 1 + (int)(brume * 2.99f);
			for (int j = 0; j < rangs; j++)
				Poser(CielSplats.De("brume"), j, W / 2 + (int)(Hash(100u + (uint)j) % 13) - 6, H - 2 - 4 * j, rampeBrume);
		}

		// Pose la variante `v` (modulo) d'une pièce, attache au pixel (ax, ay), tons → rampe.
		private void Poser(Piece[] variantes, int v, int ax, int ay, Color[] rampe)
		{
			if (variantes.Length == 0) return;   // pièce non cuite : fond seul
			Piece p = variantes[(int)((uint)v % (uint)variantes.Length)];
			for (int y = 0; y < p.H; y++)
				for (int x = 0; x < p.W; x++)
				{
					byte t = p.Tons[y * p.W + x];
					int X = ax - p.AttX + x, Y = ay - p.AttY + y;
					if (t == CielSplats.Vide || X < 0 || Y < 0 || X >= W || Y >= H) continue;
					_img.SetPixel(X, Y, rampe[t]);
				}
		}

		// Hash entier (mélange multiplicatif, type « lowbias32 ») : visuel stable et bien
		// réparti même pour des indices consécutifs.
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
