// SYMBIOSE — PlacesAtelier.cs (sprint INTÉRIEUR ATELIER ④, D185 §1, §3-§4)
// La TABLE DE PLACES de l'ATELIER BÂTI (lieu `atelier` du moteur), la pièce où l'on construit et entretient :
//   • ÉTABLI à gauche : lui-même cliquable (construire, ranger ici, démonter) ; dessus et autour, un objet
//     d'établi par place (étau, pierre, huile, brosse, lime, meule, enclumette). Pas possédé, ou ailleurs →
//     place VIDE, sans silhouette : on ne révèle pas le catalogue ;
//   • MUR et RÂTELIER : les outils de jardin, comme à l'abri (présent / silhouette / rien), hache comprise ;
//   • OUTILS D'ATELIER (marteau, maillet…) : décor, une bulle et rien d'autre.
// L'ordre d'écriture EST la profondeur (peintre). Les verbes : world/GestesEtabli.cs ; le commun : PlacesPiece.cs.
//
// SANS SILHOUETTE = PAS DE « Ranger ici » sur l'objet (arrosoir, pierre, étau…) : c'est l'ÉTABLI qui le propose,
// une ligne par objet porté qui a sa place ici.
// « Prendre » : outils et pierre (elle va et vient entre l'abri et l'atelier). Les autres objets d'établi restent
// là : rangés ensuite à l'abri, ils n'y auraient pas de place et disparaîtraient de la vue.
//
// 📖 Pédagogie : l'établi est un FOND (`ToileInterieure.Fonds`) : au pixel près il répond, mais à 6 px d'art
// d'un objet posé dessus c'est l'objet qui gagne — sinon la pierre, haute de 3 px, serait presque impossible à viser.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal sealed class PlacesAtelier : IContenuPiece
	{
		private const string Decor = "interieur_atelier", Objets = "interieur_atelier_objets", Lieu = "atelier";
		private static readonly string[] SurEtabli = { "brosse", "lime", "pierre", "etau", "huile_lin" };
		private static readonly string[] AuSol = { "meule", "enclumette" };
		private static readonly string[] Pendus =
			{ "hache", "coupe_branches", "scie", "serpe", "secateur", "greffoir", "pioche", "beche", "grelinette" };
		private static readonly (string Pose, string Nom)[] OutilsAtelier =
			{ ("marteau", "marteau"), ("maillet", "maillet"), ("vilebrequin", "vilebrequin"), ("equerre", "équerre"), ("rabot", "rabot") };
		// Teintes des objets d'établi (planche tools/splat/controle_perspective_etabli.js, `OBJET`).
		private static readonly Dictionary<string, Color> CObjet = new()
		{
			["bois"] = new("6a4c30"), ["metal"] = new("4a4e54"), ["pierre"] = new("8a8c90"), ["acier"] = new("8e969e"),
			["bout"] = new("c8a878"), ["ecorce"] = new("5a4836"), ["pot"] = new("b0603a"), ["huile"] = new("c8902c"),
		};

		private readonly PlacesPiece _p;
		private readonly GestesEtabli _gestes;

		public PlacesAtelier(SimBridge bridge, System.Action<string> armer, System.Action<string> dire)
		{ _p = new PlacesPiece(bridge, armer, Lieu); _gestes = new GestesEtabli(bridge, dire); }

		public Vector2I Cadre => PlacesPiece.Cadre(Decor);

		public string Cle(GDict pl) => PlacesPiece.Cle(pl);

		public List<PieceInterieure.Objet> Composer(ToileInterieure t, GDict pl)
		{
			var objets = new List<PieceInterieure.Objet>();
			var outils = PlacesPiece.ParId(pl);
			bool Ici(string id) => outils.TryGetValue(id, out var o) && o["lieu"].AsString() == Lieu;

			PlacesPiece.Decor(t, Decor, "mur", "gauche", "fenetre", "droite", "toit", "sol", "panneau", "outils", "ratelier",
				"planche_atelier");
			foreach (var (pose, nom) in OutilsAtelier)
				PlacesPiece.Poser(t, Decor, pose, PlacesPiece.TeinteDecor, PlacesPiece.Ajouter(objets, nom));
			Etabli(t, objets, outils, pl);

			foreach (string id in SurEtabli) ObjetEtabli(t, objets, outils, id);
			foreach (string id in Pendus) Outil(t, objets, outils, id, Ici, pl, silhouette: true);
			Outil(t, objets, outils, "arrosoir", Ici, pl, silhouette: false);
			foreach (string id in AuSol) ObjetEtabli(t, objets, outils, id);
			// Brouette (BROUETTE ②) : son ombre seulement quand elle suit → « Ranger ici », puis « Emmancher ».
			Outil(t, objets, outils, "brouette", Ici, pl, outils.TryGetValue("brouette", out var b) && b["lieu"].AsString() == "suit");
			PlacesPiece.Decor(t, Decor, "cadre");

			foreach (string id in outils.Keys)   // broyeur (sa place ici n'est pas tranchée), pots, voile…
				if (Ici(id) && !ASaPlace(id)) PlacesPiece.Signaler(id, Lieu);
			return objets;
		}

		private static bool SansSilhouette(string id) =>
			id == "arrosoir" || System.Array.IndexOf(SurEtabli, id) >= 0 || System.Array.IndexOf(AuSol, id) >= 0;

		private static bool ASaPlace(string id) => id == "brouette" || SansSilhouette(id) || System.Array.IndexOf(Pendus, id) >= 0;

		// L'établi : construire, ranger ici ce qu'on porte et qui n'a pas de silhouette, démonter (en dernier).
		private void Etabli(ToileInterieure t, List<PieceInterieure.Objet> objets, Dictionary<string, GDict> outils, GDict pl)
		{
			int k = PlacesPiece.Ajouter(objets, "établi");
			PlacesPiece.Poser(t, Decor, "etabli", PlacesPiece.TeinteDecor, k);
			t.Fonds.Add(k);
			var menu = objets[k].Menu;
			menu.AddRange(_gestes.Etabli(pl));
			foreach (var (id, o) in outils)
				if (SansSilhouette(id) && o["lieu"].AsString() is "main" or "porte")
					menu.Insert(menu.Count - 1, _p.RangerIci(id, $"Ranger ici : {WorldView.NomObjet(id)}"));
		}

		// Un objet d'établi : toutes ses poses cuites (la meule en a quatre) sous UN numéro d'objet.
		private void ObjetEtabli(ToileInterieure t, List<PieceInterieure.Objet> objets, Dictionary<string, GDict> outils, string id)
		{
			if (!outils.TryGetValue(id, out var o) || o["lieu"].AsString() != Lieu) return;
			var poses = InterieurSplats.De(Objets)?.Notes["poses_de"].AsGodotDictionary()[id].AsStringArray();
			if (poses == null) return;
			if (id == "pierre") { _p.Objet(t, objets, o, Objets, poses, Teinte, ici: true); return; }
			int k = PlacesPiece.Ajouter(objets, WorldView.NomObjet(id));
			foreach (string pose in poses) PlacesPiece.Poser(t, Objets, pose, Teinte, k);
		}

		private static Color Teinte(string couche) => CObjet.TryGetValue(couche, out var c) ? c : new Color("808080");

		// Un outil de jardin : dessin, « Prendre » et silhouette communs ; ici s'ajoute l'entretien.
		private void Outil(ToileInterieure t, List<PieceInterieure.Objet> objets, Dictionary<string, GDict> outils, string id,
			System.Predicate<string> ici, GDict pl, bool silhouette)
		{
			if (!outils.TryGetValue(id, out var o)) return;
			int k = _p.PoserOutil(t, objets, o, "interieur_atelier_outil_" + id, ici(id), silhouette, out var etat);
			if (k < 0 || !ici(id)) return;
			if (o.ContainsKey("huile") && o["huile"].VariantType == Variant.Type.String) objets[k].Bulle += ", " + o["huile"].AsString();
			objets[k].Menu.AddRange(_gestes.Entretien(o, etat, ici, pl));
		}
	}
}
