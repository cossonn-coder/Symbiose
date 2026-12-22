// SYMBIOSE — GestesEtabli.cs (sprint INTÉRIEUR ATELIER ④, D185 §4-§5)
// Ce qu'on FAIT à l'atelier, en lignes de menu (world/PlacesAtelier.cs les accroche aux objets) :
//   • sur un outil rangé ici : Affûter (à la pierre, à la meule : une ligne par objet présent),
//     Dérouiller (brosse présente, outil rouillé), Huiler (huile présente, manche entier),
//     Emmancher (manche fatigué, cassé ou absent ; le fagot se choisit) ;
//   • sur l'établi : tresser un panier, tailler des tuteurs (le fagot se choisit), monter une brouette (celui des
//     brancards se choisit ; pas de mini-jeu), démonter l'atelier.
// Le menu PROPOSE d'après ce qu'on voit ; le moteur JUGE et répond en mots. Pas d'étau, pas de fagot
// droit ? La ligne reste, l'appel part, et c'est le refus du moteur (sans dépense) qui l'explique.
//
// ACTION → MINI-JEU → qualité q ∈ [0, 1] → moteur : toutes les lignes viennent de world/MiniJeux.cs. Quand le pont dit
// DÉJÀ que l'action sera refusée (pas d'osier, pas de fagot, tuteurs déjà taillés), on ne fait pas jouer pour rien :
// `Refus` envoie l'appel tout de suite, et le moteur répond.
//
// 📖 Pédagogie C# : chaque action est écrite comme une fonction de q (`q => _bridge.Affuter(…, q)`),
// une « lambda » = un pointeur de fonction qui emporte ses paramètres. Celui qui la reçoit décide QUAND
// l'appeler et avec quel q, sans savoir de quelle action il s'agit.

using System.Collections.Generic;
using GDict = Godot.Collections.Dictionary;
using Choix = Symbiose.PieceInterieure.Choix;

namespace Symbiose
{
	internal sealed class GestesEtabli
	{
		private readonly SimBridge _bridge;
		private readonly System.Action<string> _dire;   // un mot au jardin, quand la pièce se ferme

		public GestesEtabli(SimBridge bridge, System.Action<string> dire) { _bridge = bridge; _dire = dire; }

		// Un refus certain, dit par le moteur : pas de mini-jeu devant.
		private Choix Refus(string verbe, string recette, string outil = null) => new(verbe, () => _bridge.Construire(recette, -1, outil));

		/// <summary>L'entretien d'un outil rangé ici. `present` : l'objet d'établi est-il à l'atelier ?</summary>
		public List<Choix> Entretien(GDict o, HashSet<string> etat, System.Predicate<string> present, GDict joueur)
		{
			var l = new List<Choix>();
			string id = o["id"].AsString();
			if (etat.Contains("emousse"))
			{
				if (present("pierre")) l.AddRange(MiniJeux.Affuter(_bridge, joueur, id, "pierre", "Affûter à la pierre"));
				if (present("meule")) l.AddRange(MiniJeux.Affuter(_bridge, joueur, id, "meule", "Affûter à la meule"));
			}
			if (etat.Contains("rouille") && present("brosse")) l.AddRange(MiniJeux.Derouiller(_bridge, joueur, o));
			bool sans = etat.Contains("manche_casse") || etat.Contains("sans_manche");
			bool manche = o.ContainsKey("pieces") && o["pieces"].AsGodotDictionary().ContainsKey("manche");
			if (manche && !sans && present("huile_lin")) l.AddRange(MiniJeux.Huiler(_bridge, joueur, id));
			if (sans || etat.Contains("manche_use")) l.Add(AvecFagot("Emmancher", "manche", present("etau") ? PlacesPiece.Appentis(joueur) : null, id, joueur));
			return l;
		}

		/// <summary>Ce que l'établi propose : construire, puis démonter l'atelier.</summary>
		public List<Choix> Etabli(GDict joueur)
		{
			const string Tresser = "Tresser un panier d'osier";
			var appentis = PlacesPiece.Appentis(joueur);
			bool osier = appentis != null && appentis["osier"].AsBool(), tailles = PlacesPiece.Liste(joueur, "materiel_possede").Contains("tuteurs");
			var l = new List<Choix>();
			if (osier) l.AddRange(MiniJeux.Panier(_bridge, joueur, Tresser)); else l.Add(Refus(Tresser, "panier"));
			l.Add(AvecFagot("Tailler des tuteurs", "tuteurs", tailles ? null : appentis, null, joueur));
			if (!PlacesPiece.ParId(joueur).ContainsKey("brouette")) l.Add(Brouette(appentis));   // une seule par jardinier
			l.Add(new Choix("Démonter l'atelier…", null, Suite: new List<Choix>
			{
				new("Oui, démonter (la moitié du bois revient à l'appentis)", Demonter, Fermer: true),
				new("Non, le garder", null, Suite: new List<Choix>()),
			}));
			return l;
		}

		// La brouette : bois en suffisance (dit par le pont) → le fagot des brancards ; sinon l'appel part et le moteur refuse.
		private Choix Brouette(GDict appentis)
		{
			var suite = new List<Choix>();
			if (appentis != null && appentis.ContainsKey("bois_brouette") && appentis["bois_brouette"].AsBool())
				foreach (var v in appentis["fagots"].AsGodotArray())
				{
					var f = v.AsGodotDictionary();
					if (!f["recettes"].AsGodotArray().Contains("brouette")) continue;
					int lot = f["id"].AsInt32();
					suite.Add(new Choix("brancards : " + f["texte"].AsString(), () => _bridge.Construire("brouette", lot)));
				}
			return suite.Count > 0 ? new Choix("Monter une brouette avec…", null, Suite: suite) : Refus("Monter une brouette", "brouette");
		}

		// Les fagots qui conviennent sont DITS par le pont (`fagots[*].recettes`) : un sous-menu, une ligne
		// par fagot (et son « geste sûr » s'il est acquis). Aucun → l'appel part sans fagot, sans mini-jeu, et le moteur
		// dit ce qui manque.
		private Choix AvecFagot(string verbe, string recette, GDict appentis, string outil, GDict joueur)
		{
			var suite = new List<Choix>();
			if (appentis != null)
				foreach (var v in appentis["fagots"].AsGodotArray())
				{
					var f = v.AsGodotDictionary();
					if (!f["recettes"].AsGodotArray().Contains(recette)) continue;
					int lot = f["id"].AsInt32();
					string texte = f["texte"].AsString();
					suite.AddRange(recette == "manche" ? MiniJeux.Emmancher(_bridge, joueur, outil, lot, texte) : MiniJeux.Tuteurs(_bridge, joueur, lot, texte));
				}
			return suite.Count > 0 ? new Choix(verbe + " avec…", null, Suite: suite)
				: Refus(verbe, recette, outil);
		}

		// Démonté : la pièce n'existe plus, elle se ferme ; la phrase du moteur passe au jardin.
		private GDict Demonter()
		{
			var resp = _bridge.DemonterAtelier();
			if (resp != null && resp.ContainsKey("result")) _dire?.Invoke(resp["result"].AsGodotDictionary()["message"].AsString());
			return resp;
		}
	}
}
