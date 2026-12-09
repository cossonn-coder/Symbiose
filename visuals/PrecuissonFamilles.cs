// SYMBIOSE — PrecuissonFamilles.cs (sprint RAPPORT PERF ②, D147, décision R7)
// La mémoire de précuisson (BudgetCuisson.Courant) VENTILÉE PAR FAMILLE de rendu, pour le
// rapport perf (touche C) : plantes · maison/structures · sol · lisière · faune/champignons
// (+ « autres » : ce qui n'entre dans aucune, la météo aujourd'hui). D145 en a besoin pour
// savoir QUI pèse dans le budget de 1 Go quand on passe aux splats.
//
// D'où vient chaque famille (lu au code le 2026-12-03, pas deviné) :
//  • plantes = AtlasPages (seul PlantBaker y alloue) + SplatPlanches (seuls les pinceaux
//    PlantRenderer.Splats* y lisent) — ces deux postes sont DÉJÀ 100 % plantes ;
//  • maison/structures = MaisonSplats (matériaux pavés) + jeux PiecesSol « maison_* » /
//    « structures_* » ;
//  • sol = TapisMateriaux + jeux PiecesSol litière / traces / bois mort / éclaboussures ;
//  • lisière = DecorLayer.OctetsHauts ;
//  • faune/champignons = jeux PiecesSol « faune_* », « carpo_* » et les planches du banc
//    faune « planche_* » (PlancheFaune).
// Seul PiecesSol.Octets MÉLANGE les familles : il tient ici un sous-total par famille, mis à
// jour au même endroit que son total (ajout / retrait d'un jeu), famille déduite du NOM du
// jeu. Un nom inconnu tombe dans « autres » : rien n'est perdu, la somme reste juste.
//
// 📖 Pédagogie (analogie embarqué) : c'est la carte mémoire d'un éditeur de liens — même
// total que la RAM utilisée, mais rangé par section. On MESURE seulement : rien ici ne
// change l'éviction ni le plafond du budget.
//
// Purement visuel : golden non concerné.

using System.Text;

namespace Symbiose
{
	internal static class PrecuissonFamilles
	{
		private const int Maison = 0, Sol = 1, Faune = 2, Autres = 3;
		// Sous-totaux des jeux PiecesSol par famille (somme = PiecesSol.Octets).
		private static readonly long[] _pieces = new long[4];

		/// <summary>Appelé par PiecesSol à chaque ajout (octets > 0) ou retrait (&lt; 0) d'un jeu.</summary>
		internal static void Pieces(string nomJeu, long octets) => _pieces[Famille(nomJeu)] += octets;

		// Noms réels des jeux (appels PiecesSol.JeuDe / StructuresSplats.Jeu / FaunePieces.Jeu).
		private static int Famille(string nom)
		{
			if (nom.StartsWith("maison") || nom.StartsWith("structures_")) return Maison;
			if (nom.StartsWith("faune_") || nom.StartsWith("carpo_") || nom.StartsWith("planche_")) return Faune;
			if (nom.StartsWith("litiere_") || nom == "traces_sol" || nom == "bois_mort" || nom == "eclaboussures")
				return Sol;
			return Autres;   // météo (meteo_pluie/neige/grele) et tout nom futur non classé
		}

		/// <summary>Un relevé des familles (octets) et le total du budget au même instant.</summary>
		internal readonly record struct Releve(long Plantes, long Maison, long Sol, long Lisiere,
			long Faune, long Autres, long Total)
		{
			public long Somme => Plantes + Maison + Sol + Lisiere + Faune + Autres;
		}

		/// <summary>Lecture des familles maintenant (RETOURS F5 SPLATS ① : le rapport par palier
		/// garde un relevé par palier visité). Ne mesure rien de plus qu'Ecrire.</summary>
		internal static Releve Lire() => new(
			AtlasPages.TotalBytes + SplatPlanches.OctetsCharges,
			MaisonSplats.Octets + _pieces[Maison],
			TapisMateriaux.Octets + _pieces[Sol],
			DecorLayer.OctetsHauts,
			_pieces[Faune], _pieces[Autres], BudgetCuisson.Courant);

		/// <summary>Une ligne de familles (Mo) + contrôle somme = total.</summary>
		internal static string Ligne(Releve r) =>
			$"plantes {Mo(r.Plantes)} · maison/structures {Mo(r.Maison)} · sol {Mo(r.Sol)} · lisière {Mo(r.Lisiere)} "
			+ $"· faune/champignons {Mo(r.Faune)} · autres {Mo(r.Autres)} "
			+ (r.Somme == r.Total ? "(somme des familles = total)" : $"(ÉCART familles − total {r.Somme - r.Total} octets)");

		/// <summary>Bloc « précuisson par famille » du rapport C, avec une ligne de contrôle :
		/// la somme des familles doit égaler BudgetCuisson.Courant (sinon l'écart s'affiche).</summary>
		internal static void Ecrire(StringBuilder sb)
		{
			var r = Lire();
			sb.AppendLine("--- précuisson par famille (état courant) ---");
			sb.AppendLine($"  {Ligne(r)} · total {r.Total / 1048576.0:F0}/{BudgetCuisson.BudgetOctets / 1048576} Mo");
			sb.AppendLine($"  plantes : pages {Mo(AtlasPages.TotalBytes)}, planches {Mo(SplatPlanches.OctetsCharges)} "
				+ $"· {PrecuissonPlantes.Ligne(PrecuissonPlantes.Lire())}");
		}

		internal static string Mo(long octets) => $"{octets / 1048576.0:F1} Mo";
	}
}
