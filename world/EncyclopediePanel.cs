// SYMBIOSE — EncyclopediePanel.cs (sprint Voix narratives ③ ; multi-règnes D60 ⑥)
// Spécialisation de VoicePanel : l'ENCYCLOPÉDIE naturaliste du joueur, désormais
// MULTI-RÈGNES (D60). Le même panneau porte trois vues : une BARRE DE 7 ONGLETS
// (plante · animal · champignon · concept · technique · outil · geste) qui filtre
// l'index par règne, un INDEX des entrées découvertes du règne courant
// (cliquables), et la FICHE d'une entrée. Tout le texte vient VERBATIM du pont
// Python (SimBridge.Encyclopedie) — le C# ne fabrique aucune phrase (INVARIANT
// « Godot bête », doc §1) : il met en page (onglets, sections, graphe).
//
// 📖 Pédagogie Godot/C# :
//  - On surcharge Remplir() (ossature déjà posée par VoicePanel) et on n'agit
//    que sur `Contenu`. Naviguer onglet ↔ index ↔ fiche = vider `Contenu` puis le
//    re-peupler ; pas de seconde scène, un seul panneau.
//  - L'INDEX est TAGUÉ (① a changé sa forme : liste de dicts {cle, type, titre},
//    plus de strings). On demande au pont l'index déjà FILTRÉ par type
//    (Bridge.Encyclopedie(type: …)) — « Godot bête » : le tri/filtre vit en
//    Python, la vue affiche. Le libellé d'un bouton = le champ `titre`.
//  - La FICHE (Bridge.Encyclopedie(cle) → {cle, type, niveau_max, niveaux,
//    interconnexions?}) se rend selon le type :
//      · plante/concept/technique/outil/geste → niveaux 1..niveau_max verbatim ;
//      · animal/champignon → MONO-niveau : blurb (N1) + section « Interconnexions »
//        (le graphe `interconnexions`). Pas de N2/N3 (cap palier 1).
//  - JSON → clés de dict en CHAÎNE : `niveaux` arrive indexé "1"/"2"/"3".
//  - NAVIGATION entre fiches (retours F5 splats ⑥, D146 r : « sinon l'onglet n'est pas
//    consulté ») : ◀ ▶ dans l'en-tête, flèches gauche/droite du clavier, molette SUR le
//    portrait (ailleurs, la molette fait défiler la fiche). On parcourt l'index du règne
//    courant, en boucle. `_Input` passe AVANT l'interface : on « consomme » la flèche
//    (SetInputAsHandled) pour que le TabContainer ne change pas d'onglet avec elle.

using Godot;

namespace Symbiose
{
	public partial class EncyclopediePanel : VoicePanel
	{
		// Les 8 onglets (règnes + signes, ⑦), dans l'ordre figé (taxonomie QA, kickoff ⑥). Une
		// paire {clé de type protocole, libellé d'onglet affiché}. La clé de type
		// est celle que le pont attend (`msg.type`) et que porte chaque entrée.
		private static readonly (string Type, string Libelle)[] Onglets =
		{
			("plante",     "Plantes"),
			("animal",     "Animaux"),
			("champignon", "Champignons"),
			("concept",    "Concepts"),
			("technique",  "Techniques"),
			("outil",      "Outils"),
			("geste",      "Gestes"),
			("signe",      "Signes"),   // fiche ouverte quand le signe est APPRIS (⑥/⑦)
		};

		// Titres des trois niveaux des fiches 3-niveaux (mise en page seulement — ce
		// ne sont pas des voix : ce sont des étiquettes de rubrique). Les fiches
		// mono (animal/champignon) n'utilisent PAS cette table (cf. AfficherFiche).
		private static readonly string[] TitresNiveau =
			{ "", "Observation", "Biologie", "Écosystème" };

		// Onglet courant : index dans `Onglets`. Défaut = plante (kickoff §À faire).
		private int _ongletActif = 0;

		// Clés de l'index affiché (ordre du pont) et fiche ouverte (null = on est à l'index).
		private readonly System.Collections.Generic.List<string> _cles = new();
		private string _ficheCourante;

		protected override void Remplir()
		{
			AfficherIndex();
		}

		// ---------------------------------------------------------------------
		// BARRE D'ONGLETS — un bouton de filtre par règne, onglet actif surligné
		// ---------------------------------------------------------------------

		private void AjouterBarreOnglets()
		{
			var barre = new HBoxContainer();
			for (int i = 0; i < Onglets.Length; i++)
			{
				int idx = i;                          // capture par valeur (closure)
				var b = new Button
				{
					Text = Onglets[i].Libelle,
					// L'onglet actif reste cliquable mais désactivé (surbrillance
					// standard Godot du bouton disabled = repère visuel « ici »).
					Disabled = (i == _ongletActif),
				};
				b.Pressed += () => { _ongletActif = idx; AfficherIndex(); };
				barre.AddChild(b);
			}
			Contenu.AddChild(barre);
		}

		// ---------------------------------------------------------------------
		// INDEX — entrées découvertes du règne courant (boutons cliquables)
		// ---------------------------------------------------------------------

		private void AfficherIndex()
		{
			ViderContenu();
			AjouterBarreOnglets();

			string type = Onglets[_ongletActif].Type;
			// Index déjà FILTRÉ par le pont (« Godot bête » : pas de filtre local).
			var resp = Bridge.Encyclopedie(type: type);
			var index = resp?["index"].AsGodotArray() ?? new Godot.Collections.Array();
			_ficheCourante = null;
			_cles.Clear();
			if (index.Count == 0)
			{
				Contenu.AddChild(new Label
				{
					Text = "(rien de découvert dans cette catégorie)",
				});
				return;
			}

			foreach (var e in index)
			{
				var entree = e.AsGodotDictionary();
				string cle = entree["cle"].AsString();
				string titre = entree["titre"].AsString();
				_cles.Add(cle);
				var b = new Button
				{
					Text = titre,
					Alignment = HorizontalAlignment.Left,
				};
				b.Pressed += () => AfficherFiche(cle);
				Contenu.AddChild(b);
			}
		}

		// ---------------------------------------------------------------------
		// FICHE — dispatchée par type : 3-niveaux OU mono-niveau + graphe
		// ---------------------------------------------------------------------

		// Ouvre directement une fiche (banc de capture des portraits, ⑦).
		internal void OuvrirFiche(string cle) => AfficherFiche(cle);

		private void AfficherFiche(string cle)
		{
			ViderContenu();
			_ficheCourante = cle;

			// Barre de retour (l'index du règne courant reste à un clic) + fiche voisine.
			var barre = new HBoxContainer();
			var retour = new Button { Text = "◀ Retour à l'index" };
			retour.Pressed += AfficherIndex;
			barre.AddChild(retour);
			barre.AddChild(new Control { SizeFlagsHorizontal = SizeFlags.ExpandFill });
			bool voisines = _cles.Count > 1 && _cles.Contains(cle);
			var prec = new Button { Text = "◀", Disabled = !voisines, TooltipText = "fiche précédente (←)" };
			var suiv = new Button { Text = "▶", Disabled = !voisines, TooltipText = "fiche suivante (→)" };
			prec.Pressed += () => Voisine(-1);
			suiv.Pressed += () => Voisine(+1);
			barre.AddChild(prec);
			barre.AddChild(suiv);
			Contenu.AddChild(barre);

			var resp = Bridge.Encyclopedie(cle);
			// Clé non découverte / réponse nulle → message neutre, jamais de crash
			// (le pont renvoie `fiche = null` dans ce cas).
			var fiche = resp?["fiche"];
			if (fiche == null || fiche.Value.VariantType != Variant.Type.Dictionary)
			{
				Contenu.AddChild(new Label { Text = cle });
				Contenu.AddChild(new Label { Text = "(fiche non débloquée)" });
				return;
			}

			var f = fiche.Value.AsGodotDictionary();

			// Nom affiché (0.6.63) : « le réseau du bois », pas la clé `reseau_bois`.
			var titre = new Label { Text = f["titre"].AsString() };
			titre.AddThemeFontSizeOverride("font_size", 22);
			Contenu.AddChild(titre);

			// Portrait unique d'une fiche animal / champignon (faune & champignons ⑦) ; une
			// plante n'est pas dans ce manifeste (sa rangée par niveau vient plus bas).
			// Ici et non dans AfficherFicheMono : la fiche champignon est en 3 niveaux.
			if (Portraits.Fiche(f["cle"].AsString()) is Control portrait)
				Contenu.AddChild(Molette(portrait));

			// Animal / champignon = fiche MONO-niveau à graphe (champ
			// `interconnexions`). Les autres = fiche 3-niveaux classique.
			if (f.ContainsKey("interconnexions"))
				AfficherFicheMono(f);
			else
				AfficherFicheNiveaux(f);
		}

		// Fiche 3-niveaux (plante · concept · technique · outil · geste) : niveaux
		// 1..niveau_max, dans l'ordre. Clés JSON en chaîne ("1"…).
		private void AfficherFicheNiveaux(Godot.Collections.Dictionary f)
		{
			int niveauMax = f["niveau_max"].AsInt32();
			var niveaux = f["niveaux"].AsGodotDictionary();

			// Portraits des niveaux atteints (D6, splats ⑦) — plantes seulement.
			if (f["type"].AsString() == "plante"
				&& Portraits.Rangee(f["cle"].AsString(), niveauMax) is Control rangee)
				Contenu.AddChild(Molette(rangee));

			for (int n = 1; n <= niveauMax; n++)
			{
				string cle = n.ToString();
				if (!niveaux.ContainsKey(cle))
					continue;   // robustesse : niveau manquant → on saute, pas de crash

				var rubrique = new Label { Text = $"N{n} — {TitresNiveau[n]}" };
				rubrique.AddThemeFontSizeOverride("font_size", 15);
				Contenu.AddChild(rubrique);

				AjouterTexte(niveaux[cle].AsString());
			}
		}

		// Fiche MONO-niveau (animal · champignon, cap palier 1) : le blurb (niveau 1)
		// puis une section « Interconnexions » listant le graphe `interconnexions`
		// (verbatim du pont — `faune_encyclo` / `champignon_encyclo`).
		private void AfficherFicheMono(Godot.Collections.Dictionary f)
		{
			var niveaux = f["niveaux"].AsGodotDictionary();
			if (niveaux.ContainsKey("1"))
				AjouterTexte(niveaux["1"].AsString());

			var liens = f["interconnexions"].AsGodotArray();
			if (liens.Count == 0)
				return;

			var rubrique = new Label { Text = "Interconnexions" };
			rubrique.AddThemeFontSizeOverride("font_size", 15);
			Contenu.AddChild(rubrique);

			foreach (var lien in liens)
				AjouterTexte($"• {lien.AsString()}");
		}

		// Un paragraphe de texte VERBATIM, mis en page (retour à la ligne souple,
		// largeur bornée). Factorise les trois rendus (niveaux, blurb, liens).
		private void AjouterTexte(string texte)
		{
			Contenu.AddChild(new Label
			{
				Text = texte,   // VERBATIM — aucune phrase fabriquée ici
				AutowrapMode = TextServer.AutowrapMode.WordSmart,
				CustomMinimumSize = new Vector2(660, 0),
			});
		}

		// ---------------------------------------------------------------------
		// NAVIGATION — fiche voisine dans l'index du règne courant (en boucle)
		// ---------------------------------------------------------------------

		private void Voisine(int sens)
		{
			int i = _cles.IndexOf(_ficheCourante);
			if (i < 0 || _cles.Count < 2) return;
			AfficherFiche(_cles[(i + sens + _cles.Count) % _cles.Count]);
		}

		// Flèches ← → quand une fiche est ouverte et que cet onglet est visible.
		public override void _Input(InputEvent e)
		{
			if (_ficheCourante == null || !IsVisibleInTree()) return;
			if (e is not InputEventKey { Pressed: true } k) return;
			if (k.Keycode != Key.Left && k.Keycode != Key.Right) return;
			Voisine(k.Keycode == Key.Right ? +1 : -1);
			GetViewport().SetInputAsHandled();
		}

		// La molette SUR le portrait change de fiche (bas = suivante) au lieu de défiler.
		private Control Molette(Control portrait)
		{
			portrait.MouseFilter = MouseFilterEnum.Stop;
			portrait.GuiInput += e =>
			{
				if (e is not InputEventMouseButton { Pressed: true } mb) return;
				if (mb.ButtonIndex != MouseButton.WheelDown && mb.ButtonIndex != MouseButton.WheelUp) return;
				portrait.AcceptEvent();
				Voisine(mb.ButtonIndex == MouseButton.WheelDown ? +1 : -1);
			};
			return portrait;
		}

		private void ViderContenu()
		{
			foreach (Node enfant in Contenu.GetChildren())
				enfant.QueueFree();
		}
	}
}
