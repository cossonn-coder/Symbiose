// SYMBIOSE — PlacesReserve.cs (sprint RÉCOLTE GARDÉE ⑥, D137 §3.3-§3.4)
// Les ÉTAGÈRES de l'appentis : chaque contenant de la réserve du joueur (`player.reserve`, pont 0.6.71)
// posé à une place cuite, avec sa bulle et son menu. world/PlacesAppentis.cs l'appelle, entre le billot et l'osier.
//   • la FAMILLE de contenant (cageot, panier, caisse, sac, botte, tresse) vient de l'ESPÈCE
//     (`notes.especes` de chaque cuisson), pas de l'organe : la carotte et la tomate n'ont pas le même ;
//   • la PLACE vient de l'ordre du pont : 1er contenant à tablette → 1re place de tablette, de même à la perche ;
//   • l'image est cuite dans trois ZONES de la pièce (perspective) : la plus proche, puis translation ;
//   • TROP de contenants : la dernière place montre le sien et sa bulle DIT les suivants (règle de la pile de
//     fagots). Un gâté ne se cache jamais derrière : il prend cette dernière place (il faut pouvoir le sortir).
//
// La vue ne décide rien : verbes, refus et phrases viennent du pont ; un refus s'affiche en ligne inactive,
// avec les mots du moteur. Seuls les noms des quatre verbes et les teintes sont d'ici.
//
// 📖 Pédagogie : l'`id` d'un contenant change quand deux lots se rejoignent. Il ne sert donc qu'à la commande
// envoyée depuis CETTE composition de la pièce ; après chaque réponse, tout est relu.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal static class PlacesReserve
	{
		private const string Etageres = "interieur_appentis_etageres", R = "interieur_appentis_recolte_", Defaut = "botte";
		private static readonly string[] Familles = { "cageot", "panier", "caisse", "sac_noix", "sac_grain", "tresse", Defaut };
		// Verbe du pont → mot du menu, dans l'ordre du menu.
		private static readonly (string id, string mot)[] Verbes =
		{
			("manger", "Manger"), ("secher", "Mettre à sécher"), ("graines", "Prendre les graines"), ("compost", "Porter au compost"),
		};
		private static Dictionary<string, string> _familleDe;   // espèce → famille, lu une fois dans les cuissons

		/// <summary>Pose les étagères (toujours là) puis les contenants du bloc joueur `pl`.</summary>
		public static void Poser(ToileInterieure t, GDict pl, List<PieceInterieure.Objet> objets, SimBridge bridge)
		{
			PlacesPiece.Poser(t, Etageres, "etageres", TeintesReserve.Meuble, -1);
			var notes = InterieurSplats.De(Etageres)?.Notes;
			if (notes == null) return;
			var parSorte = new Dictionary<string, List<GDict>>();
			foreach (var v in PlacesPiece.Liste(pl, "reserve"))
			{
				var lot = v.AsGodotDictionary();
				string sorte = InterieurSplats.De(R + Famille(lot["espece"].AsString()))?.Notes["places"].AsString();
				if (sorte == null) continue;
				if (!parSorte.TryGetValue(sorte, out var l)) parSorte[sorte] = l = new List<GDict>();
				l.Add(lot);
			}
			foreach (var kv in notes["places_px"].AsGodotDictionary())
				if (parSorte.TryGetValue(kv.Key.AsString(), out var lots))
					Garnir(t, kv.Value.AsGodotArray(), lots, objets, bridge);
		}

		private static void Garnir(ToileInterieure t, Godot.Collections.Array places, List<GDict> lots,
			List<PieceInterieure.Objet> objets, SimBridge bridge)
		{
			int derniere = places.Count - 1;
			if (lots.Count > places.Count)
			{
				int gate = lots.FindIndex(derniere, l => l["etat"].AsString() == "gate");
				if (gate > derniere) { var g = lots[gate]; lots.RemoveAt(gate); lots.Insert(derniere, g); }
			}
			for (int i = 0; i < lots.Count && i <= derniere; i++)
			{
				int k = PlacesPiece.Ajouter(objets, Majuscule(lots[i]["texte"].AsString()));
				if (i == derniere && lots.Count > places.Count)
					objets[k].Bulle += "\n— rangés derrière —\n" + string.Join("\n",
						lots.GetRange(places.Count, lots.Count - places.Count).ConvertAll(l => l["texte"].AsString()));
				objets[k].Menu.AddRange(Menu(lots[i], bridge));
				var p = places[i].AsInt32Array();
				Contenant(t, lots[i], new Vector2I(p[0], p[1]), k);
			}
		}

		// Une image cuite, translatée de sa place de cuisson à la sienne.
		private static void Contenant(ToileInterieure t, GDict lot, Vector2I place, int id)
		{
			string espece = lot["espece"].AsString(), etat = lot["etat"].AsString(), recette = R + Famille(espece);
			var r = InterieurSplats.De(recette);
			int[] zones = r.Notes["zones_x_px"].AsInt32Array();
			int z = 0;
			for (int j = 1; j < zones.Length; j++)
				if (Mathf.Abs(zones[j] - place.X) < Mathf.Abs(zones[z] - place.X)) z = j;
			string pose = $"{etat}_{lot["niveau"].AsString()}_z{z}";
			if (r.Ancre(pose) is Vector2I a)
				PlacesPiece.Poser(t, recette, pose, c => TeintesReserve.Recolte(espece, etat, c), id, decal: place - a);
		}

		private static List<PieceInterieure.Choix> Menu(GDict lot, SimBridge bridge)
		{
			int id = lot["id"].AsInt32();
			var permis = lot["verbes"].AsGodotArray();
			var refus = lot["refus"].AsGodotDictionary();
			var menu = new List<PieceInterieure.Choix>();
			foreach (var (verbe, mot) in Verbes)
				if (permis.Contains(verbe)) menu.Add(new PieceInterieure.Choix(mot, () => bridge.Reserve(verbe, id)));
				else if (refus.ContainsKey(verbe)) menu.Add(new PieceInterieure.Choix($"{mot} — {refus[verbe].AsString()}", null));
			return menu;
		}

		private static string Famille(string espece)
		{
			if (_familleDe == null)
			{
				_familleDe = new Dictionary<string, string>();
				foreach (string f in Familles)
					if (InterieurSplats.De(R + f) is { } r)
						foreach (var e in r.Notes["especes"].AsGodotArray()) _familleDe[e.AsString()] = f;
			}
			return _familleDe.TryGetValue(espece, out string fam) ? fam : Defaut;
		}

		private static string Majuscule(string s) => s.Length == 0 ? s : char.ToUpper(s[0]) + s[1..];
	}
}
