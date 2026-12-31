// SYMBIOSE — OutilNode.cs (sprint OUTILS INCARNÉS ⑦, conception §2.3, §7, D8/D12)
// UN OUTIL POSÉ AU JARDIN : ses pièces cuites au ⑥ (`outil_<nom>`, une pose = une pièce,
// toutes à la MÊME attache) composées à l'affichage selon l'état LU au pont
// (`player.outils[*].etat`, mots de sim/outils_usure.py `etat_lisible`) :
//   • manche : `manche` entier, `moignon` si manche_casse, rien si sans_manche ;
//   • tête   : `tete_emoussee` si emousse, sinon `tete_nette` (outil à lame) ou `tete` ;
//   • rouille: la couche `metal` prend la teinte rouille — aucune recuisson (D12).
// Ordre : le manche PUIS la tête (la tête se lit par-dessus). Couchés au sol, axe ∥ est ;
// l'arrosoir et le broyeur sont DEBOUT : leur attache est au milieu de leur hauteur.
// WorldView.Outils.cs pose un nœud par outil au lieu `jardin` et le retire sinon.
//
// 📖 Pédagogie Godot : un Node2D à _Draw, enfant de "Objects" (tri en Y = profondeur
// iso). Il ne se redessine que si l'état lu ou la signature de vue (palier, soleil,
// interrupteur Maj+F11) change — jamais par image.
//
// BROUETTE ② (D153 §5) : la brouette qui suit le joueur se dessine CHARGÉE dès qu'il porte un outil : après la
// tête, la pièce `charge` (outils couchés dans la caisse) ou, s'il emmène le broyeur, la pièce du broyeur elle-même
// reposée au fond de la caisse ; puis `avant`, le côté vu de la caisse, qui en cache le bas.
//
// PETITS CORRECTIFS ④ d : la terre qu'elle porte emplit la caisse, sous les outils (OutilNode.Terre.cs).
//
// Repli : splats coupés ou planche absente → un trait (manche) et un pavé (tête) en
// aplats, pour que l'outil reste trouvable. Purement visuel : golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class OutilNode : Node2D
	{
		internal static readonly string[] Outils =
			{ "secateur", "coupe_branches", "scie", "greffoir", "serpe", "hache", "pioche", "beche", "grelinette", "arrosoir", "broyeur", "brouette" };
		private static readonly string[] Recettes = System.Array.ConvertAll(Outils, o => "outil_" + o);
		// Hauteur de l'attache (cm au-dessus du sol) des outils DEBOUT (notes.dims_cm du ⑥).
		private static readonly Dictionary<string, float> AttacheDebout = new() { ["arrosoir"] = 18f, ["broyeur"] = 36f, ["brouette"] = 30f };
		private const float FondCaisseCm = 33f;   // fond de la caisse au-dessus du sol (notes.dims_cm.fond de la brouette)
		// Teintes de base des couches (celles de la planche de contrôle du ⑥,
		// tools/splat/controle_outils.js) ; la rouille ne change QUE le métal.
		private static readonly Color Metal = new("9aa0a8"), Rouille = new("8a4a2a"), Fil = new("eef0f2"),
			Bois = new("a57a4c"), Poignee = new("b8402c"), Caisse = new("d0702c"),
			Planche = new("6e4a2e"), Toile = new("b89c68");

		/// <summary>Clé du registre (`beche`, `secateur`…).</summary>
		public string Outil;
		/// <summary>Point MONDE (cm) de l'objet : sert au clic (WorldView.Outils.cs).</summary>
		public Vector2 MondeCm;

		/// <summary>Centre de la silhouette, relatif au nœud (FINITIONS INVENTAIRE ①, D6) : l'attache
		/// au sol pour un outil couché, le milieu de sa hauteur pour un outil DEBOUT — c'est
		/// là que le clic doit tomber pour le reprendre.</summary>
		public Vector2 CentreClic =>
			new(0f, -(AttacheDebout.TryGetValue(Outil ?? "", out float h) ? h : 0f) * WorldView.PxPerCmZ);

		/// <summary>RELIQUATS INVENTAIRE ① (R3) : la SILHOUETTE dessinée au palier courant
		/// (rectangle englobant des pièces posées, repère du nœud) — zone de prise au clic et de
		/// surbrillance au survol. Vide tant que le nœud n'a pas été dessiné.</summary>
		public Rect2 Silhouette { get; private set; }
		/// <summary>Incrémenté à chaque dessin d'un outil : la vue sait qu'une silhouette a pu
		/// changer (palier, état, nouvel objet) et re-vise l'objet survolé — sans balayer par image.</summary>
		internal static int Generation { get; private set; }

		private HashSet<string> _etat = new();
		private string _etatCle = "";
		private string _charge;   // brouette : null = vide, "outils" ou "broyeur"
		private int _nOutils;
		private (Color Couleur, float Part) _terre;   // part de caisse pleine de terre, 0 = aucune
		private int _signature = int.MinValue;
		private readonly Passes _passes = new();

		/// <summary>État lisible du pont (liste de mots). Redessine seulement s'il change.</summary>
		public void PoserEtat(IEnumerable<string> mots)
		{
			var e = new HashSet<string>(mots);
			var tri = new List<string>(e);
			tri.Sort(System.StringComparer.Ordinal);
			string cle = string.Join(",", tri);
			if (cle == _etatCle) return;
			_etat = e;
			_etatCle = cle;
			QueueRedraw();
		}

		/// <summary>Brouette : ce qu'elle transporte (null = vide, « outils », « broyeur »), combien
		/// d'outils, et la terre, sa couleur et la part de caisse qu'elle emplit.</summary>
		public void PoserCharge(string charge, int nOutils, (Color, float) terre)
		{
			if (charge == _charge && nOutils == _nOutils && terre == _terre) return;
			_charge = charge;
			_nOutils = nOutils;
			_terre = terre;
			QueueRedraw();
		}

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		public override void _Draw()
		{
			string r = "outil_" + Outil;
			var j = StructuresSplats.Jeu("outils", Recettes);
			if (!StructuresSplats.Complet(j, r)) { Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var poses = j.Recettes[r].Poses;
			Vector2 attache = new(0f, -(AttacheDebout.TryGetValue(Outil, out float h) ? h : 0f) * WorldView.PxPerCmZ);
			var lot = _passes.Lot(j.Tex);
			string manche = PoseManche(_etat);
			if (manche != null && poses.ContainsKey(manche))
				StructuresSplats.Poser(lot, j, r, manche, attache, Teinte);
			StructuresSplats.Poser(lot, j, r, PoseTete(_etat, poses.ContainsKey("tete_nette")), attache, Teinte);
			if ((_charge != null || _terre.Part > 0f) && poses.ContainsKey("avant")) DessinerCharge(j, r, attache);
			NoterSilhouette(lot.Bornes());
			_passes.Dessiner(this);
		}

		// Le contenu de la caisse, la terre d'abord et le reste posé dessus, puis son côté vu.
		private void DessinerCharge(PiecesSol.Jeu j, string r, Vector2 attache)
		{
			float leve = _terre.Part > 0f ? DessinerTerre(j) : 0f;
			Vector2 dessus = new(0f, -leve * WorldView.PxPerCmZ);
			var lot = _passes.Lot(j.Tex);
			// Trois outils au plus dans la pièce `charge` ; au-delà, ou derrière le broyeur, leurs fers et
			// leurs manches une fois de plus, décalés, sans le sac.
			if (_nOutils > (_charge == "broyeur" ? 1 : 3))
				foreach (string couche in new[] { "bois", "metal" })
					StructuresSplats.Poser(lot, j, r, "charge", attache + dessus + Point(10f, 6f, 6f), Teinte, 1f, couche);
			if (_charge == "broyeur")
				StructuresSplats.Poser(lot, j, "outil_broyeur", "tete",
					dessus + new Vector2(0f, -(FondCaisseCm + AttacheDebout["broyeur"]) * WorldView.PxPerCmZ), c => TeinteCouche(c, false));
			else if (_charge != null)
				StructuresSplats.Poser(lot, j, r, "charge", attache + dessus, Teinte);
			StructuresSplats.Poser(lot, j, r, "avant", attache, Teinte);
		}

		// AIDES PARTAGÉES (INTÉRIEUR APPENTIS ④) : la pièce de face (world/PlacesAppentis.cs) compose
		// ses outils debout avec la MÊME logique d'état — une seule source, pas de copie.
		/// <summary>Pose du manche selon l'état : `manche`, `moignon` (manche cassé) ou null (sans manche).</summary>
		internal static string PoseManche(ICollection<string> etat) =>
			etat.Contains("sans_manche") ? null : etat.Contains("manche_casse") ? "moignon" : "manche";

		/// <summary>Pose de la tête : `tete_emoussee`/`tete_nette` pour un outil à lame, sinon `tete`.</summary>
		internal static string PoseTete(ICollection<string> etat, bool aLame) =>
			aLame ? (etat.Contains("emousse") ? "tete_emoussee" : "tete_nette") : "tete";

		/// <summary>Couleur de base d'une couche cuite d'outil ; la rouille ne touche que le métal.</summary>
		internal static Color TeinteCouche(string couche, bool rouille) => couche switch
		{
			"metal" => rouille ? Rouille : Metal,
			"tranchant" => Fil,
			"bois" => Bois,
			"poignee" => Poignee,
			"caisse" => Caisse,
			"planche" => Planche,
			"toile" => Toile,
			_ => Metal,
		};

		// Teinte d'une couche cuite ; la rouille ne touche que le métal.
		private Color Teinte(string couche) => TeinteCouche(couche, _etat.Contains("rouille"));

		// Repli sans splats : un manche (trait) et une tête (pavé), couchés vers l'est.
		private void DessinerRepli()
		{
			Vector2 axe = WorldView.WorldToScreenOffset(40f, 0f);
			Color metal = _etat.Contains("rouille") ? Rouille : Metal;
			if (!_etat.Contains("sans_manche"))
				DrawLine(Vector2.Zero, _etat.Contains("manche_casse") ? axe * 0.35f : axe, Bois, 2f);
			var tete = new Rect2(-axe * 0.15f - new Vector2(3f, 2f), new Vector2(6f, 4f));
			DrawRect(tete, metal);
			NoterSilhouette(tete.Expand(Vector2.Zero).Expand(axe));
		}

		/// <summary>Le point `local` (repère du nœud) tombe-t-il sur la silhouette ? Élargie à
		/// `minPx` de demi-côté au moins : au palier ×0,5 un outil ne fait que quelques pixels.</summary>
		public bool Contient(Vector2 local, float minPx)
		{
			if (!Silhouette.HasArea()) return false;
			Vector2 c = Silhouette.GetCenter(), d = (local - c).Abs();
			return d.X <= Mathf.Max(Silhouette.Size.X / 2f + 1f, minPx) && d.Y <= Mathf.Max(Silhouette.Size.Y / 2f + 1f, minPx);
		}

		private void NoterSilhouette(Rect2 r)
		{
			Silhouette = r;
			Generation++;
		}
	}
}
