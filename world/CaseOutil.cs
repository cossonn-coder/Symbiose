// SYMBIOSE — CaseOutil.cs (sprint INVENTAIRE DES OUTILS ②, D153 §2)
// UNE CASE de l'inventaire des outils portés, sous la palette de gestes. Muette
// (philo #5) : l'icône de l'outil DANS SON ÉTAT (IconeOutil — lame émoussée, manche
// cassé…), ou une case vide dessinée. L'outil ARMÉ (celui que le prochain geste
// emploiera) est surligné comme le geste actif de la palette. Aucun chiffre.
//
// Deux gestes sur une case pleine, branchés par WorldView.Inventaire.cs :
//  • clic DROIT → menu court (Poser au sol / Ranger à l'Atelier) ;
//  • GLISSER la case puis lâcher ailleurs → l'outil est posé au point lâché.
//
// 📖 Pédagogie Godot : un Control qui reçoit l'APPUI d'un bouton de souris « capture »
// la souris jusqu'au relâchement — le relâchement lui revient donc dans _GuiInput même
// si le curseur a quitté la case. C'est ce qui rend le glisser-lâcher possible sans le
// système drag & drop de Godot (fait pour lâcher sur un autre Control, pas sur le monde).

using Godot;

namespace Symbiose
{
	public partial class CaseOutil : Control
	{
		private const int EchelleIcone = 2;        // 16 px logiques ×2 = 32 px dans 44
		private const float SeuilGlisse = 8f;      // px : en deçà, c'est un clic, pas un glisser

		public string Outil { get; private set; }  // null = case vide
		private string[] _etat = System.Array.Empty<string>();
		private bool _arme;
		private Vector2? _appui;                   // position locale de l'appui gauche (ou null)

		/// <summary>Clic droit sur une case pleine (WorldView ouvre le menu).</summary>
		public System.Action<CaseOutil> OnMenu;
		/// <summary>Glisser commencé (l'icône suit la souris) / lâché hors de la case
		/// (position ÉCRAN du lâcher) / annulé (lâché sur la case).</summary>
		public System.Action<string> OnGlisse;
		public System.Action<string, Vector2> OnLache;
		public System.Action OnGlisseAnnule;

		public CaseOutil()
		{
			CustomMinimumSize = new Vector2(GesteIcon.Taille, GesteIcon.Taille);
			MouseFilter = MouseFilterEnum.Stop;
		}

		/// <summary>Remplit la case (outil null = vide). Redessine seulement au changement.</summary>
		public void Poser(string outil, string[] etat, bool arme)
		{
			etat ??= System.Array.Empty<string>();
			if (outil == Outil && arme == _arme && string.Join(",", etat) == string.Join(",", _etat)) return;
			Outil = outil;
			_etat = etat;
			_arme = arme;
			TooltipText = outil == null ? "" : WorldView.NomObjet(outil);   // nom au survol seulement
			QueueRedraw();
		}

		public override void _GuiInput(InputEvent ev)
		{
			if (Outil == null || ev is not InputEventMouseButton mb) return;
			if (mb.ButtonIndex == MouseButton.Right && mb.Pressed)
			{
				OnMenu?.Invoke(this);
				AcceptEvent();
				return;
			}
			if (mb.ButtonIndex != MouseButton.Left) return;
			if (mb.Pressed)
			{
				_appui = mb.Position;
				OnGlisse?.Invoke(Outil);
			}
			else if (_appui is Vector2 a)
			{
				_appui = null;
				bool dehors = !new Rect2(Vector2.Zero, Size).HasPoint(mb.Position);
				if (dehors && mb.Position.DistanceTo(a) > SeuilGlisse) OnLache?.Invoke(Outil, mb.GlobalPosition);
				else OnGlisseAnnule?.Invoke();
			}
			AcceptEvent();
		}

		public override void _Draw()
		{
			var rect = new Rect2(0f, 0f, GesteIcon.Taille, GesteIcon.Taille);
			if (Outil == null)
			{
				// Case vide : un simple cadre sombre — « il reste de la place sur toi ».
				DrawRect(rect, new Color(0.14f, 0.16f, 0.18f, 0.40f), filled: true);
				DrawRect(rect.Grow(-1f), new Color(0.55f, 0.55f, 0.50f, 0.45f), filled: false, width: 1f);
				return;
			}
			DrawRect(rect, _arme ? new Color(0.30f, 0.42f, 0.30f, 0.95f) : new Color(0.14f, 0.16f, 0.18f, 0.85f), filled: true);
			if (_arme) DrawRect(rect, new Color(0.7f, 1f, 0.7f), filled: false, width: 2f);
			ImageTexture tex = IconeOutil.Texture(Outil, _etat, EchelleIcone);
			if (tex == null) return;
			float bord = (GesteIcon.Taille - tex.GetWidth()) / 2f;
			DrawTexture(tex, new Vector2(bord, bord));
		}
	}
}
