// SYMBIOSE — SimBridge.Outils.cs (partial de SimBridge, sprint OUTILS INCARNÉS ⑦)
// Les commandes du pont qui touchent aux OBJETS-OUTILS, à l'appentis et au catalogue
// (protocole 0.6.30 → 0.6.36, `tools/simserver/outils_pont.py`, `appentis_pont.py`,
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
			"saisir_outil", "reposer_outil", "ranger_outil", "poser_outil", "affuter",
			"construire", "commander_objet", "prendre_colis",
			"remplir",   // EAU DE L'ARROSOIR ② (pont 0.6.48)
			"poser_tonne", "vider_tonne",   // TONNE À EAU ② (SimBridge.Tonne.cs)
			"reserve",   // RÉCOLTE GARDÉE ④ (pont 0.6.71)
			"derouiller", "huiler",   // INTÉRIEUR ATELIER ④ (pont 0.6.45)
			"poser_atelier", "demonter_atelier", "debug_atelier",   // ATELIER BÂTI ③ (SimBridge.Atelier.cs)
		};

		/// <summary>Met l'outil en main (clic sur l'objet au jardin, ou palette s'il est rangé).</summary>
		public GDict SaisirOutil(string outil) =>
			Request(new GDict { ["cmd"] = "saisir_outil", ["outil"] = outil });

		/// <summary>OBSOLÈTE (inventaire ②, D153) : la vue ne l'envoie plus. Repose l'outil tenu là
		/// où on s'en est servi en dernier (le moteur décide). Gardé (on ne jette pas de code).</summary>
		public GDict ReposerOutil() => Request(new GDict { ["cmd"] = "reposer_outil" });

		/// <summary>Range un outil PORTÉ à l'Atelier (à l'abri ; coût Vigueur faible) ;
		/// `outil` null = l'outil tenu (protocole 0.6.36). `lieu` (« Ranger ici » de la pièce,
		/// INTÉRIEUR APPENTIS ④, protocole 0.6.43) : `appentis` / `abri` / `atelier` ; null = le moteur choisit.</summary>
		public GDict RangerOutil(string outil = null, string lieu = null)
		{
			var msg = new GDict { ["cmd"] = "ranger_outil" };
			if (outil != null) msg["outil"] = outil;
			if (lieu != null) msg["lieu"] = lieu;
			return Request(msg);
		}

		/// <summary>Pose un outil porté au jardin, au point MONDE (cm) donné — geste volontaire,
		/// 0 Vigueur (inventaire ②, protocole 0.6.36). Le moteur borne le point au monde.</summary>
		public GDict PoserOutil(string outil, float xCm, float yCm) =>
			Request(new GDict { ["cmd"] = "poser_outil", ["outil"] = outil, ["x_cm"] = xCm, ["y_cm"] = yCm });

		/// <summary>Un geste sur un contenant de la réserve, à l'appentis (protocole 0.6.71) : `verbe` parmi
		/// `manger`, `secher`, `graines`, `compost` ; `lot` = l'`id` du contenant dans `player.reserve`.</summary>
		public GDict Reserve(string verbe, int lot) =>
			Request(new GDict { ["cmd"] = "reserve", ["verbe"] = verbe, ["lot"] = lot });

		/// <summary>Remplit l'arrosoir porté (il passe en main) à `source` : `puits` ou `riviere` (protocole 0.6.48).</summary>
		public GDict Remplir(string source) => Request(new GDict { ["cmd"] = "remplir", ["source"] = source });

		/// <summary>Affûte la lame d'un outil rangé (abri ou Atelier), `avec` la pierre ou la meule (Atelier).
		/// `q` ∈ [0, 1] = qualité du geste (protocole 0.6.45) ; 1 = geste plein. `sur` = geste sûr (0.6.46), refusé tant
		/// que la main ne l'a pas acquis ; `q` est alors ignorée.</summary>
		public GDict Affuter(string outil, string avec = "pierre", double q = 1.0, bool sur = false) =>
			Request(new GDict { ["cmd"] = "affuter", ["outil"] = outil, ["avec"] = avec, ["q"] = q, ["sur"] = sur });

		/// <summary>Brosse la rouille d'un outil rangé à l'Atelier (brosse métallique) ; `q`, `sur` comme `Affuter`.</summary>
		public GDict Derouiller(string outil, double q = 1.0, bool sur = false) =>
			Request(new GDict { ["cmd"] = "derouiller", ["outil"] = outil, ["q"] = q, ["sur"] = sur });

		/// <summary>Huile le manche d'un outil rangé à l'Atelier (huile de lin) ; `q`, `sur` comme `Affuter`.</summary>
		public GDict Huiler(string outil, double q = 1.0, bool sur = false) =>
			Request(new GDict { ["cmd"] = "huiler", ["outil"] = outil, ["q"] = q, ["sur"] = sur });

		/// <summary>L'Atelier construit `recette` (manche, panier, tuteurs) depuis l'appentis ;
		/// `lot` = id du fagot choisi (sinon le moteur prend le premier qui convient),
		/// `outil` = l'outil qui reçoit le manche ; `q` = qualité du geste ; `sur` = geste sûr (0.6.46), comme `Affuter`.</summary>
		public GDict Construire(string recette, int lot = -1, string outil = null, double q = 1.0, bool sur = false)
		{
			var msg = new GDict { ["cmd"] = "construire", ["recette"] = recette, ["q"] = q, ["sur"] = sur };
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
