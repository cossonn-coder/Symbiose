// SYMBIOSE — MacroLife.Splats.cs (partial, sprint FAUNE & CHAMPIGNONS EN SPLATS ⑤)
// Les bêtes de la vie macro en PIÈCES SPLAT (atelier : visuals/FaunePieces.cs) au lieu des
// icônes de FauneIcones. Rien ne change à la logique de MacroLife (ancres, fondus, purge,
// culling) : seule la SOURCE graphique d'une bête change, et le sens de son signal.
//
//  • POSE = SIGNAL (décision C2) : `repos` par défaut (la bête est figée, elle mange) ; un
//    GESTE du joueur à moins d'1 m (Signal, fenêtre SignalSec = 1,2 s) → pose `alerte` SUR
//    PLACE (élytres entrouvertes, oiseau ailes levées, hérisson en boule, couleuvre lovée…),
//    puis retour au repos. Le déplacement sinusoïdal du sursaut disparaît en mode splat :
//    la pose dit déjà « elle t'a senti » (à rejuger au banc / au F5).
//  • Libellule : `pose` (ailes à plat) au repos, `vol_a` en alerte ; son PLANCHER de taille
//    (MacroLife.Mare.cs) est tenu par la pièce du palier au-dessus, posée à son grain
//    (1 texel = 1 px interne), comme le plancher des gouttes de pluie (WeatherLayer.Pieces).
//  • Cap : au hash de la clé (8 caps, mêmes bits que FauneIcones), mais compris comme un
//    angle MONDE : la bête tourne avec la vue (rotation D35).
//  • Sous 3 px internes : point de couleur (aplat encodé, même lot). Mode coupé (Maj+F11,
//    manifeste absent) : icônes FauneIcones (F11 ON) ou rectangles (F11 OFF), entiers.
//
// 📖 Pédagogie — un nœud n'a qu'UN matériau : les icônes (palette_indexee.gdshader, code
// dans la texture) et les pièces (objets_sol.gdshader, palette dans le sommet) ne lisent pas
// le même encodage → le mode est choisi pour TOUTE la couche, jamais bête par bête.
//
// Déterministe (hash de la clé, fichiers versionnés), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class MacroLife
	{
		private readonly LotsFaune _lots = new();
		private bool _splats;     // pièces splat au dernier redessin
		private int _mode = -1;   // signature du mode (splat / icônes / rectangles + Tic)

		/// <summary>Envois GPU des pièces au dernier redessin (banc de perf ⑤).</summary>
		public int EnvoisPieces => _splats ? _lots.Envois : 0;

		/// <summary>Choisit le mode de dessin (et le matériau) ; true = il a changé → redessin.
		/// Pose aussi le soleil courant sur le matériau des pièces (PiecesSol.Tic).</summary>
		private bool MajMode()
		{
			int tic = PiecesSol.Tic();
			_splats = FaunePieces.Actives;
			_icones = !_splats && PaletteIndexee.Active;
			int m = (_splats ? 2 : _icones ? 1 : 0) | tic << 2;
			if (m == _mode) return false;
			_mode = m;
			Material = _splats ? PiecesSol.Materiau : _icones ? PaletteIndexee.Materiau : null;
			return true;
		}

		/// <summary>Mode coupé : l'ancien dessin, inchangé — icône FauneIcones (palette indexée,
		/// F11) ou rectangle de la couleur d'espèce (F11 OFF).</summary>
		private void PoserAncien(Entry e, Color col, Vector2 scr, float w, float h, float zoom, float alpha)
		{
			if (_icones)
			{
				FauneIcones.Poser(_lot, e.Guild, scr, w * zoom, new Vector2(w, h), 1f / zoom,
								  e.Phase, alpha);   // icône OPAQUE au repos : un alpha
				// partiel mêlerait le sol au pixel (le merle virait au gris neutre, banc ⑤)
				return;
			}
			col.A = BaseAlpha * alpha;
			DrawRect(new Rect2(scr.X - w * 0.5f, scr.Y - h * 0.5f, w, h), col);
		}

		/// <summary>Pose une bête en pièces : `w`, `h` = taille canvas (plancher compris),
		/// `alerte` = un geste l'a dérangée il y a moins de SignalSec.</summary>
		private void PoserSplat(Entry e, Vector2 scr, float w, float h, float zoom, float alpha, bool alerte)
		{
			float palier = PalierPiece(e.Guild, zoom);
			var jeu = FaunePieces.Jeu(e.Guild, palier);
			if (w * zoom >= FauneIcones.IconeMinPx)
			{
				string pose = e.Guild == "libellule" ? (alerte ? "vol_a" : "pose") : alerte ? "alerte" : "repos";
				float cap = (e.Phase >> 16) % 8u * (Mathf.Pi / 4f);
				if (_lots.Poser(e.Guild, jeu, pose, scr, cap, alpha, palier != zoom ? zoom : 0f)) return;
			}
			_lots.Point(e.Guild, jeu, scr, new Vector2(w, h), alpha);
		}
	}
}
