// SYMBIOSE — AtelierNode.cs (sprint ATELIER BÂTI ③, D153 §4)
// L'ATELIER posé par le joueur sur ses plots, lu au pont : `player.atelier` = {tile, orientation,
// face (sud|est|nord|ouest), etat (chantier|bati), semaines (chantier), rect MONDE}
// (tools/simserver/atelier_pont.py). Une seule pièce cuite (`atelier`, 4 lacets, 3 poses) :
//   • `chantier_1` la semaine de la pose, `chantier_2` les suivantes, puis `bati` (le moteur
//     bascule au bout de SEMAINES_CHANTIER = 3 semaines, sim/atelier_batiment.py) ;
//   • la FAÇADE (porte, avant-toit, bûches percées) regarde la direction MONDE de `face` ;
//   • les OUTILS RANGÉS à l'Atelier (lieu `atelier`) couchés au sol sous l'avant-toit, dans leur
//     état d'usure (OutilNode, comme sous l'appentis) — seulement une fois bâti. DÉBRANCHÉ depuis INTÉRIEUR
//     ATELIER ④ (D185) : WorldView n'envoie plus d'outil (`OutilsRangesDehors`), seul le banc en pose.
// La vue montre, elle ne décide rien : emprise, état et lieu des outils viennent du moteur.
// Ombres reçues (D156, ombres de plantes sur façade/toit) : NON branchées ici (reliquat noté au
// 00_etat du sprint) — le bâtiment est cuit au soleil fixe comme l'appentis.
//
// Les cotes ci-dessous sont LUES par la cuisson (tools/splat/recettes/atelier.js, `dimCm`) : les
// changer recuit la pièce. Longueur × profondeur = l'emprise du moteur (6 × 4 plots de 50 cm).
//
// 📖 Pédagogie Godot : comme AppentisNode, le nœud ne fait que POSER des pièces précuites dans un
// lot de triangles (Passes) ; le choix du LACET (PiecesSol.Lacet) projette la direction MONDE de la
// façade à l'écran, donc la même pièce tourne avec la vue D35. Repli sans splats : des aplats.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class AtelierNode : Node2D
	{
		internal const float LongCm = 300f;
		internal const float ProfCm = 200f;
		internal const float MurCm = 220f;
		internal const float FaiteCm = 300f;
		internal const float AttacheCm = 150f;
		internal const float AvantToitCm = 45f;
		private const string R = "atelier";
		private static readonly string[] Recettes = { R };
		// Outils couchés sous l'avant-toit (placeholders F5) : à x cm devant la façade, répartis en z.
		private const float OutilXCm = 125f, OutilZ0Cm = -60f, OutilZ1Cm = 140f;
		private static readonly Color Bois = new("9a7a54"), Ardoise = new("56606a"), Porte = new("6a4e34"),
			Ecorce = new("6e5038"), Trou = new("241c18");

		/// <summary>Centre MONDE (cm) de l'emprise : sert au clic et au tri.</summary>
		public Vector2 MondeCm;
		/// <summary>Direction MONDE unitaire de la façade (porte, avant-toit).</summary>
		public Vector2 Sortant = Vector2.Down;
		private string _pose = "chantier_1";
		private readonly List<(string Id, string[] Etat)> _outils = new();
		private string _cle = "";
		private int _signature = int.MinValue;
		private readonly Passes _passes = new();
		private Node2D _ranges;
		private bool _rangesSales = true;

		/// <summary>Pose cuite (chantier_1|chantier_2|bati) et outils rangés. Redessine s'ils changent.</summary>
		public void PoserEtat(string pose, IEnumerable<(string Id, string[] Etat)> outils)
		{
			var l = new List<(string, string[])>(outils);
			string cle = pose + "|" + string.Join(";", l.ConvertAll(o => o.Item1 + ":" + string.Join(",", o.Item2)));
			if (cle == _cle) return;
			_cle = cle;
			_pose = pose;
			_outils.Clear();
			_outils.AddRange(l);
			QueueRedraw();
			_rangesSales = true;
		}

		/// <summary>Lu par le banc.</summary>
		public string Pose => _pose;

		/// <summary>La pose cuite d'un état du pont : chantier semaine 1, 2…, puis bâti.</summary>
		public static string PoseDe(string etat, int semaines) =>
			etat == "bati" ? "bati" : semaines >= 2 ? "chantier_2" : "chantier_1";

		public override void _Ready()
		{
			_ranges = new Node2D { Name = "OutilsRanges" };
			AddChild(_ranges);
		}

		public override void _Process(double delta)
		{
			if (_rangesSales) Ranger();
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		// Point écran (relatif au nœud) d'un point local (x vers la façade, z le long), à hauteur h.
		private Vector2 Local(float x, float z, float hCm)
		{
			Vector2 le = new(-Sortant.Y, Sortant.X);
			Vector2 d = Sortant * x + le * z;
			return WorldView.WorldToScreenOffset(d.X, d.Y) - new Vector2(0f, hCm * WorldView.PxPerCmZ);
		}

		public override void _Draw()
		{
			var j = StructuresSplats.Jeu("atelier", Recettes);
			if (!StructuresSplats.Complet(j, Recettes) || !j.Recettes[R].Poses.ContainsKey(_pose))
			{ Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			int lacet = PiecesSol.Lacet(j, R, Mathf.Atan2(Sortant.Y, Sortant.X));
			int v = PiecesSol.Pose(j, R, _pose);
			var couches = j.Recettes[R].Couches;
			for (int c = 0; c < couches.Length; c++)
				PiecesSol.Poser(lot, j, new PiecesSol.Cle(R, 100, c, lacet, v), Local(0f, 0f, AttacheCm),
					StructuresSplats.Code(Teinte(couches[c])));
			_passes.Dessiner(this);
		}

		private static Color Teinte(string couche) => couche switch
		{
			"toit" => Ardoise, "porte" => Porte, "ecorce" => Ecorce, "trou" => Trou, _ => Bois,
		};

		// Les outils rangés à l'Atelier, couchés sous l'avant-toit, une fois bâti (patron AppentisNode).
		private void Ranger()
		{
			if (_ranges == null) return;
			_rangesSales = false;
			foreach (var n in _ranges.GetChildren()) n.QueueFree();
			if (_pose != "bati") return;
			var rang = _outils.FindAll(o => System.Array.IndexOf(OutilNode.Outils, o.Id) >= 0);
			rang.Sort((a, b) => System.Array.IndexOf(OutilNode.Outils, a.Id).CompareTo(System.Array.IndexOf(OutilNode.Outils, b.Id)));
			float pas = (OutilZ1Cm - OutilZ0Cm) / Mathf.Max(rang.Count, 1);
			var poses = new List<OutilNode>();
			for (int i = 0; i < rang.Count; i++)
			{
				var n = new OutilNode { Name = "Range_" + rang[i].Id, Outil = rang[i].Id, MondeCm = MondeCm,
					Position = Local(OutilXCm, OutilZ0Cm + (i + 0.5f) * pas, 0f) };
				n.PoserEtat(rang[i].Etat);
				poses.Add(n);
			}
			poses.Sort((a, b) => a.Position.Y.CompareTo(b.Position.Y));
			foreach (var n in poses) _ranges.AddChild(n);
		}

		// Repli sans splats : la boîte des murs (ou les seuls poteaux en chantier) et un toit d'aplats.
		private void DessinerRepli()
		{
			float p = ProfCm / 2f, l = LongCm / 2f;
			var coins = new[] { (-p, -l), (p, -l), (p, l), (-p, l) };
			if (_pose != "bati")
			{
				foreach (var (x, z) in coins) DrawLine(Local(x, z, 0f), Local(x, z, MurCm), Bois, 2f);
				return;
			}
			foreach (var (x, z) in coins) DrawLine(Local(x, z, 0f), Local(x, z, MurCm), Bois, 3f);
			DrawColoredPolygon(new[] { Local(p, -l, 0f), Local(p, l, 0f), Local(p, l, MurCm), Local(p, -l, MurCm) }, Bois);
			DrawColoredPolygon(new[] { Local(0f, -l, FaiteCm), Local(0f, l, FaiteCm),
				Local(p + AvantToitCm, l, MurCm - 36f), Local(p + AvantToitCm, -l, MurCm - 36f) }, Ardoise);
			DrawColoredPolygon(new[] { Local(0f, -l, FaiteCm), Local(0f, l, FaiteCm), Local(-p, l, MurCm), Local(-p, -l, MurCm) }, Ardoise);
		}
	}
}
