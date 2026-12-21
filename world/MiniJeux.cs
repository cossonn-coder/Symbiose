// SYMBIOSE — MiniJeux.cs (sprint MINI-JEUX DE L'ATELIER ②, D185 §5)
// D'une action du moteur aux LIGNES DE MENU qui la jouent :
//   • la ligne ordinaire ouvre le mini-jeu, avec la tolérance de la main pour CETTE action ;
//   • « … — geste sûr », en un clic, seulement si le moteur la dit acquise (`player.mains[action].sur_possible`).
// Lecture TOLÉRANTE du pont : bloc absent (bancs, vieux pont) → main neuve, pas de geste sûr.
// L'affûtage est ici parce que deux pièces le proposent (abri et atelier).

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;
using Choix = Symbiose.PieceInterieure.Choix;

namespace Symbiose
{
	internal static class MiniJeux
	{
		private const double AngleParDefaut = 22.5, MetalParDefaut = 0.5;   // blocs forgés sans ces clés

		/// <summary>`envoyer(q, sur)` = la commande du pont ; `jeu(tolérance)` = le mini-jeu neuf.</summary>
		public static IEnumerable<Choix> Lignes(GDict joueur, string action, string verbe,
			System.Func<double, bool, GDict> envoyer, System.Func<double, MiniJeu> jeu)
		{
			var main = Bloc(Bloc(joueur, "mains"), action);
			double tolerance = main != null ? main["tolerance"].AsDouble() : 1.0;
			yield return new Choix(verbe, null, Jeu: () =>
			{
				var j = jeu(tolerance);
				j.Envoyer = q => envoyer(q, false);
				return j;
			});
			if (main != null && main["sur_possible"].AsBool()) yield return new Choix(verbe + " — geste sûr", () => envoyer(1.0, true));
		}

		/// <summary>Affûter `outil`, `avec` la pierre ou la meule.</summary>
		public static IEnumerable<Choix> Affuter(SimBridge bridge, GDict joueur, string outil, string avec, string verbe)
		{
			var angles = Bloc(Bloc(joueur, "etabli"), "angles_deg");
			double cible = angles != null && angles.ContainsKey(outil) ? angles[outil].AsDouble() : AngleParDefaut;
			return Lignes(joueur, "affuter_" + avec, verbe, (q, sur) => bridge.Affuter(outil, avec, q, sur),
				tolerance => new MiniJeuAffuter(cible, tolerance, avec == "meule"));
		}

		/// <summary>Emmancher `outil` avec le fagot `lot` : une ligne par fagot, `texte` le dit en mots.</summary>
		public static IEnumerable<Choix> Emmancher(SimBridge bridge, GDict joueur, string outil, int lot, string texte) =>
			Lignes(joueur, "emmancher", texte, (q, sur) => bridge.Construire("manche", lot, outil, q, sur),
				tolerance => new MiniJeuEmmancher(tolerance));

		/// <summary>Dérouiller `o` (entrée de `player.outils`) : ses plaques suivent l'état de son métal.</summary>
		public static IEnumerable<Choix> Derouiller(SimBridge bridge, GDict joueur, GDict o)
		{
			string outil = o["id"].AsString();
			var pieces = Bloc(o, "pieces");
			double metal = pieces != null && pieces.ContainsKey("metal") ? pieces["metal"].AsDouble() : MetalParDefaut;
			return Lignes(joueur, "derouiller", "Dérouiller", (q, sur) => bridge.Derouiller(outil, q, sur),
				tolerance => new MiniJeuDerouiller(outil, metal, tolerance));
		}

		/// <summary>Huiler le manche d'`outil`.</summary>
		public static IEnumerable<Choix> Huiler(SimBridge bridge, GDict joueur, string outil) =>
			Lignes(joueur, "huiler", "Huiler le manche", (q, sur) => bridge.Huiler(outil, q, sur), tolerance => new MiniJeuHuiler(tolerance));

		/// <summary>Tresser un panier.</summary>
		public static IEnumerable<Choix> Panier(SimBridge bridge, GDict joueur, string verbe) =>
			Lignes(joueur, "panier", verbe, (q, sur) => bridge.Construire("panier", q: q, sur: sur), tolerance => new MiniJeuPanier(tolerance));

		/// <summary>Tailler des tuteurs dans le fagot `lot` ; `texte`, ses mots, dit la grosseur à dessiner.</summary>
		public static IEnumerable<Choix> Tuteurs(SimBridge bridge, GDict joueur, int lot, string texte) =>
			Lignes(joueur, "tuteurs", texte, (q, sur) => bridge.Construire("tuteurs", lot, q: q, sur: sur),
				tolerance => new MiniJeuTuteurs(lot, texte, tolerance));

		private static GDict Bloc(GDict d, string cle) =>
			d != null && d.ContainsKey(cle) && d[cle].VariantType == Variant.Type.Dictionary ? d[cle].AsGodotDictionary() : null;
	}
}
