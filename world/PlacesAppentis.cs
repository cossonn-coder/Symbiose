// SYMBIOSE — PlacesAppentis.cs (sprint PERSPECTIVE DES INTÉRIEURS ④, D185 §1, §3 ; ex-D166 :
// world/PlacesAppentisFace.cs)
// La TABLE DE PLACES de l'APPENTIS, la pièce des RESSOURCES (`player.appentis`, phrases du pont) :
//   • étagères et perche de la RÉCOLTE GARDÉE contre le mur du fond (world/PlacesReserve.cs) ;
//   • osier debout contre le mur, bottes de fagots EMPILÉES à gauche (une par fagot, la plus ancienne
//     en bas), broyeur, hache au billot (silhouette si elle est ailleurs), feuilles, bois mêlé.
// L'ordre d'écriture EST la profondeur (peintre). Les outils de jardin sont à l'abri (world/PlacesAbri.cs).
//
// PILE (règle du ③) : une botte est cuite à trois hauteurs (`niveaux_cm`) ; on prend le niveau le plus
// proche de sa hauteur réelle, puis on la translate du reste — au plus ~2 px d'art d'écart de contour
// [5 poses mesurées]. Plafond 100 cm : au-delà, la bulle de la botte du haut dit les fagots empilés derrière.
//
// BROYEUR : le moteur le range à l'`abri` (l'appentis n'accepte que la hache, sim/outils_usure.py
// `refus_lieu`), mais sa place est ICI, près des branches qu'il broie (conception §1) → il est dessiné ici
// quel que soit celui des deux lieux, sans dire « à l'abri ».
//
// 📖 Pédagogie : la hache ne s'affûte pas au billot (le moteur exige l'abri ou l'atelier) → pas de verbe.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal sealed class PlacesAppentis : IContenuPiece
	{
		private const string Decor = "interieur_appentis_decor", R = "interieur_appentis_", Lieu = "appentis";
		private const float PlafondPileCm = 100f;
		private static readonly Dictionary<string, Color> CVert = new()
		{
			["bois"] = new("5e6a34"), ["bout"] = new("c8d08a"), ["osier"] = new("7e8a46"),
		};
		private static readonly Color Vermoulu = new("4a3a2c");

		private readonly PlacesPiece _p;
		private readonly SimBridge _bridge;

		public PlacesAppentis(SimBridge bridge, System.Action<string> armer) { _bridge = bridge; _p = new PlacesPiece(bridge, armer, Lieu); }

		public Vector2I Cadre => PlacesPiece.Cadre(Decor);

		public string Cle(GDict pl) => PlacesPiece.Cle(pl);

		public List<PieceInterieure.Objet> Composer(ToileInterieure t, GDict pl)
		{
			var objets = new List<PieceInterieure.Objet>();
			var outils = PlacesPiece.ParId(pl);
			var ap = PlacesPiece.Appentis(pl);
			PlacesPiece.Decor(t, Decor, "mur", "gauche", "droite", "toit", "sol", "billot");
			PlacesReserve.Poser(t, pl, objets, _bridge);   // la récolte gardée, contre le mur
			if (ap != null) Fagots(t, ap, objets);
			if (outils.TryGetValue("broyeur", out var b))
				_p.Outil(t, objets, b, R + "outil_broyeur", b["lieu"].AsString() is Lieu or "abri", false, silhouette: false);
			if (outils.TryGetValue("hache", out var h))
				_p.Outil(t, objets, h, R + "outil_hache", h["lieu"].AsString() == Lieu, false);
			if (ap != null) Tas(t, ap, objets);
			PlacesPiece.Decor(t, Decor, "cadre");
			foreach (var (id, o) in outils)
				if (o["lieu"].AsString() == Lieu && id is not ("hache" or "broyeur")) PlacesPiece.Signaler(id, Lieu);
			return objets;
		}

		// Osier contre le mur, puis la pile.
		private static void Fagots(ToileInterieure t, GDict ap, List<PieceInterieure.Objet> objets)
		{
			var fagots = new List<GDict>();
			foreach (var v in ap["fagots"].AsGodotArray()) fagots.Add(v.AsGodotDictionary());
			fagots.Sort((a, b) => a["id"].AsInt32().CompareTo(b["id"].AsInt32()));
			var osier = fagots.FindAll(EstOsier);
			if (osier.Count > 0)
				PlacesPiece.Poser(t, R + "osier", "botte", c => Seche(c, osier[0]["texte"].AsString()),
					PlacesPiece.Ajouter(objets, string.Join("\n", osier.ConvertAll(Mots))));
			var r = InterieurSplats.De(R + "fagot");
			if (r != null) Pile(t, r, fagots.FindAll(f => !EstOsier(f)), objets);
		}

		private static void Pile(ToileInterieure t, InterieurSplats.Recette r, List<GDict> bottes, List<PieceInterieure.Objet> objets)
		{
			var hauteurs = r.Notes["hauteur_cm"].AsGodotDictionary();
			float[] niveaux = r.Notes["niveaux_cm"].AsFloat32Array();
			float k = (float)r.Notes["px_par_cm_place"].AsDouble(), h = 0f;
			int dernier = -1, i = 0;
			for (; i < bottes.Count; i++)
			{
				string texte = bottes[i]["texte"].AsString(), g = Grosseur(r, texte);
				if (g == null) continue;
				float haut = (float)hauteurs[g].AsDouble();
				if (h + haut > PlafondPileCm) break;
				int n = 0;
				for (int j = 1; j < niveaux.Length; j++)
					if (Mathf.Abs(niveaux[j] - h) < Mathf.Abs(niveaux[n] - h)) n = j;
				dernier = PlacesPiece.Ajouter(objets, Mots(bottes[i]));
				PlacesPiece.Poser(t, R + "fagot", $"{g}_{(texte.Contains(", tordu,") ? "tordu" : "droit")}_n{n}", c => Seche(c, texte),
					dernier, decal: new Vector2I(0, -Mathf.RoundToInt((h - niveaux[n]) * k)));
				h += haut;
			}
			if (dernier >= 0 && i < bottes.Count)   // les fagots qui ne tiennent plus : dits par la botte du haut
				objets[dernier].Bulle += "\n— empilés derrière —\n" + string.Join("\n", bottes.GetRange(i, bottes.Count - i).ConvertAll(Mots));
		}

		// Feuilles à droite, bois mêlé devant la pile.
		private static void Tas(ToileInterieure t, GDict ap, List<PieceInterieure.Objet> objets)
		{
			string feuilles = Texte(ap, "feuilles"), mele = Texte(ap, "bois_mele");
			if (feuilles != null)
				PlacesPiece.Poser(t, R + "feuilles", Taille("feuilles", feuilles), PlacesPiece.Stock,
					PlacesPiece.Ajouter(objets, $"feuilles — {feuilles}"));
			if (mele != null)
				PlacesPiece.Poser(t, R + "bois_mele", Taille("bois_mele", mele[(mele.IndexOf('—') + 1)..].Trim()),
					c => mele.Contains("vermoulu") ? PlacesPiece.Stock(c).Lerp(Vermoulu, 0.45f) : PlacesPiece.Stock(c),
					PlacesPiece.Ajouter(objets, mele));
		}

		// La quantité en mots du pont → la pose cuite (`notes.taille_de`).
		private static string Taille(string tas, string quantite)
		{
			var d = InterieurSplats.De(R + tas)?.Notes["taille_de"].AsGodotDictionary();
			return d != null && d.ContainsKey(quantite) ? d[quantite].AsString() : "moyen";
		}

		private static bool EstOsier(GDict f) => f["texte"].AsString().StartsWith("osier");

		private static string Mots(GDict f) => $"{f["texte"].AsString()} — {f["quantite"].AsString()}";

		// La grosseur (clé de pose) d'un fagot, lue sur ses mots (`notes.grosseur_mots`).
		private static string Grosseur(InterieurSplats.Recette r, string texte)
		{
			foreach (var kv in r.Notes["grosseur_mots"].AsGodotDictionary())
				if (texte.Contains(kv.Value.AsString())) return kv.Key.AsString();
			return null;
		}

		// Vert / qui sèche / sec : la base de la couche glisse du vert au sec.
		private static Color Seche(string couche, string texte)
		{
			Color sec = PlacesPiece.Stock(couche);
			if (!CVert.TryGetValue(couche, out var vert)) return sec;
			return texte.EndsWith("encore vert") ? vert : texte.EndsWith("qui sèche") ? vert.Lerp(sec, 0.5f) : sec;
		}

		private static string Texte(GDict d, string k) =>
			d.ContainsKey(k) && d[k].VariantType == Variant.Type.String ? d[k].AsString() : null;
	}
}
