// SYMBIOSE — GestesEtabli.cs (sprint INTÉRIEUR ATELIER ④, D185 §4-§5)
// Ce qu'on FAIT à l'atelier, en lignes de menu (world/PlacesAtelier.cs les accroche aux objets) :
//   • sur un outil rangé ici : Affûter (à la pierre, à la meule : une ligne par objet présent),
//     Dérouiller (brosse présente, outil rouillé), Huiler (huile présente, manche entier),
//     Emmancher (manche fatigué, cassé ou absent ; le fagot se choisit) ;
//   • sur l'établi : tresser un panier, tailler des tuteurs (le fagot se choisit), démonter l'atelier.
// Le menu PROPOSE d'après ce qu'on voit ; le moteur JUGE et répond en mots. Pas d'étau, pas de fagot
// droit ? La ligne reste, l'appel part, et c'est le refus du moteur (sans dépense) qui l'explique.
//
// POINT D'ENTRÉE UNIQUE `Jouer` : action → mini-jeu → qualité q ∈ [0, 1] → moteur. Aujourd'hui q = 1.
// Le sprint des mini-jeux (sprint_minijeux_atelier) n'a que CETTE méthode à remplacer. ⚠ Un mini-jeu
// dure : `Choix.Appel` est synchrone, il faudra alors rappeler la pièce à la fin du jeu.
//
// 📖 Pédagogie C# : chaque action est écrite comme une fonction de q (`q => _bridge.Affuter(…, q)`),
// une « lambda » = un pointeur de fonction qui emporte ses paramètres. `Jouer` décide QUAND l'appeler
// et avec quel q, sans savoir de quelle action il s'agit.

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

		/// <summary>TOUTE action de l'atelier passe ici : jouer le geste, en tirer q, l'envoyer au moteur.</summary>
		private static GDict Jouer(System.Func<double, GDict> envoyer) => envoyer(1.0);

		private static Choix Geste(string verbe, System.Func<double, GDict> envoyer) => new(verbe, () => Jouer(envoyer));

		/// <summary>L'entretien d'un outil rangé ici. `present` : l'objet d'établi est-il à l'atelier ?</summary>
		public List<Choix> Entretien(GDict o, HashSet<string> etat, System.Predicate<string> present, GDict appentis)
		{
			var l = new List<Choix>();
			string id = o["id"].AsString();
			if (etat.Contains("emousse"))
			{
				if (present("pierre")) l.Add(Geste("Affûter à la pierre", q => _bridge.Affuter(id, "pierre", q)));
				if (present("meule")) l.Add(Geste("Affûter à la meule", q => _bridge.Affuter(id, "meule", q)));
			}
			if (etat.Contains("rouille") && present("brosse")) l.Add(Geste("Dérouiller", q => _bridge.Derouiller(id, q)));
			bool sans = etat.Contains("manche_casse") || etat.Contains("sans_manche");
			bool manche = o.ContainsKey("pieces") && o["pieces"].AsGodotDictionary().ContainsKey("manche");
			if (manche && !sans && present("huile_lin")) l.Add(Geste("Huiler le manche", q => _bridge.Huiler(id, q)));
			if (sans || etat.Contains("manche_use")) l.Add(AvecFagot("Emmancher", "manche", present("etau") ? appentis : null, id));
			return l;
		}

		/// <summary>Ce que l'établi propose : construire, puis démonter l'atelier.</summary>
		public List<Choix> Etabli(GDict appentis) => new()
		{
			Geste("Tresser un panier d'osier", q => _bridge.Construire("panier", q: q)),
			AvecFagot("Tailler des tuteurs", "tuteurs", appentis, null),
			new Choix("Démonter l'atelier…", null, Suite: new List<Choix>
			{
				new("Oui, démonter (la moitié du bois revient à l'appentis)", Demonter, Fermer: true),
				new("Non, le garder", null, Suite: new List<Choix>()),
			}),
		};

		// Les fagots qui conviennent sont DITS par le pont (`fagots[*].recettes`) : un sous-menu, une ligne
		// par fagot. Aucun → l'appel part sans fagot et le moteur dit ce qui manque.
		private Choix AvecFagot(string verbe, string recette, GDict appentis, string outil)
		{
			var suite = new List<Choix>();
			if (appentis != null)
				foreach (var v in appentis["fagots"].AsGodotArray())
				{
					var f = v.AsGodotDictionary();
					if (!f["recettes"].AsGodotArray().Contains(recette)) continue;
					int lot = f["id"].AsInt32();
					suite.Add(Geste(f["texte"].AsString(), q => _bridge.Construire(recette, lot, outil, q)));
				}
			return suite.Count > 0 ? new Choix(verbe + " avec…", null, Suite: suite)
				: Geste(verbe, q => _bridge.Construire(recette, -1, outil, q));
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
