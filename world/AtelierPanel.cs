// SYMBIOSE — AtelierPanel.cs (acquisition ④ ; refondu au sprint OUTILS INCARNÉS ⑦, §4.3, D3)
// L'ATELIER de la maison normande ne VEND plus (on commande au catalogue, onglet Magazine) :
// il CONSTRUIT depuis l'appentis et ENTRETIENT les outils, contre Vigueur.
//   • Outils : chacun dit où il est (en main, rangé, au jardin, au colis) et son état EN
//     MOTS (lame émoussée, rouillé, manche cassé…). Rangé ici :
//     REMPLACER le manche avec un fagot de l'appentis (la matière se choisit : un bouton par
//     fagot qui convient). En main : le RANGER à l'abri. Rangé ou porté non actif : le
//     PRENDRE (FINITIONS INVENTAIRE ① D5) — il arrive en main et son geste principal s'arme.
//   • Construire : un panier d'osier (savoir de vannerie, appris par lettre), des tuteurs
//     (un bouton par fagot qui convient).
//   • Le bâtiment (ATELIER BÂTI ③) : tant que Gaston n'est pas venu, une phrase ; ensuite
//     « Bâtir l'atelier au jardin… » ARME la pose fantôme (WorldView.PoseAtelier.cs, le panneau
//     se ferme) ; posé, son état en mots et « Démonter » (le moteur rend la moitié du bois).
// Les fagots qui conviennent à une recette sont DITS par le pont (`appentis.fagots[*].recettes`) :
// la vue ne connaît aucune règle. Le moteur juge tout (savoir, matière, Vigueur) et répond par
// un message affiché en tête.
//
// INTÉRIEUR ATELIER ④ (D185) : cette page ne sert plus que tant que l'Atelier n'est PAS BÂTI (bâtir, suivre le
// chantier, y renoncer) ; bâti, la pièce la remplace (world/PlacesAtelier.cs, world/GestesEtabli.cs).
//
// 📖 Pédagogie Godot/C# : chaque bouton appelle le pont (synchrone, comme un achat), puis
// `SurReponse` fait appliquer le snapshot joint au monde (WorldView) ; on relit ensuite le
// bloc joueur frais via `Joueur` et on redessine l'onglet. L'ancienne vitrine d'achat
// (`acheter_outil`, refusé par le pont depuis 0.6.33) est retirée de la vue ; le pont garde
// ses méthodes (SimBridge.AcheterOutil/AcheterMateriau).

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class AtelierPanel : VoicePanel
	{
		/// <summary>FENÊTRE MÉTÉO ⑥ : conservé (le Courrier et l'Atelier le branchent encore) ;
		/// plus aucun achat ici ne l'appelle.</summary>
		public System.Action<GDict> SurInstruments;
		/// <summary>Bloc joueur affiché (WorldView `_lastSnap.player`).</summary>
		public System.Func<GDict> Joueur;
		/// <summary>Réponse d'une commande (snapshot joint) → monde (WorldView).</summary>
		public System.Action<GDict> SurReponse;
		/// <summary>« Prendre » accepté (D5) : WorldView arme le geste principal de l'outil.</summary>
		public System.Action<string> SurPris;
		/// <summary>ATELIER BÂTI ③ : WorldView arme la pose fantôme de l'Atelier.</summary>
		public System.Action SurPoserAtelier;

		private string _message;

		public override void _Ready()
		{
			VisibilityChanged += () => { if (IsVisibleInTree() && Bridge != null) Afficher(); };
		}

		protected override void Remplir() => Afficher();

		private void Afficher()
		{
			foreach (Node n in Contenu.GetChildren()) n.QueueFree();
			if (_message != null) Ligne(_message);
			var pl = Joueur?.Invoke();
			var outils = pl != null && pl.ContainsKey("outils") && pl["outils"].VariantType == Variant.Type.Array
				? pl["outils"].AsGodotArray() : new Godot.Collections.Array();
			var ap = pl != null && pl.ContainsKey("appentis") && pl["appentis"].VariantType == Variant.Type.Dictionary
				? pl["appentis"].AsGodotDictionary() : null;
			Titre("Outils");
			if (outils.Count == 0) Ligne("aucun outil à toi pour l'instant");
			foreach (var ov in outils) AfficherOutil(ov.AsGodotDictionary(), ap);
			AfficherBatiment(pl);
			Titre("Construire");
			if (ap == null) { Ligne("(pas d'appentis dans ce jardin)"); return; }
			Bouton("Tresser un panier d'osier", () => Bridge.Construire("panier"));
			foreach (var (id, texte) in Fagots(ap, "tuteurs"))
				Bouton($"Tailler des tuteurs dans : {texte}", () => Bridge.Construire("tuteurs", id));
			if (!PlacesPiece.ParId(pl).ContainsKey("brouette")) Bouton("Monter une brouette", () => Bridge.Construire("brouette"));
		}

		private void AfficherOutil(GDict o, GDict ap)
		{
			string id = o["id"].AsString(), lieu = o["lieu"].AsString();
			var etat = o["etat"].AsGodotArray();
			var pieces = o["pieces"].AsGodotDictionary();
			Ligne($"• {WorldView.NomObjet(id)} — {Lieu(lieu)} — {EtatEnMots(etat)}");
			if (lieu == "appentis" || lieu == "abri" || lieu == "porte")   // D5 : en main + geste armé ; refus → message en tête
				Bouton($"Prendre {LeLa(id)} {WorldView.NomObjet(id)}", () => Bridge.SaisirOutil(id),
					   resp => { if (Applique(resp)) SurPris?.Invoke(id); });
			if (lieu is "main" or "porte" or "suit")   // inventaire ② : tout outil porté se range
				Bouton($"Ranger {LeLa(id)} {WorldView.NomObjet(id)} à l'abri", () => Bridge.RangerOutil(id));
			if (lieu != "appentis" && lieu != "abri") return;   // rangé (appentis visible ① ; abri ①, D185)
			// Affûter est un mini-jeu (MINI-JEUX DE L'ATELIER ②) : il se joue dans la pièce, pas depuis cette page.
			if (Contient(etat, "emousse")) Ligne("   à affûter : cela se fait dans l'abri, sur la pierre");
			bool abime = Contient(etat, "manche_casse") || Contient(etat, "sans_manche") || Contient(etat, "manche_use");
			if (!pieces.ContainsKey("manche") || !abime || ap == null) return;
			var lots = Fagots(ap, "manche");
			if (lots.Count == 0) Ligne("   pas de fagot droit à la bonne grosseur pour un manche");
			foreach (var (lot, texte) in lots)
				Bouton($"   Emmancher avec : {texte}", () => Bridge.Construire("manche", lot, id));
		}

		private static string LeLa(string id) =>
			id is "scie" or "serpe" or "hache" or "pioche" or "beche" or "grelinette" or "brouette" or "pierre" ? "la" : "le";

		// ATELIER BÂTI ③ : le bâtiment lui-même — l'armer, le dire, le démonter. Rien sans `player.atelier`.
		private void AfficherBatiment(GDict pl)
		{
			if (pl == null || !pl.ContainsKey("atelier") || pl["atelier"].VariantType != Variant.Type.Dictionary) return;
			var at = pl["atelier"].AsGodotDictionary();
			Titre("Le bâtiment");
			if (at.ContainsKey("rect"))
			{
				string face = at["face"].AsString();
				Ligne(at["etat"].AsString() == "bati" ? $"l'atelier est bâti, sa porte regarde le {face}"
					: $"le chantier avance, la porte regardera le {face}");
				Bouton("Démonter l'atelier (la moitié du bois revient à l'appentis)", () => Bridge.DemonterAtelier());
				return;
			}
			if (!at["permis"].AsBool()) { Ligne("personne n'est encore venu t'aider à bâtir"); return; }
			Ligne(at["perches"].AsBool() ? "les perches sont prêtes à l'appentis"
				: "il manque encore des perches sèches à l'appentis");
			var b = new Button { Text = "Bâtir l'atelier au jardin…", Alignment = HorizontalAlignment.Left };
			b.Pressed += () => SurPoserAtelier?.Invoke();
			Contenu.AddChild(b);
		}

		// Fagots de l'appentis qui conviennent à `recette` (dit par le pont).
		private static System.Collections.Generic.List<(int, string)> Fagots(GDict ap, string recette)
		{
			var l = new System.Collections.Generic.List<(int, string)>();
			foreach (var fv in ap["fagots"].AsGodotArray())
			{
				var f = fv.AsGodotDictionary();
				if (Contient(f["recettes"].AsGodotArray(), recette)) l.Add((f["id"].AsInt32(), f["texte"].AsString()));
			}
			return l;
		}

		private static bool Contient(Godot.Collections.Array a, string mot)
		{
			foreach (var v in a) if (v.AsString() == mot) return true;
			return false;
		}

		internal static string Lieu(string lieu) => lieu switch   // aussi la bulle de la pièce (PlacesAppentis)
		{
			"main" => "en main", "porte" => "sur toi", "suit" => "te suit", "appentis" => "rangé à l'appentis", "jardin" => "laissé au jardin",
			"atelier" => "rangé à l'atelier", "abri" => "rangé à l'abri",
			"boite" => "dans un colis, à la boîte aux lettres", _ => lieu,
		};

		internal static string EtatEnMots(Godot.Collections.Array etat)   // aussi la bulle de la pièce (PlacesAppentis)
		{
			var mots = new System.Collections.Generic.List<string>();
			foreach (var v in etat)
				mots.Add(v.AsString() switch
				{
					"neuf" => "en bon état", "emousse" => "lame émoussée", "rouille" => "rouillé",
					"manche_use" => "manche fatigué", "manche_casse" => "manche cassé",
					"sans_manche" => "sans manche", var m => m,
				});
			return string.Join(", ", mots);
		}

		private static bool Applique(GDict resp) =>
			resp != null && resp.ContainsKey("result") && resp["result"].AsGodotDictionary()["applied"].AsBool();

		// Un bouton qui appelle le pont, relaie la réponse au monde, relit l'onglet, puis
		// `ensuite` (optionnel) — ce dernier peut fermer le panneau.
		private void Bouton(string texte, System.Func<GDict> appel, System.Action<GDict> ensuite = null)
		{
			var b = new Button { Text = texte, Alignment = HorizontalAlignment.Left };
			b.Pressed += () =>
			{
				var resp = appel();
				_message = resp != null && resp.ContainsKey("result")
					? resp["result"].AsGodotDictionary()["message"].AsString() : "le moteur ne répond pas";
				SurReponse?.Invoke(resp);
				Afficher();
				ensuite?.Invoke(resp);
			};
			Contenu.AddChild(b);
		}

		private void Titre(string t)
		{
			var l = new Label { Text = t };
			l.AddThemeFontSizeOverride("font_size", 22);
			Contenu.AddChild(l);
		}

		private void Ligne(string t) => Contenu.AddChild(new Label
		{
			Text = t, AutowrapMode = TextServer.AutowrapMode.WordSmart, CustomMinimumSize = new Vector2(660, 0),
		});
	}
}
