// SYMBIOSE — MiniJeuTuteurs.cs (sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// TAILLER des tuteurs : la souris, et ce qu'elle veut dire à chaque temps. La mesure est dans world/TuteurGeste.cs, le
// dessin dans world/MiniJeuTuteurs.Dessin.cs. Choisir la branche, c'est choisir le fagot au menu : ses mots (« gros comme
// le doigt », « fin comme un brin ») règlent la grosseur dessinée, rien d'autre.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuTuteurs : MiniJeu
	{
		private const float BrancheX = 14f, BrancheY = 80f, BoutX = 176f, BoutY = 78f;

		private readonly TuteurGeste _geste;
		private readonly float _grosseur;   // demi-épaisseur de la branche à sa base, en pixels d'art
		private int _image;                 // compteur d'images, pour animer sans hasard vivant

		public MiniJeuTuteurs(int fagot, string texte, double tolerance)
		{
			_geste = new TuteurGeste(fagot, tolerance);
			_grosseur = texte.Contains("fin comme un brin") || texte.StartsWith("osier") ? 6f : 8f;
		}

		public MiniJeuTuteurs() : this(0, "", 1.0) { }   // Godot exige un constructeur sans paramètre

		internal TuteurGeste Geste => _geste;
		internal override double Q => _geste.Q;
		protected override Vector2I Taille => new(240, 160);
		protected override string Aide => (_geste.Temps == 0 ? "un clic par ramille, au ras de l'écorce"
			: "tenir le clic et glisser la serpe en biais vers le bout, puis relâcher") + "  ·  Échap : reposer";

		// Demi-épaisseur de la branche : elle s'affine vers la cime, à gauche.
		private float Demi(float x) => _grosseur * (0.65f + 0.35f * Mathf.Clamp((x - BrancheX) / (float)EbranchageGeste.Long, 0f, 1f));

		/// <summary>BANC : où mettre la souris (pixels d'art) pour couper la ramille i à cette hauteur.</summary>
		internal Vector2 PointRamille(int i, double hauteur)
		{
			var r = _geste.Ebranchage.Ramilles[i];
			float x = BrancheX + (float)r.XA(hauteur), h = Demi(x) + (float)hauteur;
			return new Vector2(x, BrancheY + (r.Haut ? -h : h));
		}
		/// <summary>BANC : … la serpe, comptée du bout de la branche.</summary>
		internal static Vector2 PointSerpe(double x, double y) => new(BoutX + (float)x, BoutY + (float)y);

		protected override bool Avancer(double dt)
		{
			bool haut = Souris.Y < BrancheY;
			return _geste.Avancer(dt, new TuteurGeste.Main(Souris.X - BrancheX, Mathf.Abs(Souris.Y - BrancheY) - Demi(Souris.X), haut,
				Souris.X - BoutX, Souris.Y - BoutY, Appui));
		}
	}
}
