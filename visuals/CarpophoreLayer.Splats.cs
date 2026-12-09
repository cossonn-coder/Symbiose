// SYMBIOSE — CarpophoreLayer.Splats.cs (partial, sprint FAUNE & CHAMPIGNONS EN SPLATS ⑥)
// Les champignons en PIÈCES SPLAT (cuites au ④ : tools/splat/recettes/carpo_<espece>.js)
// au lieu des triangles de CarpophoreStyles. Rien ne change à la logique de la couche
// (ancres, clés, Near/Cible, fondus) : seule la SOURCE graphique d'un chapeau change.
//
//  • PALETTE INDEXÉE (décision C7) : une palette par (espèce × couche) — la couleur vient du
//    champ de StyleCarpo que le manifeste désigne (`teintes[couche] = [champ, ton]` : 0
//    Chapeau, 1 Ombre, 2 Pied, 3 Detail ; table de CarpophoreStyles = source unique). Le
//    volume vient du ton cuit et du soleil réel : le côté éclairé du chapeau suit l'heure.
//  • STADE = SIGNAL (décision C2) : à l'apparition, POUSSE bouton → mi → ouvert sur
//    PousseSec, puis figé ; monde chargé (fondu coupé) ou re-naissance → « ouvert » direct.
//    À la disparition, PUTRÉFACTION : pose `putride` + palette assombrie pendant
//    PutrideSec, PUIS le fondu de sortie d'avant (DelaiSortie le décale).
//  • Classe de taille (0,71 / 1 / 1,41) = la plus proche du gabarit de DrawChampignon
//    (densité × hash × Taille, en taille VUE : cap px à ×1 / 0,39 — unité du ④) ; touffes =
//    pièces décalées comme l'ancien dessin ; consoles (pleurote, polypore) : lacet au hash
//    parmi 4, angle MONDE ramené à l'écran (rotation D35).
//  • Seuil d'affichage : ×2 en pièces (④ a cuit ×2, chapeau ≥ 4 px de large partout,
//    mesuré au manifeste), ×4 gardé pour l'ancien dessin.
//  • Interrupteur Maj+F11 / SYMBIOSE_SPLATS=0, ou un manifeste manque → ancien dessin
//    (CarpophoreStyles.Dessiner), entier : un nœud = un matériau → mode par COUCHE.
//
// 📖 Pédagogie — le même « multiplexeur » de lots que la faune (LotsFaune) : un lot de
// triangles par atlas d'espèce, un envoi GPU par espèce présente à l'écran.
//
// Déterministe (hash de la clé, fichiers versionnés), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class CarpophoreLayer
	{
		private const float PousseSec = 1.5f;     // bouton → mi → ouvert (moitié chacun)
		private const float PutrideSec = 1.5f;    // putréfaction, avant le fondu de sortie
		private const float Assombri = 0.4f;      // palette putride : couleur assombrie de 40 %
		private const float MinZoomPieces = 2f;   // palier AFFICHÉ dès lequel les pièces se montrent
		// STYLISATION ④ : plus petite DENSITÉ cuite (palier affiché ×2 = densité 1, taille nature ;
		// densité 2 depuis RETOURS F5 ② : plancher sans effet, gardé pour la table DensiteMax).
		private const float DensiteMinPieces = 1f;
		private const float PxParCmX1 = 0.39f;    // cap (px à ×1) → taille vue cm (classes ④)
		private static readonly string[] StadesPousse = { "bouton", "mi", "ouvert" };

		private readonly LotsFaune _lots = new();
		private bool _splats;     // pièces splat au dernier MajVue
		private int _mode = -1;   // signature du mode (pièces / ancien + Tic)
		private float _vueZoom = -1f;
		private Vector2 _vueOrient;
		private int _vueMarge = -1;
		private float _bancHorloge = -1f;   // banc VM : horloge gelée (BancPhase)

		private static int _pret = -1;      // −1 : pas vérifié ; 0/1 : manifestes absents/présents
		private static int _gen = -1;
		private static readonly Dictionary<string, string[]> _recettes = new();
		private static readonly Dictionary<(string, int, bool), int> _palettes = new();

		private float SeuilZoom => _splats ? MinZoomPieces : MinZoom;
		private float DelaiSortie => _splats ? PutrideSec : 0f;

		/// <summary>Envois GPU des pièces au dernier redessin (banc de perf ⑥).</summary>
		public int EnvoisPieces => _splats ? _lots.Envois : 0;

		private static string[] Recette(string espece)
		{
			if (!_recettes.TryGetValue(espece, out var r)) _recettes[espece] = r = new[] { "carpo_" + espece };
			return r;
		}

		/// <summary>Pièces en service : interrupteur ON et les 13 manifestes présents (vérifié une fois).</summary>
		private static bool Actives
		{
			get
			{
				if (!PlantRenderer.SplatsActifs) return false;
				if (_pret < 0)
				{
					_pret = 1;
					foreach (string esp in CarpophoreStyles.Especes)
						if (!PiecesSol.Existe(Recette(esp)[0])) _pret = 0;
				}
				return _pret == 1;
			}
		}

		/// <summary>Choisit le mode (et le matériau), suit palier, rotation et cadre commun ;
		/// true = la vue a changé → un redessin.</summary>
		private bool MajVue()
		{
			int tic = PiecesSol.Tic();
			_splats = Actives;
			int m = (_splats ? 1 : 0) | tic << 1;
			bool change = m != _mode;
			if (change) { _mode = m; Material = _splats ? PiecesSol.Materiau : null; }
			Vector2 orient = WorldView.WorldToScreen(0f, 0f);   // signature de rotation
			if (WorldView.CurrentZoom != _vueZoom || orient != _vueOrient || MargeVue.Version != _vueMarge)
			{
				_vueZoom = WorldView.CurrentZoom;
				_vueOrient = orient;
				_vueMarge = MargeVue.Version;
				change = true;
			}
			return change;
		}

		/// <summary>Le chapeau est-il en train de pousser (pièces seulement) ?</summary>
		private bool EnPousse(Entry e, float now) => _splats && !e.Ouvert && now - e.BornAt < PousseSec;

		private static PiecesSol.Jeu Jeu(string espece, float palier)
		{
			string[] r = Recette(espece);
			return PiecesSol.JeuDe(r[0], r, palier, true);   // toutes variantes : un stade = un signal
		}

		/// <summary>Pose un carpophore en pièces (toutes ses couches, toute sa touffe).</summary>
		private void PoserSplat(Entry e, Vector2 scr, float alpha, float now)
		{
			float palier = Mathf.Clamp(WorldView.ZoomDensite, DensiteMinPieces, WorldView.DensiteMax);   // densité (D145 P1)
			string r = e.Espece != null ? Recette(e.Espece)[0] : null;
			var jeu = r != null ? Jeu(e.Espece, palier) : null;
			Gabarit(e.Densite, e.Phase, out float h, out float cap);
			if (jeu == null || !jeu.A(r)) { Repli(e, jeu, palier, scr, h, cap, alpha); return; }
			bool putride = e.DyingAt >= 0f;
			string stade = putride ? "putride"
				: StadesPousse[e.Ouvert ? 2 : Mathf.Clamp((int)((now - e.BornAt) / (PousseSec / 2f)), 0, 2)];
			var m = jeu.Recettes[r];
			var lot = _lots.Lot(jeu);
			int v = PiecesSol.Pose(jeu, r, stade);
			int lacet = PiecesSol.Lacet(jeu, r, (e.Phase >> 20) % 4u * (Mathf.Pi / 2f));
			var s = e.Style;
			cap *= s.Taille;
			for (int i = 0; i < s.Touffe; i++)
			{
				// Touffe : mêmes décalages et tailles inégales que CarpophoreStyles.Dessiner.
				float k = i == 0 ? 1f : 0.65f + 0.2f * ((e.Phase >> (i * 3) & 7) / 7f);
				Vector2 o = i == 0 ? Vector2.Zero
					: new Vector2((i % 2 == 1 ? -1f : 1f) * cap * 1.1f, cap * 0.3f);
				int classe = PiecesSol.Classe(jeu, r, cap * k / PxParCmX1);
				for (int c = 0; c < m.Couches.Length; c++)
					PiecesSol.Poser(lot, jeu, new PiecesSol.Cle(r, classe, c, lacet, v), scr + o,
						PiecesSol.CodeVivant(Palette(e.Espece, s, m, c, putride), alpha, c == 0));   // liseré (RETOURS F5 ③)
			}
		}

		/// <summary>Carpophore sans pièce (espèce absente d'un vieux pont, atlas impossible) :
		/// l'ancien dessin, ses couleurs encodées en aplats dans un lot ouvert (même matériau).</summary>
		private void Repli(Entry e, PiecesSol.Jeu jeu, float palier, Vector2 scr, float h, float cap, float alpha)
		{
			if (jeu == null)
				foreach (string esp in CarpophoreStyles.Especes) { jeu = Jeu(esp, palier); break; }
			if (jeu == null) return;
			CarpophoreStyles.Dessiner(_lots.Lot(jeu), e.Style, scr, h, cap, e.Phase, alpha);
		}

		/// <summary>N° de palette d'une couche (mémoïsé ; la LUT vidée réattribue les n°).</summary>
		private static int Palette(string espece, StyleCarpo s, PiecesSol.Manifeste m, int couche, bool putride)
		{
			if (_gen != PaletteIndexee.Generation) { _palettes.Clear(); _gen = PaletteIndexee.Generation; }
			if (_palettes.TryGetValue((espece, couche, putride), out int id)) return id;
			var (champ, ton) = m.Teintes.TryGetValue(m.Couches[couche], out var t) ? t : (0, -1);
			Color col = champ switch { 1 => s.Ombre, 2 => s.Pied, 3 => s.Detail, _ => s.Chapeau };
			if (ton >= 0) col = RampesDa.Deriver(col)[Mathf.Clamp(ton, 0, 4)];
			if (putride) col = col.Darkened(Assombri);
			id = PaletteIndexee.Palette(col);
			_palettes[(espece, couche, putride)] = id;
			return id;
		}

		/// <summary>Banc VM (WorldView.BancVivant) : gèle l'horloge de la couche à un stade
		/// précis de TOUS ses chapeaux — bouton, mi, ouvert, putride, fondu.</summary>
		internal void BancPhase(string phase)
		{
			float t = Time.GetTicksMsec() / 1000f;
			_bancHorloge = t;
			foreach (var e in _entries.Values)
			{
				e.Ouvert = false;
				e.DyingAt = phase == "putride" ? t - 0.7f : phase == "fondu" ? t - PutrideSec - 0.45f : -1f;
				e.BornAt = phase == "bouton" ? t - 0.3f : phase == "mi" ? t - 1.1f : t - 2f;
			}
			QueueRedraw();
		}
	}
}
