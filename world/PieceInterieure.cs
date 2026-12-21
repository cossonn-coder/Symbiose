// SYMBIOSE — PieceInterieure.cs (sprint INTÉRIEUR APPENTIS ④, D166, conception §1-§4)
// La PIÈCE INTÉRIEURE plein écran, en perspective depuis D185 : la pièce elle-même remplace la liste en
// texte (I2). Nœud GÉNÉRIQUE : il ne sait rien de l'appentis — un `IContenuPiece` (table de
// places d'un lieu : world/PlacesAbri.cs, world/PlacesAppentis.cs) compose la toile et
// rend la liste des OBJETS (bulle en mots, menu de verbes). Le nœud porte le reste :
//   • l'image au grain 1 px d'art = k px écran (k entier, 4 en 1920 × 1080), Nearest, centrée,
//     bandes de fond autour si l'écran n'est pas 16:9 ;
//   • SURVOL → surlignage léger de l'objet + bulle ; CLIC → petit menu de verbes ; la réponse
//     du pont s'affiche en bref, le snapshot joint est appliqué au monde (`SurReponse`), puis
//     la pièce se redessine — SEULEMENT si le bloc joueur a changé (clé `Contenu.Cle`) ;
//   • VISÉE TOLÉRANTE (PERSPECTIVE ④, D185) : le pixel exact d'abord, sinon l'objet le plus proche à
//     `ToleranceArt` pixels d'art — chaque outil répond, même fin comme le greffoir ;
//   • PAUSE comme les onglets (ConsultationPanel) : sim gelée, pause d'avant restaurée ;
//   • MINI-JEU (MINI-JEUX DE L'ATELIER ②, D185) : une ligne `Jeu` ouvre un médaillon (world/MiniJeu.cs) ; la commande
//     ne part qu'à la FIN du jeu, et sa réponse suit le même chemin ; Échap y renonce sans rien envoyer ;
//   • FERMER : Échap, clic droit hors objet, ou le bouton discret « ✕ ».
//
// 📖 Pédagogie Godot : un CanvasLayer (couche 10, au-dessus du monde et du HUD) dont l'enfant
// `_zone` (Control plein écran, MouseFilter Stop) avale tous les clics : aucun geste ne part
// au jardin derrière. ProcessMode Always : la pièce vit pendant que l'arbre est en pause.
//
// INVARIANT « Godot bête » : aucune règle ici, le moteur juge chaque verbe.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	/// <summary>Le contenu d'une pièce : son décor et ses places (un par lieu).</summary>
	internal interface IContenuPiece
	{
		/// <summary>Taille de la toile, en pixels d'art.</summary>
		Vector2I Cadre { get; }
		/// <summary>Clé du bloc joueur lu (redessin seulement si elle change).</summary>
		string Cle(GDict joueur);
		/// <summary>Compose la pièce ; l'objet n° i de la liste porte l'identité i dans la toile.</summary>
		List<PieceInterieure.Objet> Composer(ToileInterieure toile, GDict joueur);
	}

	public partial class PieceInterieure : CanvasLayer
	{
		/// <summary>Un verbe du menu (`Appel` null = ligne INACTIVE, qui dit seulement où cela se fait) : l'appel au pont ; s'il est appliqué, la pièce se ferme
		/// d'abord si `Fermer`, puis `SiApplique` (ex. armer le geste de l'outil pris). `Suite` (INTÉRIEUR ATELIER ④) : la
		/// ligne ouvre un second menu à la place du premier (choix du fagot, confirmation) ; suite vide = renoncer. `Jeu` : la ligne ouvre un
		/// mini-jeu, qui porte l'appel au pont (fonction de la qualité du geste).</summary>
		public sealed record Choix(string Verbe, System.Func<GDict> Appel, bool Fermer = false, System.Action SiApplique = null,
			List<Choix> Suite = null, System.Func<MiniJeu> Jeu = null)
		{
			public bool Actif => Appel != null || Suite != null || Jeu != null;
		}

		/// <summary>Un objet cliquable : sa bulle en mots, ses verbes (vide = bulle seule).</summary>
		public sealed class Objet
		{
			public string Bulle;
			public readonly List<Choix> Menu = new();
		}

		internal IContenuPiece Contenu;
		/// <summary>Bloc joueur affiché (WorldView `_lastSnap.player`).</summary>
		public System.Func<GDict> Joueur;
		/// <summary>Réponse d'une commande (snapshot joint) → monde (WorldView).</summary>
		public System.Action<GDict> SurReponse;

		private const int ToleranceArt = 6;   // placeholder F5 : 24 px écran à ×4
		private static readonly Color Fond = Color.Color8(0x20, 0x1c, 0x22);
		private bool _pauseAvant;
		private System.Action _onFerme;
		private ToileInterieure _toile;
		private List<Objet> _objets = new();
		private string _cle;
		private int _k = 4, _survol = -1;
		private Vector2 _origine, _ecran;
		private Control _zone;
		private TextureRect _image, _voile;
		private PanelContainer _bulle, _menu;
		private Label _bulleTexte, _message;
		private Button _fermer;
		private MiniJeu _jeu;

		/// <summary>Construit la pièce, gèle la sim (pause d'avant mémorisée), dessine.</summary>
		public void Ouvrir(System.Action onFerme = null)
		{
			_onFerme = onFerme;
			Layer = 10;
			ProcessMode = ProcessModeEnum.Always;
			_pauseAvant = GetTree().Paused;
			GetTree().Paused = true;
			var fond = new ColorRect { Color = Fond, MouseFilter = Control.MouseFilterEnum.Ignore };
			fond.SetAnchorsPreset(Control.LayoutPreset.FullRect);
			AddChild(fond);
			_image = new TextureRect { TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
				ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize, MouseFilter = Control.MouseFilterEnum.Ignore };
			_voile = new TextureRect { TextureFilter = CanvasItem.TextureFilterEnum.Nearest,
				ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize, MouseFilter = Control.MouseFilterEnum.Ignore };
			AddChild(_image);
			AddChild(_voile);
			_zone = new Control { MouseFilter = Control.MouseFilterEnum.Stop };
			_zone.SetAnchorsPreset(Control.LayoutPreset.FullRect);
			_zone.GuiInput += SurEntree;
			AddChild(_zone);
			_message = new Label { MouseFilter = Control.MouseFilterEnum.Ignore };
			_message.AddThemeFontSizeOverride("font_size", 22);
			AddChild(_message);
			_fermer = new Button { Text = "✕", Flat = true, TooltipText = "" };
			_fermer.Pressed += Fermer;
			AddChild(_fermer);
			_bulle = Cadre(out var vb);
			_bulleTexte = new Label { AutowrapMode = TextServer.AutowrapMode.WordSmart, CustomMinimumSize = new Vector2(360, 0) };
			vb.AddChild(_bulleTexte);
			// La bulle ne capte JAMAIS la souris : ouverte, elle recouvrait l'objet voisin et avalait son clic.
			_bulle.MouseFilter = vb.MouseFilter = _bulleTexte.MouseFilter = Control.MouseFilterEnum.Ignore;
			_menu = Cadre(out _);
			Rafraichir(force: true);
			GD.Print("[PieceInterieure] ouverte (sim en pause).");
		}

		private PanelContainer Cadre(out VBoxContainer vb)
		{
			var p = new PanelContainer { Visible = false, MouseFilter = Control.MouseFilterEnum.Stop };
			vb = new VBoxContainer();
			p.AddChild(vb);
			AddChild(p);
			return p;
		}

		/// <summary>Relit le bloc joueur ; recompose la toile seulement s'il a changé.</summary>
		public void Rafraichir(bool force = false)
		{
			var pl = Joueur?.Invoke();
			string cle = Contenu.Cle(pl);
			if (!force && cle == _cle) return;
			_cle = cle;
			var c = Contenu.Cadre;
			_toile = new ToileInterieure(c.X, c.Y, Fond);
			_objets = Contenu.Composer(_toile, pl);
			_image.Texture = ImageTexture.CreateFromImage(_toile.Image());
			_survol = -1;
			_voile.Texture = null;
			Disposer();
		}

		// Échelle entière qui tient dans l'écran, image centrée (bandes de fond autour).
		private void Disposer()
		{
			Vector2 ecran = _ecran = GetViewport().GetVisibleRect().Size;
			var c = Contenu.Cadre;
			_k = Mathf.Max(1, Mathf.FloorToInt(Mathf.Min(ecran.X / c.X, ecran.Y / c.Y)));
			Vector2 taille = new Vector2(c.X, c.Y) * _k;
			_origine = ((ecran - taille) / 2f).Floor();
			foreach (var t in new[] { _image, _voile }) { t.Position = _origine; t.Size = taille; }
			_fermer.Position = _origine + new Vector2(taille.X - 48f, 8f);
			_message.Position = _origine + new Vector2(16f, taille.Y - 44f);
			_jeu?.Disposer(_k);
		}

		public override void _Process(double delta)
		{
			if (_image != null && GetViewport().GetVisibleRect().Size != _ecran) Disposer();   // fenêtre redimensionnée
		}

		private int ObjetSous(Vector2 ecran)
		{
			var p = (Vector2I)((ecran - _origine) / _k).Floor();
			int id = _toile.IdProche(p, ToleranceArt);
			return id >= 0 && id < _objets.Count ? id : -1;
		}

		/// <summary>Survol au pixel écran `ecran` : surlignage + bulle (aussi appelé par le banc).</summary>
		internal void Survoler(Vector2 ecran)
		{
			int id = ObjetSous(ecran);
			if (id != _survol)
			{
				_survol = id;
				_voile.Texture = id < 0 ? null : ImageTexture.CreateFromImage(_toile.Surlignage(id));
			}
			_bulle.Visible = id >= 0 && !_menu.Visible && !string.IsNullOrEmpty(_objets[id].Bulle);
			if (!_bulle.Visible) return;
			_bulleTexte.Text = _objets[id].Bulle;
			// Courte : à sa taille, SANS retour à la ligne (avec, une largeur minimale nulle l'écrivait à la verticale).
			bool longue = _objets[id].Bulle.Length > 40;
			_bulleTexte.AutowrapMode = longue ? TextServer.AutowrapMode.WordSmart : TextServer.AutowrapMode.Off;
			_bulleTexte.CustomMinimumSize = new Vector2(longue ? 360f : 0f, 0f);
			_bulle.ResetSize();
			Placer(_bulle, ecran + new Vector2(18f, 18f));
		}

		/// <summary>Clic gauche au pixel écran `ecran` : menu de l'objet (aussi appelé par le banc).</summary>
		internal void Cliquer(Vector2 ecran)
		{
			_menu.Visible = false;
			int id = DernierClic = ObjetSous(ecran);
			if (id < 0 || _objets[id].Menu.Count == 0) { Survoler(ecran); return; }
			OuvrirMenu(_objets[id].Menu, ecran + new Vector2(8f, 8f));
		}

		private void OuvrirMenu(List<Choix> lignes, Vector2 ou)
		{
			var vb = _menu.GetChild<VBoxContainer>(0);
			foreach (Node n in vb.GetChildren()) { vb.RemoveChild(n); n.QueueFree(); }   // retirés tout de suite : la taille du menu suit
			foreach (var ch in lignes)
			{
				var b = new Button { Text = ch.Verbe, Alignment = HorizontalAlignment.Left, Disabled = !ch.Actif };
				b.Pressed += () => Agir(ch);
				vb.AddChild(b);
			}
			_bulle.Visible = false;
			_menu.Visible = true;
			_menu.ResetSize();
			Placer(_menu, ou);
		}

		private void Agir(Choix ch)
		{
			_menu.Visible = false;
			if (ch.Suite != null)
			{
				if (ch.Suite.Count > 0) OuvrirMenu(ch.Suite, _menu.Position);
				return;
			}
			if (ch.Jeu != null) Jouer(ch);
			else Repondre(ch, ch.Appel());
		}

		// Un mini-jeu DURE : on rend la main à Godot, et c'est `SurFin` qui reprend là où un appel direct aurait continué.
		private void Jouer(Choix ch)
		{
			_message.Text = "";
			var jeu = _jeu = ch.Jeu();
			jeu.SurFin = joue =>
			{
				_jeu = null;
				jeu.QueueFree();
				if (joue) Repondre(ch, jeu.Envoyer(jeu.Q));
			};
			AddChild(jeu);
			jeu.Ouvrir(_k);
		}

		// La réponse du pont : dite en bref, appliquée au monde, puis la pièce se ferme ou se redessine.
		private void Repondre(Choix ch, GDict resp)
		{
			bool fait = resp != null && resp.ContainsKey("result") && resp["result"].AsGodotDictionary()["applied"].AsBool();
			_message.Text = resp != null && resp.ContainsKey("result")
				? resp["result"].AsGodotDictionary()["message"].AsString() : "le moteur ne répond pas";
			SurReponse?.Invoke(resp);
			if (fait && ch.Fermer) Fermer();
			else Rafraichir();
			if (fait) ch.SiApplique?.Invoke();
		}

		/// <summary>BANC (WorldView.BancPiece.cs) : un point ÉCRAN sur le 1er objet dont la bulle contient
		/// `debut` — le pixel visible le plus proche du centre de sa boîte ; null si absent.</summary>
		internal Vector2? PointDe(string debut)
		{
			int id = _objets.FindIndex(o => o.Bulle != null && o.Bulle.Contains(debut));
			if (id < 0 || !_toile.Bornes.TryGetValue(id, out var b)) return null;
			Vector2 c = b.GetCenter(), best = default;
			float d = float.MaxValue;
			for (int y = b.Position.Y; y < b.End.Y; y++)
				for (int x = b.Position.X; x < b.End.X; x++)
					if (_toile.Ids[y * _toile.W + x] == id && c.DistanceSquaredTo(new Vector2(x, y)) < d)
					{ d = c.DistanceSquaredTo(new Vector2(x, y)); best = new Vector2(x, y); }
			return d == float.MaxValue ? null : _origine + (best + new Vector2(0.5f, 0.5f)) * _k;
		}

		/// <summary>BANC : l'objet visé par le dernier clic gauche (−1 = aucun).</summary>
		internal int DernierClic { get; private set; } = -1;

		/// <summary>BANC : les objets de la pièce, dans l'ordre de pose.</summary>
		internal IReadOnlyList<Objet> Objets => _objets;

		/// <summary>BANC : le point ÉCRAN vide (décor) le plus loin de l'objet qui le vise encore — la tolérance.</summary>
		internal Vector2? PointACote(string debut)
		{
			int id = _objets.FindIndex(o => o.Bulle != null && o.Bulle.Contains(debut));
			if (id < 0 || !_toile.Bornes.TryGetValue(id, out var b)) return null;
			for (int m = ToleranceArt; m > 0; m--)
				for (int y = b.Position.Y; y < b.End.Y; y++)
					foreach (int x in new[] { b.Position.X - m, b.End.X - 1 + m })
						if ((_toile.IdEn(new Vector2I(x, y)) is var sous && sous < 0 || _toile.Fonds.Contains(sous)) && sous != id && _toile.IdProche(new Vector2I(x, y), ToleranceArt) == id)
							return _origine + new Vector2(x + 0.5f, y + 0.5f) * _k;
			return null;
		}

		/// <summary>BANC : les boutons du menu ouvert (vide si aucun menu).</summary>
		internal List<Button> BoutonsMenu()
		{
			var l = new List<Button>();
			if (_menu.Visible) foreach (Node n in _menu.GetChild(0).GetChildren()) if (n is Button b) l.Add(b);
			return l;
		}

		/// <summary>BANC : le mini-jeu ouvert (null si aucun).</summary>
		internal MiniJeu JeuOuvert => _jeu;

		/// <summary>BANC : la dernière réponse du moteur affichée.</summary>
		internal string MessageAffiche => _message.Text;

		// Un cadre flottant près de la souris, gardé dans l'écran.
		private void Placer(Control c, Vector2 voulu)
		{
			Vector2 ecran = GetViewport().GetVisibleRect().Size, t = c.GetCombinedMinimumSize();
			c.Position = new Vector2(Mathf.Min(voulu.X, ecran.X - t.X - 4f), Mathf.Min(voulu.Y, ecran.Y - t.Y - 4f));
		}

		private void SurEntree(InputEvent ev)
		{
			if (ev is InputEventMouseMotion mm) { if (!_menu.Visible) Survoler(mm.Position); return; }
			if (ev is not InputEventMouseButton mb || !mb.Pressed) return;
			if (mb.ButtonIndex == MouseButton.Left) Cliquer(mb.Position);
			else if (mb.ButtonIndex == MouseButton.Right)
			{
				if (_menu.Visible) _menu.Visible = false;
				else if (ObjetSous(mb.Position) < 0) Fermer();
			}
		}

		public override void _Input(InputEvent ev)
		{
			if (ev is not InputEventKey k || !k.Pressed || k.Echo || k.Keycode != Key.Escape) return;
			GetViewport().SetInputAsHandled();
			if (_jeu != null) _jeu.Abandonner();
			else if (_menu.Visible) _menu.Visible = false;
			else Fermer();
		}

		/// <summary>Ferme la pièce et restaure l'état de pause d'avant ouverture.</summary>
		public void Fermer()
		{
			if (IsQueuedForDeletion()) return;
			GetTree().Paused = _pauseAvant;
			_onFerme?.Invoke();
			GD.Print("[PieceInterieure] fermée (état de pause restauré).");
			QueueFree();
		}
	}
}
