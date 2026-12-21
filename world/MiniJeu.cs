// SYMBIOSE — MiniJeu.cs (sprint MINI-JEUX DE L'ATELIER ②, D185 §5)
// Le CADRE COMMUN des mini-jeux : un médaillon posé sur la pièce (assombrie derrière), au grain de la pièce.
// Une classe fille par action (world/MiniJeuAffuter.cs…) ne dit que :
//   • `Taille` du médaillon (pixels d'art) et `Aide`, la ligne de mots dessous (relue à chaque image : elle peut changer) ;
//   • `Avancer(dt)` : lit `Souris` (pixels d'art du médaillon) et `Appui` (clic gauche tenu) ; vrai = fini ;
//   • `Dessiner(toile)` : l'état courant, redessiné à chaque image ;
//   • `Q` : la qualité du geste, lue une seule fois, à la fin.
// Le cadre fait le reste : agrandir, écouter la souris, laisser voir le résultat un instant, prévenir la pièce.
// ABANDON (Échap ou clic droit, relayés par world/PieceInterieure.cs) : rien n'est envoyé au moteur.
// Une ligne de menu ouvre un mini-jeu par world/MiniJeux.cs (tolérance de la main, geste sûr).
//
// 📖 Pédagogie Godot : ce Control plein écran arrête la souris (MouseFilter Stop) : la pièce, dessous, ne reçoit
// plus rien. Il hérite du ProcessMode Always de la pièce : il vit pendant que le jardin est en pause. Godot livre
// le relâchement au Control qui a reçu l'appui, même si la souris est sortie ; seule la perte de la fenêtre
// (Alt+Tab) peut l'avaler, d'où `_Notification`.
//
// INVARIANT « Godot bête » : le jeu mesure un GESTE ; ce qu'il en advient (lame, Vigueur, juste emploi) est au moteur.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public abstract partial class MiniJeu : Control
	{
		private const double MontrerFinS = 0.9;   // placeholder F5

		/// <summary>La commande du pont, fonction de q (posée par MiniJeux).</summary>
		internal System.Func<double, GDict> Envoyer;
		/// <summary>Vrai = joué jusqu'au bout, faux = abandonné (posé par la pièce).</summary>
		internal System.Action<bool> SurFin;

		protected abstract Vector2I Taille { get; }
		protected abstract string Aide { get; }
		internal abstract double Q { get; }
		protected abstract bool Avancer(double dt);
		private protected abstract void Dessiner(ToileMiniJeu t);

		protected Vector2 Souris { get; private set; }
		protected bool Appui { get; private set; }
		/// <summary>Le geste est fini, on montre le résultat.</summary>
		protected bool Fini => _fin >= 0.0;

		private double _fin = -1.0;
		private bool _ailleurs;   // la fenêtre a perdu le regard (Alt+Tab) : le geste attend, sinon lâcher vaudrait frapper
		private int _k = 1;
		private ToileMiniJeu _toile;
		private TextureRect _image;
		private Label _aide;

		/// <summary>Installe le médaillon ; `k` = pixels écran par pixel d'art (celui de la pièce).</summary>
		internal void Ouvrir(int k)
		{
			SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);   // déjà dans l'arbre : SetAnchorsPreset seul garderait une taille nulle
			MouseFilter = MouseFilterEnum.Stop;
			var voile = new ColorRect { Color = new Color(0.05f, 0.04f, 0.07f, 0.6f), MouseFilter = MouseFilterEnum.Ignore };
			voile.SetAnchorsPreset(LayoutPreset.FullRect);
			AddChild(voile);
			_toile = new ToileMiniJeu(Taille.X, Taille.Y);
			_image = new TextureRect { Texture = _toile.Texture, TextureFilter = TextureFilterEnum.Nearest,
				ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize, MouseFilter = MouseFilterEnum.Ignore };
			AddChild(_image);
			_aide = new Label { Text = Aide, HorizontalAlignment = HorizontalAlignment.Center, MouseFilter = MouseFilterEnum.Ignore };
			AddChild(_aide);
			Disposer(k);
			Redessiner();
		}

		/// <summary>Centre le médaillon (à l'ouverture et quand la fenêtre change).</summary>
		internal void Disposer(int k)
		{
			_k = k;
			Vector2 ecran = GetViewport().GetVisibleRect().Size;
			_image.Size = (Vector2)Taille * k;
			_image.Position = ((ecran - _image.Size) / 2f).Floor();
			_aide.Position = new Vector2(0f, _image.Position.Y + _image.Size.Y + 12f);
			_aide.Size = new Vector2(ecran.X, 30f);
		}

		public override void _Process(double delta)
		{
			if (_toile == null) return;
			if (Fini) _fin += delta;
			else if (!_ailleurs && Avancer(delta)) _fin = 0.0;
			_aide.Text = Aide;
			Redessiner();
			if (_fin >= MontrerFinS) Terminer(true);
		}

		private void Redessiner()
		{
			_toile.Effacer();
			Dessiner(_toile);
			_toile.Montrer();
		}

		/// <summary>Repose l'outil sans rien envoyer au moteur.</summary>
		internal void Abandonner() => Terminer(false);

		private void Terminer(bool joue)
		{
			var f = SurFin;
			SurFin = null;   // une seule fin, quoi qu'il arrive
			f?.Invoke(joue);
		}

		public override void _GuiInput(InputEvent ev)
		{
			if (ev is not InputEventMouse m) return;
			_ailleurs = false;
			Souris = (m.Position - _image.Position) / _k;
			if (ev is InputEventMouseButton { ButtonIndex: MouseButton.Left } g) Appui = g.Pressed;
			else if (ev is InputEventMouseButton { ButtonIndex: MouseButton.Right, Pressed: true }) Abandonner();
			AcceptEvent();
		}

		public override void _Notification(int what)
		{
			if (what == NotificationApplicationFocusOut || what == NotificationWMWindowFocusOut) { Appui = false; _ailleurs = true; }
		}

		/// <summary>BANC : un point du médaillon (pixels d'art) → pixel écran.</summary>
		internal Vector2 VersEcran(Vector2 art) => _image.Position + art * _k;
	}
}
