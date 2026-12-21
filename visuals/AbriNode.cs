// SYMBIOSE — AbriNode.cs (sprint ABRI DE JARDIN ②, D185 §1)
// L'ABRI DE JARDIN adossé au pignon OPPOSÉ à l'appentis, lu au pont : `world.abri` (emprise MONDE,
// côté est|ouest, sim/abri_lieu.py). Une seule pièce cuite (`abri`, 4 lacets) : une cabane FERMÉE
// en planches à clin, PORTE (fermée) au milieu de la façade, toit à un pan de feutre sur liteaux
// avec un court avant-toit — l'appentis, lui, est OUVERT sur sa grande face : on les distingue au
// premier regard. La façade regarde, à l'écran, la direction MONDE « hors de la maison ».
// Les OUTILS RANGÉS à l'abri (lieu `abri`) sont couchés au sol sous l'avant-toit, dans leur état
// d'usure (OutilNode, patron AtelierNode) — porte fermée, on ne les voit pas DEDANS.
// PERSPECTIVE ④ (D185, Nico) : la vue ne lui en passe PLUS aucun (`OutilsRangesDehors`, WorldView.Abri.cs) :
// ils se voient dans la pièce ; le code reste pour le banc.
// La vue montre, elle ne décide rien : emprise et lieu des outils viennent du moteur.
//
// Les cotes ci-dessous sont LUES par la cuisson (tools/splat/recettes/abri.js, `dimCm`) : les
// changer recuit la pièce. Elles recopient l'emprise du moteur (sim/abri_lieu.py LONG_CM, PROF_CM,
// HAUTEUR_CM) ; l'égout et l'avant-toit sont des placeholders F5.
//
// 📖 Pédagogie Godot : comme AppentisNode, le nœud ne fait que POSER des pièces précuites dans un
// lot de triangles (Passes) ; le choix du LACET (PiecesSol.Lacet) projette la direction MONDE de la
// façade à l'écran, donc la même pièce tourne avec la vue D35. Repli sans splats : des aplats.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class AbriNode : Node2D
	{
		internal const float LongCm = 300f;
		internal const float ProfCm = 150f;
		internal const float HautCm = 220f;
		internal const float EgoutCm = 185f;
		internal const float AttacheCm = 110f;
		internal const float AvantToitCm = 35f;
		private const string R = "abri";
		private static readonly string[] Recettes = { R };
		// Outils couchés sous l'avant-toit (placeholders F5) : à x cm du centre vers la façade (30 cm
		// devant elle), répartis en z sur toute la longueur — devant la porte compris.
		private const float OutilXCm = 105f, OutilZ0Cm = -140f, OutilZ1Cm = 140f;
		private static readonly Color Bois = new("8c7458"), Toit = new("3f4440"), Porte = new("5e6b4a");

		/// <summary>Centre MONDE (cm) de l'emprise : sert au clic.</summary>
		public Vector2 MondeCm;
		/// <summary>Direction MONDE unitaire de la façade (porte), hors de la maison.</summary>
		public Vector2 Sortant = Vector2.Right;
		/// <summary>Façade côté caméra ? Sinon (abri derrière la maison) les outils couchés, dessinés
		/// PAR-DESSUS la pièce, ne sont pas posés (patron AppentisNode.Ouvert).</summary>
		public bool Face = true;
		private readonly List<(string Id, string[] Etat)> _outils = new();
		private string _cle = "";
		private int _signature = int.MinValue;
		private readonly Passes _passes = new();
		private Node2D _ranges;
		private bool _rangesSales = true;

		/// <summary>Outils rangés (id, état). Redessine s'ils changent.</summary>
		public void PoserEtat(IEnumerable<(string Id, string[] Etat)> outils)
		{
			var l = new List<(string, string[])>(outils);
			string cle = string.Join(";", l.ConvertAll(o => o.Item1 + ":" + string.Join(",", o.Item2)));
			if (cle == _cle) return;
			_cle = cle;
			_outils.Clear();
			_outils.AddRange(l);
			_rangesSales = true;
		}

		/// <summary>Lu par le banc : nombre d'outils couchés devant l'abri.</summary>
		public int OutilsPoses => _ranges?.GetChildCount() ?? 0;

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
			Vector2 le = new(-Sortant.Y, Sortant.X);   // le long du pignon (sens du Z de la sculpture)
			Vector2 d = Sortant * x + le * z;
			return WorldView.WorldToScreenOffset(d.X, d.Y) - new Vector2(0f, hCm * WorldView.PxPerCmZ);
		}

		public override void _Draw()
		{
			var j = StructuresSplats.Jeu("abri", Recettes);
			if (!StructuresSplats.Complet(j, Recettes)) { Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			int lacet = PiecesSol.Lacet(j, R, Mathf.Atan2(Sortant.Y, Sortant.X));
			var couches = j.Recettes[R].Couches;
			for (int c = 0; c < couches.Length; c++)
				PiecesSol.Poser(lot, j, new PiecesSol.Cle(R, 100, c, lacet, 0), Local(0f, 0f, AttacheCm),
					StructuresSplats.Code(Teinte(couches[c])));
			_passes.Dessiner(this);
		}

		private static Color Teinte(string couche) => couche switch { "toit" => Toit, "porte" => Porte, _ => Bois };

		/// <summary>Le nœud de l'outil couché sous la souris (canvas du monde), ou null — le clic le
		/// PREND (D5, patron AppentisNode.NoeudOutilSous).</summary>
		public OutilNode NoeudOutilSous(Vector2 canvas, float rayonPx)
		{
			if (!Face || _ranges == null) return null;
			OutilNode vise = null;
			foreach (var n in _ranges.GetChildren())
				if (n is OutilNode o && !o.IsQueuedForDeletion())
				{
					float d = canvas.DistanceTo(Position + o.Position + o.CentreClic);
					if (d < rayonPx) { rayonPx = d; vise = o; }
				}
			return vise;
		}

		// Les outils rangés à l'abri, couchés sous l'avant-toit (patron AtelierNode.Ranger) ; enfants
		// triés du fond de l'écran vers l'avant. Rien quand la façade tourne le dos à la caméra.
		private void Ranger()
		{
			if (_ranges == null) return;
			_rangesSales = false;
			foreach (var n in _ranges.GetChildren()) n.QueueFree();
			if (!Face) return;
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

		// Repli sans splats : la façade pleine, sa porte, et le pan d'aplats.
		private void DessinerRepli()
		{
			float p = ProfCm / 2f, l = LongCm / 2f;
			DrawColoredPolygon(new[] { Local(p, -l, 0f), Local(p, l, 0f), Local(p, l, EgoutCm), Local(p, -l, EgoutCm) }, Bois);
			DrawColoredPolygon(new[] { Local(p, -35f, 0f), Local(p, 35f, 0f), Local(p, 35f, 170f), Local(p, -35f, 170f) }, Porte);
			DrawColoredPolygon(new[] { Local(-p, -l, HautCm), Local(-p, l, HautCm),
				Local(p + AvantToitCm, l, EgoutCm - 8f), Local(p + AvantToitCm, -l, EgoutCm - 8f) }, Toit);
		}
	}
}
