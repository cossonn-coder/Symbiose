// SYMBIOSE — TeintesReserve.cs (sprint RÉCOLTE GARDÉE ⑥, D137 §3.4)
// Les COULEURS de la réserve : une base par couche cuite, selon l'espèce (pomme rouge, myrtille bleue) et l'état
// (frais → brun en séchant ou en se gâtant). Départ : les témoins de tools/splat/controle_perspective_recolte.js.
//
// 📖 Pédagogie (embarqué) : la cuisson ne stocke que des tons (3 bits) ; la couleur est une palette choisie ici.
// Un même cageot sert donc à quatre espèces et cinq états sans une image de plus.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal static class TeintesReserve
	{
		// Espèce → [fruit ou feuille, chair ou fleur, queue ou tige].
		private static readonly Dictionary<string, (string fruit, string chair, string queue)> Especes = new()
		{
			["AppleTree"] = ("c8402e", "f0e4b8", "5a4428"), ["Tomato"] = ("e04a28", "f09060", "4c7a34"),
			["Fig"] = ("6a3c62", "d88a7a", "5e7038"), ["Pepper"] = ("d8a020", "f0d070", "4c7a34"),
			["Strawberry"] = ("d83040", "f4b0a0", "4c8a34"), ["Raspberry"] = ("c83868", "e890a8", "c83868"),
			["CherryTree"] = ("a01c30", "d86a60", "6a8a3c"), ["Vaccinium"] = ("48508c", "8088b8", "48508c"),
			["Carrot"] = ("e87a28", "f4b060", "4c8a34"), ["Zucchini"] = ("4a7a34", "d8dc9c", "8a9a4c"),
			["Bean"] = ("6a9c3c", "c8d890", "54803a"), ["WalnutTree"] = ("a87c50", "c49a68", "a87c50"),
			["HazelTree"] = ("9c5c30", "c48850", "9c5c30"), ["OakTree"] = ("8c7034", "b49850", "8c7034"),
			["BeechTree"] = ("74482c", "9c6c40", "74482c"), ["Wheat"] = ("dcb050", "ecd080", "c09840"),
			["Rye"] = ("b0a070", "ccc090", "988850"), ["Garlic"] = ("e4dccc", "e4dccc", "e4dccc"),
			// Bottes : la 2e teinte est la fleur, ou un vert plus clair pour une aromatique sans fleur.
			["Basil"] = ("4c8c34", "6cac44", "5e8a3c"), ["Mint"] = ("3c8050", "5ca068", "4c6a40"),
			["Thyme"] = ("6c7c54", "a890a8", "6a5a40"), ["Lavender"] = ("7c8c74", "8868b8", "7c8c64"),
			["Yarrow"] = ("6c8854", "ece8dc", "6c8050"), ["Borage"] = ("6a8c5c", "5a78c8", "6c7c54"),
			["Mustard"] = ("6c9838", "90b848", "6c8c3c"), ["CornSalad"] = ("4c8c40", "70a850", "70a850"),
			["Nettle"] = ("3c6c38", "58884c", "4c6c40"), ["SweetViolet"] = ("4c7c40", "7050a8", "5c7c44"),
			["Jasmine"] = ("48783c", "f0ece0", "5c6c40"), ["Taraxacum"] = ("5c8c38", "e8c030", "7c9c50"),
			["PlantainLanceole"] = ("5c8444", "7c9c58", "6c8c4c"),
		};
		private static readonly (string, string, string) Feuille = ("5c8c3c", "74a44c", "5c7c3c");

		// État → (vers quelle couleur on glisse, de combien). Frais = la couleur de l'espèce.
		private static readonly Dictionary<string, (string vers, float part)> Etats = new()
		{
			["avance"] = ("8a6a38", 0.15f), ["qui_seche"] = ("a88850", 0.22f), ["seche"] = ("90683c", 0.45f), ["gate"] = ("5a4a38", 0.42f),
		};

		// Contenants et signes : les mêmes pour toutes les espèces.
		private static readonly Dictionary<string, Color> Communes = new()
		{
			["bois"] = new("80583a"), ["osier"] = new("a06c34"), ["toile"] = new("8c7050"), ["lien"] = new("b89858"),
			["linge"] = new("dcd8cc"), ["tache"] = new("4a3020"), ["moisi"] = new("c4d4c4"), ["mouche"] = new("241c20"),
		};

		/// <summary>Teinte des étagères elles-mêmes : tablette, liens de la perche, ombre sous le rayon.</summary>
		public static Color Meuble(string couche) => couche switch
		{
			"tablette" => new("54381f"), "ombre" => new("5c452f"), _ => Communes["lien"],
		};

		/// <summary>Teinte d'une couche d'un contenant de `espece` dans l'état `etat` du pont.</summary>
		public static Color Recolte(string espece, string etat, string couche)
		{
			if (Communes.TryGetValue(couche, out var c)) return c;
			var (fruit, chair, queue) = Especes.TryGetValue(espece, out var t) ? t : Feuille;
			c = new Color(couche switch { "chair" or "fleur" => chair, "queue" or "tige" => queue, _ => fruit });
			return Etats.TryGetValue(etat, out var e) ? c.Lerp(new Color(e.vers), e.part) : c;
		}
	}
}
