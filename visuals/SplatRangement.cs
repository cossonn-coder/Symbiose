// SYMBIOSE — SplatRangement.cs (sprint PASSE PIXEL-ART ②, dette D144)
// Le RANGEMENT d'`assets/splats/` en sous-dossiers par famille, côté lecture. Un fichier
// (planche PNG, manifeste JSON) vit dans le sous-dossier de son PRÉFIXE — le premier mot de
// son nom : `feuille_ovale_x8.png` → `feuille` → `plantes/feuilles/`.
//
// Les manifestes ne citent que des NOMS de fichiers (jamais de chemins) : tous les chargeurs
// (SplatPlanches, TapisMateriaux, BandesCuites, PiecesSol, StructuresSplats, MaisonSplats,
// DecorLayer.KitSplats, PlantRenderer.KitSplats) passent par `Chemin(nom)` au lieu de
// concaténer `SplatPlanches.Dossier`. Un manifeste qui cite la planche d'une autre famille
// (tapis.json → `struct_voile_x4.png`) reste juste, la règle ne regarde que le nom.
//
// MIROIR de `tools/splat/lib/rangement.js` (table FAMILLES, côté écriture des cuiseurs) :
// toute famille ajoutée là-bas s'ajoute ici. Préfixe inconnu = racine d'assets/splats.
// Le POC ×64 (`assets/splats_x64/`) et les icônes (`icones/icones.json`) gardent leurs chemins.
//
// 📖 Pédagogie (embarqué) : la table de sections d'un éditeur de liens — le nom du symbole
// décide de la section, l'appelant n'a pas à connaître l'adresse.
//
// Déterministe (table fixe), purement visuel : golden non concerné.

using System.Collections.Generic;

namespace Symbiose
{
	internal static class SplatRangement
	{
		private static readonly Dictionary<string, string> Familles = new()
		{
			["feuille"] = "plantes/feuilles/",
			["touffe"] = "plantes/organes/", ["fleuron"] = "plantes/organes/", ["tete"] = "plantes/organes/",
			["fruit"] = "plantes/organes/", ["gousse"] = "plantes/organes/", ["chaton"] = "plantes/organes/",
			["epi"] = "plantes/organes/", ["panicule"] = "plantes/organes/", ["bouton"] = "plantes/organes/",
			["bouquet"] = "plantes/organes/", ["rameau"] = "plantes/organes/", ["limbes"] = "plantes/organes/",
			["ecorces"] = "ecorces/", ["tapis"] = "tapis/", ["sol"] = "sol/", ["meteo"] = "meteo/",
			["lisiere"] = "lisiere/", ["maison"] = "maison/", ["struct"] = "structures/",
			["faune"] = "faune/", ["carpo"] = "carpo/",
			// FENÊTRE MÉTÉO ④ : encart du ciel ; girouette avec la maison, anémomètre avec les structures.
			["ciel"] = "ciel/", ["girouette"] = "maison/", ["anemometre"] = "structures/",
			// OUTILS INCARNÉS ⑥ : outils posés au jardin, boîte aux lettres (poteau + boîte) et colis.
			["outil"] = "structures/", ["boite"] = "structures/", ["colis"] = "structures/",
			// APPENTIS VISIBLE ② : l'appentis adossé au pignon et son tas de bois.
			["appentis"] = "structures/",
			// ATELIER BÂTI ③ : l'Atelier posé au jardin (chantier → bâti).
			["atelier"] = "structures/",
			// ABRI DE JARDIN ② (D185) : l'abri à outils adossé au pignon opposé à l'appentis.
			["abri"] = "structures/",
			// EAU DE L'ARROSOIR ② : le puits.
			["puits"] = "structures/",
			// TONNE À EAU ② : la tonne et sa descente de gouttière.
			["tonne"] = "structures/",
			// INTÉRIEUR APPENTIS ② (D166) : pièces des intérieurs vus de face (décor en panneaux, outils debout).
			["interieur"] = "interieur/",
		};

		/// <summary>Chemin `res://` du fichier `nom` (planche ou manifeste) d'assets/splats.</summary>
		internal static string Chemin(string nom)
		{
			int fin = nom.IndexOfAny(new[] { '_', '.' });
			string prefixe = fin < 0 ? nom : nom.Substring(0, fin);
			return SplatPlanches.Dossier + (Familles.TryGetValue(prefixe, out var s) ? s : "") + nom;
		}

		// STYLISATION ② (soleil cuit fixe au monde, 4 orientations de vue) : la recette `nom` a un
		// jeu par orientation de vue D35 — vue 0 = `nom` (noms d'avant), vue o ≥ 1 = `nom_o<o>`
		// (manifeste et planches, tools/splat/cuire.js). Une famille pas encore recuite (③④) n'a
		// que la vue 0 : on la sert telle quelle (soleil faux en vue 1-3, transitoire).
		/// <summary>Nom de base (sans extension) du jeu de `nom` pour l'orientation de vue
		/// courante : `nom_o<o>` s'il est cuit, sinon `nom`.</summary>
		internal static string NomVue(string nom)
		{
			int o = WorldView.OrientationVue;
			if (o == 0) return nom;
			string n = $"{nom}_o{o}";
			return Godot.FileAccess.FileExists(Chemin(n + ".json")) ? n : nom;
		}
	}
}
