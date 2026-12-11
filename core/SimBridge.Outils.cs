// SYMBIOSE — SimBridge.Outils.cs (partial de SimBridge, sprint OUTILS INCARNÉS ⑦)
// Les commandes du pont qui touchent aux OBJETS-OUTILS, à l'appentis et au catalogue
// (protocole 0.6.30 → 0.6.33, `tools/simserver/outils_pont.py`, `appentis_pont.py`,
// `catalogue_pont.py`). Toutes répondent comme `saisir_outil` :
// `{result: {applied, message, vigueur, vigueur_max, en_main, pris?}, snapshot}`.
//
// 📖 Pédagogie C# : `partial` découpe UNE classe en plusieurs fichiers — le compilateur
// les recolle. SimBridge.cs garde le tube (Request) ; ce fichier n'ajoute que des
// raccourcis, un par commande. Le snapshot joint passe par le DELTA (comme `action`) :
// la vue n'a qu'un chemin pour appliquer un monde frais, quelle que soit la commande.
//
// La vue ne pré-valide rien : le moteur juge (outil absent, Vigueur, matière…).

using System.Collections.Generic;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public sealed partial class SimBridge
	{
		/// <summary>Commandes dont la réponse porte un snapshot à recevoir en delta.</summary>
		private static readonly HashSet<string> CommandesOutils = new()
		{
			"saisir_outil", "reposer_outil", "ranger_outil", "affuter",
			"construire", "commander_objet", "prendre_colis",
		};

		/// <summary>Met l'outil en main (clic sur l'objet au jardin, ou palette s'il est rangé).</summary>
		public GDict SaisirOutil(string outil) =>
			Request(new GDict { ["cmd"] = "saisir_outil", ["outil"] = outil });

		/// <summary>Repose l'outil tenu là où on s'en est servi en dernier (le moteur décide).</summary>
		public GDict ReposerOutil() => Request(new GDict { ["cmd"] = "reposer_outil" });

		/// <summary>Range l'outil tenu à l'Atelier (à l'abri ; coût Vigueur faible).</summary>
		public GDict RangerOutil() => Request(new GDict { ["cmd"] = "ranger_outil" });

		/// <summary>Affûte la lame d'un outil rangé à l'Atelier.</summary>
		public GDict Affuter(string outil) =>
			Request(new GDict { ["cmd"] = "affuter", ["outil"] = outil });

		/// <summary>L'Atelier construit `recette` (manche, panier, tuteurs) depuis l'appentis ;
		/// `lot` = id du fagot choisi (sinon le moteur prend le premier qui convient),
		/// `outil` = l'outil qui reçoit le manche.</summary>
		public GDict Construire(string recette, int lot = -1, string outil = null)
		{
			var msg = new GDict { ["cmd"] = "construire", ["recette"] = recette };
			if (lot >= 0) msg["lot"] = lot;
			if (outil != null) msg["outil"] = outil;
			return Request(msg);
		}

		/// <summary>Commande un objet au catalogue : colis livré la semaine suivante.</summary>
		public GDict CommanderObjet(string objet) =>
			Request(new GDict { ["cmd"] = "commander_objet", ["objet"] = objet });

		/// <summary>Prend tous les colis de la boîte aux lettres.</summary>
		public GDict PrendreColis() => Request(new GDict { ["cmd"] = "prendre_colis" });

		/// <summary>Catalogue d'objets (`magazine.objets`) : [{objet, type, cout_vigueur, rachat}].</summary>
		public Godot.Collections.Array MagazineObjets()
		{
			var resp = Request(new GDict { ["cmd"] = "magazine" });
			return resp != null && resp.ContainsKey("objets")
				? resp["objets"].AsGodotArray() : new Godot.Collections.Array();
		}
	}
}
