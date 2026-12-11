// SYMBIOSE — SkyPanel.cs (encart « état du ciel », sprint effondrement météo ④)
// La FENÊTRE DIÉGÉTIQUE sur le ciel : un petit encart, coin haut-droit, qui condense
// ce que le joueur peut LIRE du ciel de la semaine (bloc `ciel` du snapshot, protocole
// 0.5.43, équivalent Python `sim/ciel.py`). PAS un widget de prévision chiffrée
// (« Semaine +1 : 70 % » = INTERDIT, philo #5) : couleur du fond, bancs de nuages,
// halo laiteux, brume basse — le joueur lit le ciel comme un vrai jardinier. L'encart
// S'ASSOMBRIT VISIBLEMENT (vire au plomb) à l'approche du COMPOSÉ catastrophe (la
// `convergence` de ②) → le préavis dramatique rendu perceptible AVANT la frappe.
//
// Masque de maîtrise (§4.2, ENCART MUET D151) : l'encart montre TOUJOURS le ciel (signal
// parfait, plomb et liseré rouge compris) ; ce qui dépend du palier météo, ce sont les MOTS.
//  - paliers 1-2 : MUET, aucun texte sous l'encart (le joueur lit l'image, rien d'autre) ;
//  - palier ≥ 3 (`ciel.lisible`, pont 0.6.29) : ligne de lecture — le libellé du composé s'il
//    approche, sinon le nom de ce que la vignette vient de PEINDRE (SkyVignette.Lecture) ;
//  - palier ≥ 4 (`ciel.nom_compose`) : nom du composé, ligne ambre.
// Les deux gates sont décidés CÔTÉ MOTEUR : Godot reste bête, il écrit ce que le pont autorise.
// La ligne de lecture suit l'image PEINTE (crans lissés), pas la valeur brute du snapshot :
// le texte change en même temps que le dessin, jamais avant (événement `Repeinte`).
//
// 📖 Pédagogie Godot — comme WeatherLayer : un CanvasLayer (coordonnées ÉCRAN, ignore
// la caméra) tient un Node2D peintre (le CanvasLayer ne sait pas _Draw) + un Label
// pour le texte net. Positions/nuages dérivés d'un HASH d'indice → stables, jamais de
// Random (philo #3). L'encart ne calcule aucune météo : il PEINT la donnée du pont.
//
// FENÊTRE MÉTÉO ⑤ : l'encart (vignette, libellés, onglet) est MASQUÉ tant que le joueur
// n'a pas reçu la fenêtre (`player.fenetre_meteo`, pont 0.6.28, lettre du vieux Gaston) —
// `SetDebloquee`. Le défilé F12 et le banc `-Z ciel` le forcent (`ForcerAffichage`). Un clic
// sur l'encart le REPLIE en languette contre le bord droit, un clic sur l'onglet le rouvre
// (état de session, jamais sauvé) ; le clic est CONSOMMÉ (il ne traverse pas vers le monde).
// 📖 `_Input` est appelé sur les enfants AVANT leur parent (WorldView, qui lit ses clics
// monde en `_UnhandledInput`) : `SetInputAsHandled` suffit à couper la propagation.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class SkyPanel : CanvasLayer
	{
		private SkyVignette _vignette;
		private Label _readLabel;    // lecture (palier ≥ 3) — ce que le ciel donne à voir
		private Label _nameLabel;    // interprétation NOMMÉE (gatée maîtrise) — ou vide
		private bool _debloquee;     // le joueur a la fenêtre (snapshot ou lien de lettre)
		private bool _forcee;        // défilé F12 / banc : affiché quoi qu'il en soit
		private bool _lisible;       // `ciel.lisible` : le joueur lit le ciel en mots
		private string _libelleCompose = "";   // libellé médian du composé (priorité), ou vide

		public override void _Ready()
		{
			Layer = 2;   // au-dessus de l'ambiance météo (1) et du monde, avec le HUD
			_vignette = new SkyVignette { Name = "Vignette" };
			AddChild(_vignette);
			_vignette.Repeinte += MajLecture;   // le texte suit l'image repeinte

			// Deux libellés nets SOUS la vignette (le texte dans la grille pixel-art est
			// illisible → on le pose en clair, comme les étiquettes hors SubViewport).
			_readLabel = MakeLabel(20, new Color(0.94f, 0.96f, 1f));
			_nameLabel = MakeLabel(18, new Color(1f, 0.86f, 0.55f));   // ambre = savoir
			AddChild(_readLabel);
			AddChild(_nameLabel);
			LayoutLabels();
			MajVisible();
		}

		/// <summary>Fenêtre débloquée ? Lu au snapshot (`player.fenetre_meteo`) et, sans
		/// attendre, à la réponse de la commande `lettre_action` (⑥).</summary>
		public void SetDebloquee(bool oui)
		{
			if (oui == _debloquee) return;
			_debloquee = oui;
			MajVisible();
		}

		/// <summary>Défilé F12 / banc `-Z ciel` : affiche l'encart même non débloqué.</summary>
		public void ForcerAffichage(bool oui)
		{
			_forcee = oui;
			MajVisible();
		}

		private void MajVisible()
		{
			if (_vignette == null) return;   // avant _Ready : appliqué au _Ready
			Visible = _debloquee || _forcee;
		}

		// Languette : bouton gauche sur l'encart (ou l'onglet) → replie / rouvre. Pression ET
		// relâchement consommés dans la zone, pour qu'aucun geste ne parte dans le jardin.
		public override void _Input(InputEvent ev)
		{
			if (!Visible || ev is not InputEventMouseButton b || b.ButtonIndex != MouseButton.Left) return;
			if (!_vignette.ZoneClic().HasPoint(b.Position)) return;
			if (b.Pressed)
			{
				_vignette.Repliee = !_vignette.Repliee;
				_readLabel.Visible = _nameLabel.Visible = !_vignette.Repliee;
			}
			GetViewport().SetInputAsHandled();
		}

		private static Label MakeLabel(int size, Color color)
		{
			var l = new Label
			{
				HorizontalAlignment = HorizontalAlignment.Right,
				AutowrapMode = TextServer.AutowrapMode.WordSmart,
				CustomMinimumSize = new Vector2(SkyVignette.PanelW, 0f),
			};
			l.AddThemeFontSizeOverride("font_size", size);
			l.AddThemeColorOverride("font_color", color);
			l.AddThemeColorOverride("font_outline_color", Colors.Black);
			l.AddThemeConstantOverride("outline_size", 6);
			return l;
		}

		// Ancrage coin haut-droit : la vignette peint à droite (SkyVignette calcule son
		// rect au viewport), les labels s'alignent sous elle sur la même colonne.
		private void LayoutLabels()
		{
			float w = SkyVignette.PanelW, m = SkyVignette.MarginPx;
			float right = GetViewport().GetVisibleRect().Size.X - m - w;
			float top = SkyVignette.TopPx + SkyVignette.PanelH + 6f;
			_readLabel.Position = new Vector2(right, top);
			_readLabel.Size = new Vector2(w, 0f);
			_nameLabel.Position = new Vector2(right, top + 30f);
			_nameLabel.Size = new Vector2(w, 0f);
		}

		/// <summary>
		/// Applique le bloc `ciel` d'un snapshot (0.5.43). Lecture TOLÉRANTE : un binaire
		/// pré-0.5.43 n'appelle jamais ceci (clé absente) → encart neutre, aucun crash.
		/// </summary>
		public void SetSky(GDict ciel)
		{
			float nebul = ciel.ContainsKey("nebulosite")
				? (float)ciel["nebulosite"].AsDouble() : 0.1f;
			float conv = ciel.ContainsKey("convergence")
				? (float)ciel["convergence"].AsDouble() : 0f;
			string evenement = ciel.ContainsKey("evenement_courant")
				? ciel["evenement_courant"].AsString() : "";
			var compose = ciel.ContainsKey("signe_compose")
				? ciel["signe_compose"].AsGodotArray() : new Godot.Collections.Array();
			_lisible = ciel.ContainsKey("lisible") && ciel["lisible"].AsBool();   // absente → muet
			string nom = ciel.ContainsKey("nom_compose")
						 && ciel["nom_compose"].VariantType != Variant.Type.Nil
				? ciel["nom_compose"].AsString() : null;

			_vignette.SetSky(nebul, conv, evenement, compose.Count > 0);

			// Ligne de LECTURE (palier ≥ 3) : le libellé médian du composé s'il approche,
			// sinon le nom de l'image peinte — relue aussi à chaque repeinte (MajLecture).
			_libelleCompose = compose.Count > 0 ? compose[compose.Count / 2].AsString() : "";
			MajLecture();

			// Ligne NOMMÉE (gatée maîtrise, côté moteur) : le nom du composé si le pont
			// l'a joint ; vide sinon → l'encart reste BRUT sous le palier (§4.2).
			_nameLabel.Text = nom != null ? nom : "";
		}

		// Réécrit la ligne de lecture : vide sous le palier (muet), sinon le composé en
		// priorité, puis ce que montre la dernière image peinte (aucun nommage d'événement).
		private void MajLecture()
		{
			_readLabel.Text = !_lisible ? ""
				: _libelleCompose != "" ? _libelleCompose : _vignette.Lecture;
		}
	}

	// Le peintre (SkyVignette) vit dans world/SkyVignette.cs (pièces splat du ciel depuis
	// FENÊTRE MÉTÉO ⑤, chargées par visuals/CielSplats.cs).
}
