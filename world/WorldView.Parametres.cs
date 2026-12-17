// SYMBIOSE — WorldView.Parametres.cs
// Sous-panneau PARAMÈTRES du launcher (sprint « fenêtrage UI » T2). Ouvert par le
// bouton « Paramètres… » du sélecteur (WorldView.Selecteur.cs), il regroupe les
// réglages qui ont un SENS AVANT de monter un monde (décision D-A7 : Paramètres =
// launcher UNIQUEMENT en v1). Deux familles :
//   1. CONFORT (vue) appliqué à la simulation à venir :
//      - Vitesse de sim → écrit `SecondsPerWeek` (champ de démarrage, plage 30-180 s) ;
//      - Ombres → bascule `ShadowsOn` (état persistant honoré chaque frame par le
//        soleil) via la MÊME méthode que la touche O (`ToggleShadows`, aucune
//        duplication de logique).
//   2. INIT passées à `cmd_init` au lancement (mémorisées ici, lues par
//      StartSimulation → SimBridge.Init) :
//      - Graine du monde (écrit `Seed`, défaut 42) ;
//      - Encyclopédie de démarrage (vierge / amorcée / fournie) ;
//      - Carnet interprétatif anticipé (OUI / NON) ;
//      - Vigueur infinie (réglage de TEST, défaut OUI pendant la phase de test).
//
// Depuis le 2026-10-29 (demande Nico) le panneau s'ouvre AUSSI en jeu (touche X) :
// même construction, mais SANS la famille INIT (elle n'a de sens qu'avant
// `cmd_init`). Il porte en plus la case « Régulateur de cadence » (sprint
// FLUIDITÉ PC PARTAGE ②, WorldView.Regulateur.cs), décochée par défaut.
//
// ⚠️ Périmètre volontairement RESTREINT (Simplicity First + D-A7) : les overlays
// debug PUREMENT runtime (heatmaps F6, température sol F7, vie macro I, LOD F9)
// dépendent de couches construites APRÈS le lancement — ils n'ont pas de cible au
// launcher et RESTENT sur leurs touches in-game (D-A7). Seuls les réglages honorés
// dès le démarrage (vitesse, ombres) + les options d'init sont exposés ici. Le
// détail est consigné dans 00_etat.md pour Nico.
//
// 📖 Pédagogie Godot/C# :
//  - Le sous-panneau est un PanelContainer enfant du MÊME CanvasLayer que le
//    sélecteur (`_selecteur`) → il disparaît avec lui au « Lancer » (QueueFree
//    récursif), rien à démonter à la main.
//  - HSlider.ValueChanged / OptionButton.ItemSelected / CheckButton.Toggled :
//    signaux d'UI ; chaque handler écrit directement le champ concerné.
//  - UiScroll.Envelopper : patron transversal du sprint (défile si débordement).

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		// Choix d'INIT mémorisés par le panneau, transmis à `cmd_init` au lancement
		// (StartSimulation → _bridge.Init). Défauts = réglages d'aide de CLAUDE.md
		// (encyclopédie « amorcée », carnet interprétatif NON anticipé).
		private string _encycloDemarrage = "amorcee";
		private bool _carnetAnticipe = false;
		// Réglage de TEST « Vigueur infinie » : les gestes ne coûtent plus rien.
		// Défaut ON tant que dure la phase de test (demande Nico 2026-10-22) — à
		// repasser à false avant de distribuer le jeu.
		private bool _vigueurInfinie = true;
		// Réglage de TEST « Panier offert » (FINITIONS INVENTAIRE ①, D163 g) : un panier
		// à l'appentis dès l'init → 3ᵉ case d'inventaire avant l'Atelier bâti. Défaut OFF.
		private bool _panierOffert = false;

		// Le sous-panneau lui-même (caché par défaut) + le label de la vitesse (mis
		// à jour au fil du slider).
		private PanelContainer _parametres;
		private Label _vitesseLabel;

		// Codes d'encyclopédie dans l'ordre des items de l'OptionButton.
		private static readonly string[] EncycloCodes = { "vierge", "amorcee", "fournie" };

		// Panneau du launcher : caché, révélé par le bouton « Paramètres… ». Ancré à
		// DROITE du panneau launcher (320 de large + marge) pour ne pas le recouvrir.
		private void BuildParametres()
		{
			_parametres = ConstruireParametres(_selecteur, new Vector2(352, 16), enJeu: false);
			_parametres.Visible = false;
		}

		// Construit le panneau sous `parent`. `enJeu` = sans la famille INIT.
		// 📖 Reconstruit à chaque ouverture en jeu (cf. ToggleParametresJeu) : les
		// cases relisent l'état courant (ex. ombres basculées entre-temps par O).
		private PanelContainer ConstruireParametres(Node parent, Vector2 position, bool enJeu)
		{
			var panneau = new PanelContainer();
			panneau.SetAnchorsPreset(Control.LayoutPreset.TopLeft);
			panneau.Position = position;
			panneau.CustomMinimumSize = new Vector2(300, 0);
			parent.AddChild(panneau);

			// Contenu enveloppé dans un ScrollContainer borné (patron T1
			// `UiScroll.Envelopper`) : défile SI le panneau déborde en hauteur.
			var vbox = new VBoxContainer { CustomMinimumSize = new Vector2(300, 0) };
			panneau.AddChild(UiScroll.Envelopper(vbox, 420f));

			vbox.AddChild(new Label
			{
				Text = "Paramètres",
				HorizontalAlignment = HorizontalAlignment.Center,
			});

			// --- Confort : vitesse de simulation (écrit SecondsPerWeek) ---
			_vitesseLabel = new Label();
			vbox.AddChild(_vitesseLabel);
			var vitesse = new HSlider
			{
				MinValue = 30, MaxValue = 180, Step = 1, Value = SecondsPerWeek,
				SizeFlagsHorizontal = Control.SizeFlags.ExpandFill,
			};
			vitesse.ValueChanged += v =>
			{
				SecondsPerWeek = (float)v;
				MajVitesseLabel();
			};
			vbox.AddChild(vitesse);
			MajVitesseLabel();

			// --- Confort : ombres (même bascule que la touche O) ---
			var ombres = new CheckButton { Text = "Ombres", ButtonPressed = ShadowsOn };
			ombres.Toggled += on =>
			{
				// ToggleShadows FLIPPE l'état ; on ne l'appelle que si le nouvel état
				// voulu diffère de l'actuel (évite un double-flip). Réutilise la
				// logique existante (WorldView.Controls.cs), zéro duplication.
				if (on != ShadowsOn) ToggleShadows();
			};
			vbox.AddChild(ombres);

			// --- Confort : régulateur de cadence (WorldView.Regulateur.cs) ---
			// TooltipText = info-bulle native de Godot, affichée au survol.
			var regulateur = new CheckButton
			{
				Text = "Régulateur de cadence",
				ButtonPressed = _regChoix,
				TooltipText = "Pendant la saison, si la simulation prend du retard, l'affichage\n"
					+ "ralentit à 15 images/s pour laisser plus de calcul au moteur.\n"
					+ "Il reprend sa vitesse normale en planification ou dès que tu\n"
					+ "bouges la caméra. Décoché : l'image la plus fluide possible,\n"
					+ "au prix d'une simulation un peu plus lente.",
			};
			regulateur.Toggled += on => { _regChoix = on; _regActif = on; };
			vbox.AddChild(regulateur);

			if (enJeu) return panneau;   // INIT : sans objet une fois le monde lancé

			vbox.AddChild(new HSeparator());

			// --- Init : graine du monde (demande Nico 2026-12-16) ---
			// Écrit `Seed` (Export, défaut 42), lu par StartSimulation → cmd_init et
			// par le décor (DecorLayer.Build). Même graine = même terrain (règle #3).
			// 📖 SpinBox = champ numérique avec flèches ; sa Value est un double,
			// d'où le cast en int (plage bornée à int.MaxValue, donc sans perte).
			vbox.AddChild(new Label { Text = "Graine du monde" });
			var graine = new SpinBox
			{
				MinValue = 0, MaxValue = int.MaxValue, Step = 1, Value = Seed,
				SizeFlagsHorizontal = Control.SizeFlags.ExpandFill,
			};
			graine.ValueChanged += v => Seed = (int)v;
			vbox.AddChild(graine);

			// --- Init : encyclopédie de démarrage ---
			vbox.AddChild(new Label { Text = "Encyclopédie de démarrage" });
			var encyclo = new OptionButton { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
			encyclo.AddItem("vierge");
			encyclo.AddItem("amorcée");
			encyclo.AddItem("fournie");
			encyclo.Selected = 1;   // défaut : amorcée (réglage d'aide CLAUDE.md)
			encyclo.ItemSelected += idx => _encycloDemarrage = EncycloCodes[idx];
			vbox.AddChild(encyclo);

			// --- Init : carnet interprétatif anticipé ---
			var carnet = new CheckButton
			{
				Text = "Carnet interprétatif anticipé",
				ButtonPressed = _carnetAnticipe,
			};
			carnet.Toggled += on => _carnetAnticipe = on;
			vbox.AddChild(carnet);

			// --- Init : Vigueur infinie (réglage de test) ---
			var vigueur = new CheckButton
			{
				Text = "Vigueur infinie (test)",
				ButtonPressed = _vigueurInfinie,
			};
			vigueur.Toggled += on => _vigueurInfinie = on;
			vbox.AddChild(vigueur);

			// --- Init : Panier offert (réglage de test, nouveau jardin seulement) ---
			var panier = new CheckButton { Text = "Panier offert (test)", ButtonPressed = _panierOffert };
			panier.Toggled += on => _panierOffert = on;
			vbox.AddChild(panier);
			return panneau;
		}

		private void MajVitesseLabel()
		{
			_vitesseLabel.Text = $"Vitesse de sim : {SecondsPerWeek:0} s / semaine";
		}

		// Ouvre/ferme le sous-panneau (bouton « Paramètres… » du sélecteur).
		private void ToggleParametres()
		{
			if (_parametres != null) _parametres.Visible = !_parametres.Visible;
		}

		// --- Panneau EN JEU (touche X, Échap le ferme) ---
		// Son propre CanvasLayer (écran, au-dessus du HUD comme la consultation) :
		// le panneau ne bouge pas avec la caméra. Un Control capte les clics
		// (MouseFilter Stop par défaut) → pas de geste déclenché à travers lui,
		// car les gestes passent par _UnhandledInput.
		private CanvasLayer _parametresJeu;

		private bool ParametresJeuOuvert =>
			_parametresJeu != null && IsInstanceValid(_parametresJeu);

		private void ToggleParametresJeu()
		{
			if (ParametresJeuOuvert) { FermerParametresJeu(); return; }
			_parametresJeu = new CanvasLayer { Name = "ParametresJeu", Layer = 11 };
			AddChild(_parametresJeu);
			ConstruireParametres(_parametresJeu, new Vector2(810, 200), enJeu: true);
		}

		private void FermerParametresJeu()
		{
			if (ParametresJeuOuvert) _parametresJeu.QueueFree();
			_parametresJeu = null;
		}
	}
}
