// SYMBIOSE — CaseOutil.cs (sprint INVENTAIRE DES OUTILS ②, D153 §2)
// UNE CASE de l'inventaire des outils portés, sous la palette de gestes. Muette
// (philo #5) : l'icône de l'outil DANS SON ÉTAT (IconeOutil — lame émoussée, manche
// cassé…), ou une case vide dessinée. Aucun chiffre.
// FINITIONS INVENTAIRE ① (D3) : la case ne se surligne plus (un seul surlignage : le geste
// de la palette) et se lit « ce que je porte », pas « ce que je fais » : une poche de CUIR
// sombre aux coins arrondis, couture claire en pointillé — rien de l'aplat carré des gestes.
//
// Deux gestes sur une case pleine, branchés par WorldView.Inventaire.cs :
//  • clic DROIT → menu court (Poser au sol / Ranger à l'Atelier) ;
//  • GLISSER la case puis lâcher ailleurs → l'outil est posé au point lâché ;
//  • CLIQUER la case (relâché sur elle, sans avoir glissé) → son geste principal s'arme
//    (RELIQUATS INVENTAIRE ① R1, Q6 : curseur = l'outil dans son usure).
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
		// Poche de cuir (D3) : fond, couture, et le cuir plus pâle d'une poche vide.
		private static readonly Color Cuir = new(0.27f, 0.17f, 0.10f, 0.92f), CuirVide = new(0.27f, 0.17f, 0.10f, 0.45f),
			Couture = new(0.78f, 0.62f, 0.40f, 0.85f), Bord = new(0.12f, 0.07f, 0.04f, 0.95f);
		private const int Arrondi = 7;              // rayon des coins (px), les gestes sont carrés
		private int _places = 1;                   // poche double pour ce qui se pousse (broyeur)
		private bool _poche = true;                // faux : la brouette, posée à côté des poches, sans cuir
		private Vector2? _appui;                   // position locale de l'appui gauche (ou null)

		/// <summary>Clic droit sur une case pleine (WorldView ouvre le menu).</summary>
		public System.Action<CaseOutil> OnMenu;
		/// <summary>Glisser commencé (l'icône suit la souris) / lâché hors de la case
		/// (position ÉCRAN du lâcher) / annulé (lâché sur la case).</summary>
		public System.Action<string> OnGlisse;
		public System.Action<string, Vector2> OnLache;
		public System.Action OnGlisseAnnule;
		/// <summary>Clic simple (appui puis relâché sur la case, en deçà du seuil de glisse).</summary>
		public System.Action<string> OnClic;

		public CaseOutil()
		{
			CustomMinimumSize = new Vector2(GesteIcon.Taille, GesteIcon.Taille);
			MouseFilter = MouseFilterEnum.Stop;
		}

		/// <summary>Remplit la case (outil null = vide). Redessine seulement au changement.</summary>
		public void Poser(string outil, string[] etat, int places = 1, bool poche = true)
		{
			etat ??= System.Array.Empty<string>();
			if (outil == Outil && places == _places && poche == _poche && string.Join(",", etat) == string.Join(",", _etat)) return;
			Outil = outil;
			_etat = etat;
			_places = places;
			_poche = poche;
			CustomMinimumSize = new Vector2(Largeur, GesteIcon.Taille);
			TooltipText = outil == null ? "" : WorldView.NomObjet(outil);   // nom au survol seulement
			QueueRedraw();
		}

		// Deux cases et leur intervalle (4 px, séparation de la rangée) pour une poche double.
		private float Largeur => _places * GesteIcon.Taille + (_places - 1) * 4f;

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
				bool glisse = mb.Position.DistanceTo(a) > SeuilGlisse;
				if (dehors && glisse) OnLache?.Invoke(Outil, mb.GlobalPosition);
				else
				{
					OnGlisseAnnule?.Invoke();
					if (!dehors && !glisse) OnClic?.Invoke(Outil);
				}
			}
			AcceptEvent();
		}

		public override void _Draw()
		{
			var rect = new Rect2(0f, 0f, Largeur, GesteIcon.Taille);
			// Poche de cuir : StyleBoxFlat arrondi (bord sombre), puis la couture en pointillé.
			var poche = new StyleBoxFlat { BgColor = Outil == null ? CuirVide : Cuir, BorderColor = Bord };
			poche.SetCornerRadiusAll(Arrondi);
			poche.SetBorderWidthAll(2);
			if (_poche) { DrawStyleBox(poche, rect); DessinerCouture(rect.Grow(-5f)); }
			if (Outil == null) return;   // poche vide : « il reste de la place sur toi »
			ImageTexture tex = IconeOutil.Texture(Outil, _etat, EchelleIcone);
			if (tex == null) return;
			DrawTexture(tex, ((rect.Size - tex.GetSize()) / 2f).Floor());
		}

		// Couture : un point sur deux le long des 4 côtés (2 px plein, 2 px vide), coins exclus.
		private void DessinerCouture(Rect2 r)
		{
			for (float x = r.Position.X + 3f; x < r.End.X - 3f; x += 4f)
			{
				DrawRect(new Rect2(x, r.Position.Y, 2f, 1f), Couture);
				DrawRect(new Rect2(x, r.End.Y - 1f, 2f, 1f), Couture);
			}
			for (float y = r.Position.Y + 3f; y < r.End.Y - 3f; y += 4f)
			{
				DrawRect(new Rect2(r.Position.X, y, 1f, 2f), Couture);
				DrawRect(new Rect2(r.End.X - 1f, y, 1f, 2f), Couture);
			}
		}
	}
}
