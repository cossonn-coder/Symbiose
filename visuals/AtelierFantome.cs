// SYMBIOSE — AtelierFantome.cs (sprint ATELIER BÂTI ③, D153 §4)
// La POSE FANTÔME de l'Atelier : l'emprise 6 × 4 plots dessinée au sol sous la souris, la façade
// (porte, avant-toit) soulignée d'un trait épais et d'une flèche vers l'extérieur. Trois teintes :
// acceptée (le moteur dit « on peut bâtir ici »), refusée (il a dit pourquoi : le message va au
// HUD), inconnue (le pont était occupé par une semaine en cours — on redemandera).
// Le nœud ne JUGE rien : WorldView.PoseAtelier.cs lui donne les 4 coins écran et le verdict.
//
// 📖 Pédagogie Godot : un Node2D qui ne fait que `_Draw` — polygone + lignes en coordonnées du
// canvas du monde ; `QueueRedraw()` seulement quand les coins ou le verdict changent.

using Godot;

namespace Symbiose
{
	public partial class AtelierFantome : Node2D
	{
		public enum Verdict { Inconnu, Possible, Refuse }

		private static readonly Color Possible = new(0.55f, 0.85f, 0.45f, 0.35f), Refuse = new(0.9f, 0.35f, 0.3f, 0.35f),
			Inconnu = new(0.85f, 0.85f, 0.85f, 0.25f), Trait = new(0.15f, 0.12f, 0.1f, 0.8f);
		private Vector2[] _coins = System.Array.Empty<Vector2>();
		private Vector2 _faceA, _faceB, _fleche;
		private Verdict _verdict;

		/// <summary>Coins écran (dans l'ordre du pourtour), les deux coins de la façade et la pointe
		/// de la flèche (milieu de façade poussé vers l'extérieur).</summary>
		public void Poser(Vector2[] coins, Vector2 faceA, Vector2 faceB, Vector2 fleche, Verdict v)
		{
			_coins = coins; _faceA = faceA; _faceB = faceB; _fleche = fleche; _verdict = v;
			QueueRedraw();
		}

		public Verdict Etat => _verdict;

		public override void _Draw()
		{
			if (_coins.Length < 3) return;
			Color fond = _verdict == Verdict.Possible ? Possible : _verdict == Verdict.Refuse ? Refuse : Inconnu;
			DrawColoredPolygon(_coins, fond);
			for (int i = 0; i < _coins.Length; i++)
				DrawLine(_coins[i], _coins[(i + 1) % _coins.Length], Trait, 1f);
			DrawLine(_faceA, _faceB, Trait, 3f);
			Vector2 m = (_faceA + _faceB) / 2f;
			DrawLine(m, _fleche, Trait, 2f);
		}
	}
}
