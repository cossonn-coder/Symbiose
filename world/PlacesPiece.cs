// SYMBIOSE — PlacesPiece.cs (sprint PERSPECTIVE DES INTÉRIEURS ④, D185 §2-§3)
// Ce que les TABLES DE PLACES ont en commun (world/PlacesAbri.cs, world/PlacesAppentis.cs,
// world/PlacesAtelier.cs) : poser le décor en panneaux, poser un objet cuit À SA PLACE par l'ancre de son manifeste
// (`notes.ancre_px`), et composer un OUTIL avec sa bulle et son menu :
//   • rangé ici → l'outil dans son état ; « Prendre » (en main, geste armé), « Affûter » (mini-jeu) si la lame
//     est émoussée et qu'une pierre est là, « Emmancher » INACTIF si le manche manque (dit où aller) ;
//   • possédé ailleurs → silhouette (même pochoir, une seule teinte) + bulle « où » ; « Ranger ici »
//     s'il est sur soi ; sans silhouette (gros objets au sol) → rien ;
//   • jamais possédé → rien (l'appelant ne le trouve pas au bloc joueur).
//
// 📖 Pédagogie : en perspective, un objet n'a la bonne image qu'à UN endroit. La place n'est donc plus un
// choix de la vue mais une donnée de la cuisson : la table ne dit que quoi, dans quel ordre.
// La vue ne décide rien : le menu propose, le moteur juge et répond en mots.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	internal sealed class PlacesPiece
	{
		// Rampes des planches de contrôle (tools/splat/controle_perspective*.js).
		private static readonly Color Silhouette = new("4a3624");
		private static readonly Dictionary<string, Color> CDecor = new()
		{
			["bois"] = new("8a6a48"), ["plancher"] = new("6e5a44"), ["meuble"] = new("6a4c30"), ["metal"] = new("4a4e54"),
			["terre"] = new("6e5a44"), ["pierre"] = new("8a8c90"), ["ecorce"] = new("5a4836"), ["bout"] = new("c8a878"),
			["acier"] = new("8e969e"), ["vitre"] = new("9cc0cc"), ["jour"] = new("e8c880"),   // atelier
		};
		private static readonly Dictionary<string, Color> CStock = new()
		{
			["bois"] = new("7c6248"), ["bout"] = new("d4bc8c"), ["lien"] = new("4e3c26"), ["osier"] = new("b08850"),
			["feuille"] = new("8a4a22"), ["feuille_claire"] = new("c0843a"), ["pot"] = new("b0603a"),
			["voile"] = new("dcdcd2"), ["pierre"] = new("8a8c90"),
		};
		private static readonly HashSet<string> _signales = new();

		private readonly SimBridge _bridge;
		private readonly System.Action<string> _armer;
		private readonly string _lieu;   // le lieu du moteur où « Ranger ici » range

		public PlacesPiece(SimBridge bridge, System.Action<string> armer, string lieu)
		{ _bridge = bridge; _armer = armer; _lieu = lieu; }

		// --- Décor et objets ---------------------------------------------------------

		public static Vector2I Cadre(string decor)
		{
			var n = InterieurSplats.De(decor)?.Notes;
			if (n == null || !n.ContainsKey("cadre_px")) return new Vector2I(480, 270);
			var c = n["cadre_px"].AsInt32Array();
			return new Vector2I(c[0], c[1]);
		}

		public static void Decor(ToileInterieure t, string recette, params string[] panneaux)
		{
			foreach (string p in panneaux) Poser(t, recette, p, TeinteDecor, -1);
		}

		/// <summary>Pose une pièce cuite à SA place (ancre du manifeste), décalée de `decal` px d'art au besoin.</summary>
		public static void Poser(ToileInterieure t, string recette, string pose, System.Func<string, Color> teinte,
			int id, Color? masque = null, Vector2I decal = default)
		{
			var r = InterieurSplats.De(recette);
			if (r?.Ancre(pose) is Vector2I a) t.Poser(r, pose, a + decal, teinte, id, masque);
		}

		public static int Ajouter(List<PieceInterieure.Objet> objets, string bulle)
		{
			objets.Add(new PieceInterieure.Objet { Bulle = bulle });
			return objets.Count - 1;
		}

		/// <summary>Teinte de base d'une couche du DÉCOR.</summary>
		public static Color TeinteDecor(string couche) => Base(CDecor, couche);

		/// <summary>Teinte de base d'une couche de STOCK (bois, osier, pots, feuilles…).</summary>
		public static Color Stock(string couche) => Base(CStock, couche);

		private static Color Base(Dictionary<string, Color> t, string couche) =>
			t.TryGetValue(couche, out var c) ? c : new Color("808080");

		// --- Bloc joueur -------------------------------------------------------------

		/// <summary>Clé du bloc joueur que lisent les pièces : outils, appentis, matériel possédé, mains (tolérance et
		/// geste sûr des mini-jeux : ils bougent à chaque réussite).</summary>
		public static string Cle(GDict pl) => pl == null ? "" : Json.Stringify(new GDict
		{
			["o"] = Lire(pl, "outils"), ["a"] = Lire(pl, "appentis"), ["m"] = Lire(pl, "materiel_possede"), ["g"] = Lire(pl, "mains"),
			["r"] = Lire(pl, "reserve"),   // les étagères de l'appentis (world/PlacesReserve.cs)
		});

		private static Variant Lire(GDict d, string k) => d != null && d.ContainsKey(k) ? d[k] : default;

		public static GArray Liste(GDict pl, string k) =>
			Lire(pl, k) is { VariantType: Variant.Type.Array } v ? v.AsGodotArray() : new GArray();

		/// <summary>`player.appentis`, ou null (monde sans appentis).</summary>
		public static GDict Appentis(GDict pl) =>
			Lire(pl, "appentis") is { VariantType: Variant.Type.Dictionary } v ? v.AsGodotDictionary() : null;

		public static Dictionary<string, GDict> ParId(GDict pl)
		{
			var d = new Dictionary<string, GDict>();
			foreach (var v in Liste(pl, "outils")) { var o = v.AsGodotDictionary(); d[o["id"].AsString()] = o; }
			return d;
		}

		/// <summary>Un objet rangé ici sans place dans la pièce : une ligne au journal, jamais de plantage.</summary>
		public static void Signaler(string id, string piece)
		{
			if (_signales.Add(piece + id)) GD.Print($"[PieceInterieure] « {id} » n'a pas de place dans la pièce {piece} : ignoré.");
		}

		// --- Outils --------------------------------------------------------------------

		/// <summary>Un outil à manche et tête, dans son état ; `ici` = rangé dans cette pièce ; `pierre` = on
		/// peut y affûter (mini-jeu réglé par le bloc `joueur`) ; `silhouette` = l'outil absent laisse son ombre (faux : gros objets au sol).</summary>
		public void Outil(ToileInterieure t, List<PieceInterieure.Objet> objets, GDict o, string recette, bool ici,
			bool pierre, bool silhouette = true, GDict joueur = null)
		{
			int k = PoserOutil(t, objets, o, recette, ici, silhouette, out var etat);
			if (k < 0 || !ici) return;
			string id = o["id"].AsString();
			if (pierre && etat.Contains("emousse"))
				objets[k].Menu.AddRange(MiniJeux.Affuter(_bridge, joueur, id, "pierre", "Affûter"));
			if (etat.Contains("manche_casse") || etat.Contains("sans_manche"))
				objets[k].Menu.Add(new PieceInterieure.Choix("Emmancher — cela se fait à l'atelier", null));
		}

		/// <summary>L'outil dessiné dans son état, avec « Prendre » ou « Ranger ici », sans verbe d'entretien (chaque
		/// pièce ajoute les siens). Rend son numéro (−1 si rien n'est posé) et ses états lus.</summary>
		public int PoserOutil(ToileInterieure t, List<PieceInterieure.Objet> objets, GDict o, string recette, bool ici,
			bool silhouette, out HashSet<string> etat)
		{
			etat = new HashSet<string>();
			var r = InterieurSplats.De(recette);
			if (r == null) return -1;
			foreach (var e in o["etat"].AsGodotArray()) etat.Add(e.AsString());
			bool lame = r.Poses.ContainsKey("tete_nette"), rouille = etat.Contains("rouille");
			string[] poses = ici ? new[] { OutilNode.PoseManche(etat), OutilNode.PoseTete(etat, lame) }
				: new[] { "manche", lame ? "tete_nette" : "tete" };
			return Objet(t, objets, o, recette, poses, c => OutilNode.TeinteCouche(c, rouille), ici, silhouette);
		}

		/// <summary>« Ranger ici » un objet qu'on porte.</summary>
		public PieceInterieure.Choix RangerIci(string id, string verbe = "Ranger ici") =>
			new(verbe, () => _bridge.RangerOutil(id, _lieu));

		/// <summary>Un objet du registre (outil, pots, voile, pierre) : présent → « Prendre » ; ailleurs →
		/// silhouette, « Ranger ici » s'il est sur soi. Rend son numéro, −1 si rien n'est posé.</summary>
		public int Objet(ToileInterieure t, List<PieceInterieure.Objet> objets, GDict o, string recette, string[] poses,
			System.Func<string, Color> teinte, bool ici, bool silhouette = true)
		{
			if (!ici && !silhouette) return -1;
			string id = o["id"].AsString(), lieu = o["lieu"].AsString(), nom = WorldView.NomObjet(id);
			int k = Ajouter(objets, $"{nom} — {(ici ? AtelierPanel.EtatEnMots(o["etat"].AsGodotArray()) : AtelierPanel.Lieu(lieu))}");
			foreach (string p in poses)
				if (p != null) Poser(t, recette, p, teinte, k, ici ? null : Silhouette);
			if (ici)
				objets[k].Menu.Add(new PieceInterieure.Choix("Prendre", () => _bridge.SaisirOutil(id), Fermer: true,
					SiApplique: () => _armer?.Invoke(id)));
			else if (lieu is "main" or "porte" or "suit")
				objets[k].Menu.Add(RangerIci(id));
			return k;
		}
	}
}
