// SYMBIOSE — MiniJeuEmmancher.cs (sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// EMMANCHER un outil en quatre temps : la souris, et ce qu'elle veut dire à chaque temps. La mesure est dans
// world/EmmanchageGeste.cs, le dessin des quatre scènes dans world/MiniJeuEmmancher.Dessin.cs.
//   0. étau     : tourner autour de la poignée, clic tenu ; lâcher quand le manche tient ;
//   1. plane    : glisser vers la pointe, clic tenu ; revenir clic relâché ;
//   2. maillet  : tenir le clic lève, relâcher frappe ;
//   3. cheville : un clic dans le trou de la douille.
//
// 📖 Pédagogie C# : `partial` découpe UNE classe en deux fichiers. Ici la coupure suit la responsabilité : lire la main
// d'un côté, montrer la matière de l'autre ; les constantes de place servent aux deux.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuEmmancher : MiniJeu
	{
		private const float BoutX = 100f, BoutL = 100f, BrasPoignee = 30f, AxeMort = 6f;
		private static readonly Vector2 Poignee = new(180f, 72f), Trou = new(140f, 78f);

		private readonly EmmanchageGeste _geste;
		private float _barre = 0.6f;   // angle dessiné de la poignée
		private bool _saisie;          // la poignée est tenue
		private Vector2 _plantee;      // où la cheville a été plantée : elle ne suit plus la main
		private int _image;            // compteur d'images, pour animer sans hasard vivant

		public MiniJeuEmmancher(double tolerance) { _geste = new EmmanchageGeste(tolerance); }

		public MiniJeuEmmancher() : this(1.0) { }   // Godot exige un constructeur sans paramètre

		internal EmmanchageGeste Geste => _geste;
		internal override double Q => _geste.Q;
		protected override Vector2I Taille => new(240, 160);
		protected override string Aide => _geste.Temps switch
		{
			0 => "tenir le clic et tourner la poignée pour serrer  ·  lâcher quand le manche tient",
			1 => "tenir le clic et glisser vers la pointe  ·  relâcher pour revenir",
			2 => "tenir le clic pour lever le maillet, relâcher pour frapper  ·  à coups réguliers",
			_ => "un clic pour planter la cheville dans son trou",
		} + "  ·  Échap : reposer";

		/// <summary>BANC : où mettre la souris (pixels d'art) pour tenir la poignée à cet angle.</summary>
		internal static Vector2 PointPoignee(double angle) => Poignee + Vector2.FromAngle((float)angle) * BrasPoignee;
		/// <summary>BANC : … la plane à cet endroit du bout (0 → 1 = la pointe).</summary>
		internal static Vector2 PointPlane(double x) => new(BoutX + (float)x * BoutL, 74f);
		/// <summary>BANC : … la cheville à cette distance du trou.</summary>
		internal static Vector2 PointCheville(double ecart) => Trou + new Vector2((float)ecart, 0f);

		protected override bool Avancer(double dt)
		{
			Vector2 d = Souris - Poignee;
			double angle = d.Length() < AxeMort ? double.NaN : d.Angle(), avant = _geste.Etau.Tours;
			bool fini = _geste.Avancer(dt, new EmmanchageGeste.Main(angle, (Souris.X - BoutX) / BoutL, Souris.DistanceTo(Trou), Appui));
			if (_geste.Temps == 0 && !_geste.EnPause) Tourner(angle, _geste.Etau.Tours - avant);
			if (fini) _plantee = Souris;
			return fini;
		}

		// La barre vient sous la main quand on la saisit, puis tourne avec la vis : à fond ou desserrée, elle bute.
		private void Tourner(double angle, double tours)
		{
			if (Appui && !_saisie && !double.IsNaN(angle)) { _barre = (float)angle; _saisie = true; }
			else if (!Appui) _saisie = false;
			else _barre += (float)(tours * Mathf.Tau);
		}
	}
}
