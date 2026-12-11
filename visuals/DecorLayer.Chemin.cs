// SYMBIOSE — DecorLayer.Chemin.cs (partial de DecorLayer, sprint OUTILS INCARNÉS ⑦, D17)
// LE CHEMIN DE TERRE qui mène à la boîte aux lettres TRAVERSE LA LISIÈRE (conception §5) :
// une bande de terre battue, deux ornières et une bande d'herbe au milieu, peinte du bord
// du jardin jusqu'au fond de la ceinture, dans l'axe de la polyligne du pont
// (`world.boite_aux_lettres.chemin`, WorldView.Boite.cs → `PoserChemin`). Aucun arbre ni
// sous-bois n'y pousse (DrawForet, DrawSousBois sautent la bande).
//
// NON SIMULÉ (comme les allées de pierre) : rien ne change pour la lumière, le vent ni la
// périphérie du moteur — on retire des arbres DESSINÉS, pas des arbres du moteur.
// Dans le jardin, le chemin n'est PAS peint : il passerait sur une tuile simulée (le sol
// y est vivant, les plantes y poussent) — la vue mentirait. Côté rivière ou falaise, il
// n'est pas peint non plus (pas de gué ni de rampe dessinés) : à juger au F5.
//
// 📖 Pédagogie : la bande vit dans le repère local d'un bord (u le long du bord, depth vers
// l'extérieur, EdgePoint) — elle tourne donc avec la vue D35 comme toute la lisière.

using Godot;

namespace Symbiose
{
	public partial class DecorLayer
	{
		private const float CheminLargeCm = 220f;     // petit chemin carrosable (placeholder F5)
		private const float CheminMargeArbreCm = 90f; // houppier qui déborderait sur la bande
		private static readonly Color CheminTerre = new("7a5e44"), CheminOrniere = new("5a3f2c"),
			CheminHerbe = new("6f9350");

		private int _cheminCote = -1;   // 0 nord, 1 est, 2 sud, 3 ouest ; −1 = pas de chemin
		private float _cheminU;

		/// <summary>Le chemin sort du jardin par le bord `cote` à l'abscisse `u` (cm le long du
		/// bord). À poser AVANT Build (les mailles se construisent avec).</summary>
		public void PoserChemin(int cote, float u)
		{
			_cheminCote = cote;
			_cheminU = u;
		}

		/// <summary>Un arbre en (cote, u) mordrait-il sur la bande du chemin ?</summary>
		private bool SurChemin(int cote, float u) =>
			cote == _cheminCote && Mathf.Abs(u - _cheminU) < CheminLargeCm / 2f + CheminMargeArbreCm;

		/// <summary>La bande de terre du secteur qui porte le chemin (sur son tapis, sous ses arbres).</summary>
		private void DrawChemin(Secteur s)
		{
			if (s.Cote != _cheminCote) return;
			float g = _cheminU - CheminLargeCm / 2f, d = _cheminU + CheminLargeCm / 2f;
			Bande(s.Cote, g, d, 0f, 0f, DepthCm, DepthCm, CheminTerre);
			// Deux ornières (les roues) et l'herbe qui pousse entre elles.
			const float orniere = 22f, entraxe = 140f;
			foreach (float c in new[] { _cheminU - entraxe / 2f, _cheminU + entraxe / 2f })
				Bande(s.Cote, c - orniere / 2f, c + orniere / 2f, 0f, 0f, DepthCm, DepthCm, CheminOrniere);
			Bande(s.Cote, _cheminU - 25f, _cheminU + 25f, 0f, 0f, DepthCm, DepthCm, CheminHerbe);
		}
	}
}
