// SYMBIOSE — PlacesAppentisFace.cs (sprint INTÉRIEUR APPENTIS ④, D166, conception §3)
// ⚠ NON BRANCHÉ depuis PERSPECTIVE DES INTÉRIEURS ④ (D185) : ex-PlacesAppentis.cs, l'appentis VU DE FACE
// (orthographique, outils ET ressources). Supplanté par world/PlacesAppentis.cs (ressources) et
// world/PlacesAbri.cs (outils), en perspective. Gardé (on ne jette pas de code), avec ses familles splat.
// La TABLE DE PLACES de l'appentis vu de face : quoi va où, dans quel ordre on le pose, et ce
// que dit chaque objet. Les COORDONNÉES ne sont pas ici : elles viennent du manifeste du décor
// (`interieur_appentis.json` → `notes.places_px`, source unique : crochets et encoches y sont
// sculptés). Ce fichier ne fait que répartir (I5, rangement de bon sens) :
//   • MUR (planche à outils) : coupe-branches, scie, serpe, sécateur, greffoir — silhouette ;
//   • RÂTELIER : pioche, bêche, grelinette — silhouette ; BILLOT : hache plantée — silhouette ;
//   • SOL DROIT : arrosoir, broyeur (absents → place vide), tas de feuilles ;
//   • GAUCHE : osier debout contre le mur, bottes de fagots EMPILÉES (une par fagot, ordre des
//     ids : la plus ancienne en bas), bois mêlé en vrac au pied ;
//   • ÉTAGÈRE : pierre à aiguiser (décor), pots, paniers, voile, tuteurs.
// Ordre de pose (= profondeur) : décor → osier → fagots → bois mêlé → feuilles → étagère →
// outils → cadre (poteaux devant tout). Un objet sans place (composteur, girouette, brouette
// d'un sprint futur…) est IGNORÉ proprement — une ligne au journal, jamais de plantage.
//
// Décisions du ④ : pile de fagots PLAFONNÉE à 100 cm (≈ mi-mur) — au-delà, la pile s'arrête et
// la bulle de la botte du haut dit les fagots empilés derrière (leurs mots du pont) ; paniers
// dessinés 3 au plus (décalés) ; vert / qui sèche / sec et vermoulu = teinte de base.
//
// Textes : bulles en MOTS du pont (fagots, bois mêlé, quantités, état des outils lus par
// `etat_lisible`) ; seuls en C# les noms d'objets (WorldView.NomObjet), les lieux et états mis en
// mots par AtelierPanel (mêmes phrases que l'onglet Atelier) et les verbes du menu.
//
// 📖 Pédagogie : la vue ne décide rien — un outil « à l'appentis » est celui dont le pont dit
// `lieu: appentis` ; le menu propose, le moteur juge (Vigueur, outil absent…).

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	internal sealed class PlacesAppentisFace : IContenuPiece
	{
		private const string Decor = "interieur_appentis";
		private static readonly string[] DecorFond = { "mur", "toit", "sol", "planche", "etagere", "ratelier", "billot", "pierre" };
		private static readonly string[] Meubles = { "planche", "etagere", "ratelier" };
		// Outils dans l'ordre de pose ; les trois premiers groupes ont une silhouette (I5).
		private static readonly string[] AvecSilhouette =
			{ "coupe_branches", "scie", "serpe", "secateur", "greffoir", "pioche", "beche", "grelinette", "hache" };
		private static readonly string[] AuSol = { "arrosoir", "broyeur" };
		private const float PlafondPileCm = 100f;
		private const int PaniersMax = 3;

		// Couleurs de base par couche (rampes de la planche de contrôle ②③, tools/splat/controle_interieur*.js).
		private static readonly Dictionary<string, Color> CDecor = new()
		{
			["bois"] = new("8a6a48"), ["terre"] = new("6e5a44"), ["metal"] = new("4a4e54"),
			["pierre"] = new("8a8c90"), ["ecorce"] = new("5a4836"), ["bout"] = new("c8a878"),
		};
		private static readonly Color BoisMeuble = new("6a4c30"), Silhouette = new("2a2226");
		private static readonly Dictionary<string, Color> CSec = new()
		{
			["bois"] = new("7c6248"), ["bout"] = new("d4bc8c"), ["lien"] = new("4e3c26"), ["osier"] = new("b08850"),
			["feuille"] = new("8a4a22"), ["feuille_claire"] = new("c0843a"), ["pot"] = new("b0603a"), ["voile"] = new("dcdcd2"),
		};
		private static readonly Dictionary<string, Color> CVert = new()
		{
			["bois"] = new("5e6a34"), ["bout"] = new("c8d08a"), ["osier"] = new("7e8a46"),
		};
		private static readonly Color Vermoulu = new("4a3a2c");
		private static readonly HashSet<string> _signales = new();

		private readonly SimBridge _bridge;
		private readonly System.Action<string> _armer;

		public PlacesAppentisFace(SimBridge bridge, System.Action<string> armer) { _bridge = bridge; _armer = armer; }

		public Vector2I Cadre
		{
			get
			{
				var n = InterieurSplats.De(Decor)?.Notes;
				if (n == null || !n.ContainsKey("cadre_px")) return new Vector2I(480, 270);
				var c = n["cadre_px"].AsInt32Array();
				return new Vector2I(c[0], c[1]);
			}
		}

		public string Cle(GDict pl) => pl == null ? "" : Json.Stringify(new GDict
		{
			["o"] = Lire(pl, "outils"), ["a"] = Lire(pl, "appentis"), ["m"] = Lire(pl, "materiel_possede"),
		});

		private static Variant Lire(GDict d, string k) => d != null && d.ContainsKey(k) ? d[k] : default;

		public List<PieceInterieure.Objet> Composer(ToileInterieure t, GDict pl)
		{
			var objets = new List<PieceInterieure.Objet>();
			var dec = InterieurSplats.De(Decor);
			if (dec == null) return objets;
			var places = dec.Notes["places_px"].AsGodotDictionary();
			Vector2I Place(string nom) { var p = places[nom].AsInt32Array(); return new Vector2I(p[0], p[1]); }
			var centre = new Vector2I(t.W / 2, t.H / 2);
			foreach (string p in DecorFond)
				t.Poser(dec, p, centre, c => System.Array.IndexOf(Meubles, p) >= 0 && c == "bois" ? BoisMeuble : Base(CDecor, c), -1);
			var ap = pl != null && pl.ContainsKey("appentis") && pl["appentis"].VariantType == Variant.Type.Dictionary
				? pl["appentis"].AsGodotDictionary() : null;
			if (ap != null) Stock(t, ap, objets, Place);
			var outils = pl != null && pl.ContainsKey("outils") ? pl["outils"].AsGodotArray() : new GArray();
			var possede = pl != null && pl.ContainsKey("materiel_possede") ? pl["materiel_possede"].AsGodotArray() : new GArray();
			Etagere(t, ap, outils, possede, objets, Place);
			Outils(t, outils, objets, Place);
			t.Poser(dec, "cadre", centre, c => Base(CDecor, c), -1);
			return objets;
		}

		// GAUCHE et SOL DROIT : osier, fagots empilés, bois mêlé, feuilles.
		private static void Stock(ToileInterieure t, GDict ap, List<PieceInterieure.Objet> objets, System.Func<string, Vector2I> place)
		{
			var fagots = new List<GDict>();
			foreach (var v in ap["fagots"].AsGodotArray()) fagots.Add(v.AsGodotDictionary());
			fagots.Sort((a, b) => a["id"].AsInt32().CompareTo(b["id"].AsInt32()));
			var osier = fagots.FindAll(f => f["texte"].AsString().StartsWith("osier"));
			if (osier.Count > 0)
			{
				var mots = osier.ConvertAll(Mots);
				t.Poser(InterieurSplats.De("interieur_osier"), "botte", place("osier"),
					c => Seche(c, osier[0]["texte"].AsString()), Ajouter(objets, string.Join("\n", mots)));
			}
			var fr = InterieurSplats.De("interieur_fagot");
			var bottes = fagots.FindAll(f => !f["texte"].AsString().StartsWith("osier"));
			if (fr != null && bottes.Count > 0)
			{
				float k = (float)fr.Notes["px_par_cm"].AsDouble();
				var hauteurs = fr.Notes["hauteur_cm"].AsGodotDictionary();
				Vector2I at = place("fagots");
				int bas = at.Y, dernier = -1, i = 0;
				for (; i < bottes.Count; i++)
				{
					string g = Grosseur(fr, bottes[i]["texte"].AsString());
					if (g == null) continue;
					int h = Mathf.RoundToInt((float)hauteurs[g].AsDouble() * k);
					if (bas - (at.Y - h) > PlafondPileCm * k) break;   // la pile s'arrête (plafond)
					string texte = bottes[i]["texte"].AsString(), forme = texte.Contains(", tordu,") ? "tordu" : "droit";
					dernier = Ajouter(objets, Mots(bottes[i]));
					t.Poser(fr, $"{g}_{forme}", at, c => Seche(c, texte), dernier);
					at.Y -= h;
				}
				if (dernier >= 0 && i < bottes.Count)   // les fagots qui ne tiennent plus : dits par la botte du haut
					objets[dernier].Bulle += "\n— empilés derrière —\n" + string.Join("\n", bottes.GetRange(i, bottes.Count - i).ConvertAll(Mots));
			}
			string mele = Texte(ap, "bois_mele");
			if (mele != null)
				Tas(t, "interieur_bois_mele", mele, mele[(mele.IndexOf('—') + 1)..].Trim(), place("bois_mele"), objets,
					c => mele.Contains("vermoulu") ? Base(CSec, c).Lerp(Vermoulu, 0.45f) : Base(CSec, c));
			string feuilles = Texte(ap, "feuilles");
			if (feuilles != null)
				Tas(t, "interieur_feuilles", $"feuilles — {feuilles}", feuilles, place("feuilles"), objets, c => Base(CSec, c));
		}

		private static void Tas(ToileInterieure t, string recette, string bulle, string quantite, Vector2I at,
			List<PieceInterieure.Objet> objets, System.Func<string, Color> teinte)
		{
			var r = InterieurSplats.De(recette);
			if (r == null) return;
			var tailles = r.Notes["taille_de"].AsGodotDictionary();
			string pose = tailles.ContainsKey(quantite) ? tailles[quantite].AsString() : "moyen";
			t.Poser(r, pose, at, teinte, Ajouter(objets, bulle));
		}

		// ÉTAGÈRE : pots et voile (objets du pont rangés ici), paniers, tuteurs (matériel possédé).
		private static void Etagere(ToileInterieure t, GDict ap, GArray outils, GArray possede,
			List<PieceInterieure.Objet> objets, System.Func<string, Vector2I> place)
		{
			var r = InterieurSplats.De("interieur_objets");
			if (r == null) return;
			foreach (var ov in outils)
			{
				var o = ov.AsGodotDictionary();
				string id = o["id"].AsString();
				if ((id == "pots" || id == "voile") && o["lieu"].AsString() == "appentis")
					t.Poser(r, id, place(id), c => Base(CSec, c), Ajouter(objets, WorldView.NomObjet(id)));
			}
			int n = ap != null ? Mathf.Min(ap["paniers"].AsInt32(), PaniersMax) : 0;
			if (n > 0)
			{
				int id = Ajouter(objets, n == 1 ? "un panier d'osier, prêt pour glaner" : "des paniers d'osier, prêts pour glaner");
				for (int i = 0; i < n; i++)
					t.Poser(r, "panier", place("paniers") + new Vector2I(i * 6 - (n - 1) * 3, 0), c => Base(CSec, c), id);
			}
			foreach (var mv in possede)
			{
				string m = mv.AsString();
				if (m == "tuteurs") t.Poser(r, m, place(m), c => Base(CSec, c), Ajouter(objets, WorldView.NomObjet(m)));
				else Signaler(m);
			}
		}

		// OUTILS : rangés ici (état composé, menu Prendre / Affûter) ; ailleurs → silhouette sombre
		// (menu Ranger ici s'il est sur soi) ; jamais possédé → rien.
		private void Outils(ToileInterieure t, GArray outils, List<PieceInterieure.Objet> objets, System.Func<string, Vector2I> place)
		{
			var parId = new Dictionary<string, GDict>();
			foreach (var ov in outils) parId[ov.AsGodotDictionary()["id"].AsString()] = ov.AsGodotDictionary();
			foreach (var (id, _) in parId)
				if (System.Array.IndexOf(AvecSilhouette, id) < 0 && System.Array.IndexOf(AuSol, id) < 0
					&& id != "pots" && id != "voile") Signaler(id);
			var ordre = new List<string>(AvecSilhouette[..8]);
			ordre.AddRange(AuSol);
			ordre.Add("hache");
			foreach (string id in ordre)
			{
				if (!parId.TryGetValue(id, out var o)) continue;
				var r = InterieurSplats.De("interieur_outil_" + id);
				if (r == null) continue;
				string lieu = o["lieu"].AsString(), nom = WorldView.NomObjet(id);
				var etatA = o["etat"].AsGodotArray();
				var etat = new HashSet<string>();
				foreach (var e in etatA) etat.Add(e.AsString());
				bool lame = r.Poses.ContainsKey("tete_nette");
				if (lieu == "appentis")
				{
					int k = Ajouter(objets, $"{nom} — {AtelierPanel.EtatEnMots(etatA)}");
					bool rouille = etat.Contains("rouille");
					t.Poser(r, OutilNode.PoseManche(etat), place(id), c => OutilNode.TeinteCouche(c, rouille), k);
					t.Poser(r, OutilNode.PoseTete(etat, lame), place(id), c => OutilNode.TeinteCouche(c, rouille), k);
					objets[k].Menu.Add(new PieceInterieure.Choix("Prendre", () => _bridge.SaisirOutil(id), Fermer: true,
						SiApplique: () => _armer?.Invoke(id)));
					if (etat.Contains("emousse")) objets[k].Menu.Add(new PieceInterieure.Choix("Affûter", () => _bridge.Affuter(id)));
				}
				else if (System.Array.IndexOf(AvecSilhouette, id) >= 0)
				{
					int k = Ajouter(objets, $"{nom} — {AtelierPanel.Lieu(lieu)}");
					t.Poser(r, "manche", place(id), _ => Silhouette, k, Silhouette);
					t.Poser(r, lame ? "tete_nette" : "tete", place(id), _ => Silhouette, k, Silhouette);
					if (lieu == "main" || lieu == "porte")
						objets[k].Menu.Add(new PieceInterieure.Choix("Ranger ici", () => _bridge.RangerOutil(id, "appentis")));
				}
			}
		}

		private static int Ajouter(List<PieceInterieure.Objet> objets, string bulle)
		{
			objets.Add(new PieceInterieure.Objet { Bulle = bulle });
			return objets.Count - 1;
		}

		private static string Mots(GDict f) => $"{f["texte"].AsString()} — {f["quantite"].AsString()}";

		// La grosseur (clé de pose) d'un fagot, lue sur ses mots (`notes.grosseur_mots` du manifeste).
		private static string Grosseur(InterieurSplats.Recette r, string texte)
		{
			foreach (var kv in r.Notes["grosseur_mots"].AsGodotDictionary())
				if (texte.Contains(kv.Value.AsString())) return kv.Key.AsString();
			return null;
		}

		// Vert / qui sèche / sec : la base de la couche glisse du vert au sec.
		private static Color Seche(string couche, string texte)
		{
			Color sec = Base(CSec, couche);
			if (!CVert.TryGetValue(couche, out var vert)) return sec;
			return texte.EndsWith("encore vert") ? vert : texte.EndsWith("qui sèche") ? vert.Lerp(sec, 0.5f) : sec;
		}

		private static Color Base(Dictionary<string, Color> t, string couche) =>
			t.TryGetValue(couche, out var c) ? c : CDecor.TryGetValue(couche, out var d) ? d : new Color("808080");

		private static string Texte(GDict d, string k) =>
			d.ContainsKey(k) && d[k].VariantType == Variant.Type.String ? d[k].AsString() : null;

		private static void Signaler(string id)
		{
			if (_signales.Add(id)) GD.Print($"[PieceInterieure] « {id} » n'a pas de place à l'appentis : ignoré.");
		}
	}
}
