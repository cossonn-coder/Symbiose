// SYMBIOSE — PlacesAbri.cs (sprint PERSPECTIVE DES INTÉRIEURS ④, D185 §1, §3)
// La TABLE DE PLACES de l'ABRI DE JARDIN, la pièce des OUTILS (lieu `abri` du moteur) :
//   • ÉTAGÈRE : pots, paniers, voile, tuteurs, pierre à aiguiser ;
//   • MUR (crochets) : coupe-branches, scie, serpe, sécateur, greffoir ; RÂTELIER : pioche, bêche, grelinette ;
//   • AU SOL : l'arrosoir (absent → place vide, sans silhouette), la brouette (BROUETTE ②).
// L'ordre d'écriture EST la profondeur (peintre) : décor, étagère, mur, râtelier, arrosoir, cadre.
// Tout outil présent ouvre son menu ; on n'affûte que si la pierre est rangée ici (dit par le pont).
// Règles communes, bulles et verbes : world/PlacesPiece.cs. Hache et broyeur : world/PlacesAppentis.cs.
//
// 📖 Pédagogie : paniers et tuteurs ne sont pas des outils-objets du moteur (un compteur, un marqueur) :
// ils ont une bulle, pas de menu.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal sealed class PlacesAbri : IContenuPiece
	{
		private const string Decor = "interieur_abri", Etagere = "interieur_abri_objets", Lieu = "abri";
		private static readonly string[] Pendus =
			{ "coupe_branches", "scie", "serpe", "secateur", "greffoir", "pioche", "beche", "grelinette" };
		private static readonly string[] Ailleurs = { "hache", "broyeur" };   // leur place est à l'appentis
		private const int PaniersMax = 3;

		private readonly PlacesPiece _p;

		public PlacesAbri(SimBridge bridge, System.Action<string> armer) => _p = new PlacesPiece(bridge, armer, Lieu);

		public Vector2I Cadre => PlacesPiece.Cadre(Decor);

		public string Cle(GDict pl) => PlacesPiece.Cle(pl);

		public List<PieceInterieure.Objet> Composer(ToileInterieure t, GDict pl)
		{
			var objets = new List<PieceInterieure.Objet>();
			var outils = PlacesPiece.ParId(pl);
			bool Ici(string id) => outils.TryGetValue(id, out var o) && o["lieu"].AsString() == Lieu;
			PlacesPiece.Decor(t, Decor, "mur", "gauche", "droite", "toit", "sol", "outils", "etagere", "ratelier");

			void Pose(string id, string recette)   // pots, voile, pierre : un seul morceau, sans usure
			{
				if (outils.TryGetValue(id, out var o))
					_p.Objet(t, objets, o, recette, new[] { id }, PlacesPiece.Stock, Ici(id));
			}
			Pose("pots", Etagere);
			Paniers(t, objets, PlacesPiece.Appentis(pl));
			Pose("voile", Etagere);
			foreach (var m in PlacesPiece.Liste(pl, "materiel_possede"))
				if (m.AsString() == "tuteurs")
					PlacesPiece.Poser(t, Etagere, "tuteurs", PlacesPiece.Stock, PlacesPiece.Ajouter(objets, WorldView.NomObjet("tuteurs") + Soin(PlacesPiece.Appentis(pl), "tuteurs_qualite")));
			Pose("pierre", "interieur_abri_pierre");

			bool pierre = Ici("pierre");
			foreach (string id in Pendus)
				if (outils.TryGetValue(id, out var o)) _p.Outil(t, objets, o, "interieur_abri_outil_" + id, Ici(id), pierre, joueur: pl);
			if (outils.TryGetValue("arrosoir", out var a))
				_p.Outil(t, objets, a, "interieur_abri_outil_arrosoir", Ici("arrosoir"), pierre, silhouette: false);
			if (outils.TryGetValue("brouette", out var b))   // son ombre, seulement quand elle suit : « Ranger ici »
				_p.Outil(t, objets, b, "interieur_abri_outil_brouette", Ici("brouette"), pierre, b["lieu"].AsString() == "suit");
			PlacesPiece.Decor(t, Decor, "cadre");

			foreach (string id in outils.Keys)   // composteur… : rangé ici mais sans place cuite
				if (Ici(id) && System.Array.IndexOf(Pendus, id) < 0 && System.Array.IndexOf(Ailleurs, id) < 0
					&& id is not ("arrosoir" or "brouette" or "pots" or "voile" or "pierre")) PlacesPiece.Signaler(id, Lieu);
			return objets;
		}

		// Le soin mis à l'ouvrage, dans les mots du pont (un mot, ou un par panier sans les redire) ; rien s'il n'en dit rien.
		private static string Soin(GDict ap, string cle)
		{
			if (ap == null || !ap.ContainsKey(cle)) return "";
			var mots = new List<string>();
			foreach (var m in ap[cle].VariantType == Variant.Type.Array ? ap[cle].AsGodotArray() : new Godot.Collections.Array { ap[cle] })
				if (m.VariantType == Variant.Type.String && !mots.Contains(m.AsString())) mots.Add(m.AsString());
			return mots.Count == 0 ? "" : " — " + string.Join(", ", mots);
		}

		// Paniers tressés (compteur du pont) : 3 dessinés au plus, décalés de 6 px d'art.
		private static void Paniers(ToileInterieure t, List<PieceInterieure.Objet> objets, GDict ap)
		{
			int n = ap != null ? Mathf.Min(ap["paniers"].AsInt32(), PaniersMax) : 0;
			if (n <= 0) return;
			int id = PlacesPiece.Ajouter(objets, (n == 1 ? "un panier d'osier, prêt pour glaner" : "des paniers d'osier, prêts pour glaner") + Soin(ap, "paniers_qualite"));
			for (int i = 0; i < n; i++)
				PlacesPiece.Poser(t, Etagere, "panier", PlacesPiece.Stock, id, decal: new Vector2I(i * 6 - (n - 1) * 3, 0));
		}
	}
}
