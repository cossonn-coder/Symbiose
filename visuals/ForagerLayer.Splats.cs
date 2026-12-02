// SYMBIOSE — ForagerLayer.Splats.cs (partial, sprint FAUNE & CHAMPIGNONS EN SPLATS ⑤)
// Les BUTINEURS (jardin + colonies de bord) et leur pollen porté en PIÈCES SPLAT (atelier :
// visuals/FaunePieces.cs) au lieu des icônes. Trajets, fleurs, pollen déposé : inchangés
// (ForagerLayer.cs, .Bord.cs) — seule la source graphique change, et la pose devient SIGNAL :
//  • EN VOL (entre deux fleurs, ou en vol stationnaire sur une fleur unique) : alternance
//    `vol_a` / `vol_b` (ailes hautes / basses) à BattementHz, déphasée au hash — un battement
//    SNES lent, lisible, pas un flou ;
//  • POSÉ sur la corolle (part DwellRatio du cycle) : `pose`, ailes repliées ;
//  • pollen porté = la pièce `faune_pollen` sur le dos (sous ×2 : un point ambré).
// Le redessin reste cadencé (AnimHz) tant qu'un butineur est à l'écran, comme avant.
// Mode coupé (Maj+F11, manifeste absent) : icônes FauneIcones (F11 ON) ou grains (F11 OFF).
//
// Déterministe (horloge + hash), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class ForagerLayer
	{
		private const float BattementHz = 7f;   // cadence des deux poses d'ailes (~6-8 Hz, C2)
		private readonly LotsFaune _lots = new();
		private bool _splats;     // pièces splat au dernier redessin
		private int _mode = -1;   // signature du mode (splat / icônes / grains + Tic)

		/// <summary>Envois GPU des pièces au dernier redessin (banc de perf ⑤).</summary>
		public int EnvoisPieces => _splats ? _lots.Envois : 0;

		/// <summary>Choisit le mode de dessin et le matériau ; true = changé → redessin.</summary>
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

		/// <summary>Pose un butineur en pièces (+ son pollen s'il en porte) : `vol` = entre deux
		/// fleurs ou stationnaire, `t` = horloge de son battement (s).</summary>
		private void PoserButineur(string guilde, Vector2 scr, float rayonPx, uint phase, float alpha,
			bool vol, bool pollen, float t)
		{
			float z = WorldView.CurrentZoom, px1 = 1f / z;
			string pose = !vol ? "pose"
				: ((int)Mathf.Floor(t * BattementHz + (phase >> 8 & 0xff) / 256f) & 1) == 0 ? "vol_a" : "vol_b";
			float cap = (phase >> 16) % 8u * (Mathf.Pi / 4f);
			var jeu = FaunePieces.Jeu(guilde, z);
			if (2f * rayonPx * z < FauneIcones.IconeMinPx || !_lots.Poser(guilde, jeu, pose, scr, cap, alpha))
				_lots.Point(guilde, jeu, scr, Vector2.One * px1, alpha);
			if (!pollen) return;
			Vector2 dos = scr + new Vector2(0f, -rayonPx);
			var jp = FaunePieces.Jeu("pollen", z);
			if (!_lots.Poser("pollen", jp, "repos", dos, 0f, alpha)) _lots.Point("pollen", jp, dos, Vector2.One * px1, alpha);
		}
	}
}
