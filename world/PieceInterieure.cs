// SYMBIOSE — PieceInterieure.cs (sprint INTÉRIEUR APPENTIS ④, D166, conception §1-§4)
// La PIÈCE INTÉRIEURE plein écran, vue DE FACE (I1) : la pièce elle-même remplace la liste en
// texte (I2). Nœud GÉNÉRIQUE : il ne sait rien de l'appentis — un `IContenuPiece` (table de
// places d'un lieu, ex. world/PlacesAppentis.cs ; l'Atelier au sprint 2) compose la toile et
// rend la liste des OBJETS (bulle en mots, menu de verbes). Le nœud porte le reste :
//   • l'image au grain 1 px d'art = k px écran (k entier, 4 en 1920 × 1080), Nearest, centrée,
//     bandes de fond autour si l'écran n'est pas 16:9 ;
//   • SURVOL → surlignage léger de l'objet + bulle ; CLIC → petit menu de verbes ; la réponse
//     du pont s'affiche en bref, le snapshot joint est appliqué au monde (`SurReponse`), puis
//     la pièce se redessine — SEULEMENT si le bloc joueur a changé (clé `Contenu.Cle`) ;
//   • PAUSE comme les onglets (ConsultationPanel) : sim gelée, pause d'avant restaurée ;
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
		/// <summary>Un verbe du menu : l'appel au pont ; s'il est appliqué, la pièce se ferme
		/// d'abord si `Fermer`, puis `SiApplique` (ex. armer le geste de l'outil pris).</summary>
		public sealed record Choix(string Verbe, System.Func<GDict> Appel, bool Fermer = false, System.Action SiApplique = null);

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
		}

		public override void _Process(double delta)
		{
			if (_image != null && GetViewport().GetVisibleRect().Size != _ecran) Disposer();   // fenêtre redimensionnée
		}

		private int ObjetSous(Vector2 ecran)
		{
			var p = (Vector2I)((ecran - _origine) / _k).Floor();
			int id = _toile.IdEn(p);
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
			_bulleTexte.CustomMinimumSize = new Vector2(_objets[id].Bulle.Length > 40 ? 360f : 0f, 0f);   // courte : à sa taille
			_bulle.ResetSize();
			Placer(_bulle, ecran + new Vector2(18f, 18f));
		}

		/// <summary>Clic gauche au pixel écran `ecran` : menu de l'objet (aussi appelé par le banc).</summary>
		internal void Cliquer(Vector2 ecran)
		{
			_menu.Visible = false;
			int id = ObjetSous(ecran);
			if (id < 0 || _objets[id].Menu.Count == 0) { Survoler(ecran); return; }
			var vb = _menu.GetChild<VBoxContainer>(0);
			foreach (Node n in vb.GetChildren()) n.QueueFree();
			foreach (var ch in _objets[id].Menu)
			{
				var b = new Button { Text = ch.Verbe, Alignment = HorizontalAlignment.Left };
				b.Pressed += () => Agir(ch);
				vb.AddChild(b);
			}
			_bulle.Visible = false;
			_menu.Visible = true;
			_menu.ResetSize();
			Placer(_menu, ecran + new Vector2(8f, 8f));
		}

		private void Agir(Choix ch)
		{
			_menu.Visible = false;
			var resp = ch.Appel();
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
			if (_menu.Visible) _menu.Visible = false;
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
