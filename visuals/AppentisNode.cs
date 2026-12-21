// SYMBIOSE — AppentisNode.cs (sprint APPENTIS VISIBLE ②, D153 §3 AP1/AP4)
// L'APPENTIS adossé au pignon de la maison, lu au pont : `world.appentis` (emprise MONDE, côté
// est|ouest, sim/appentis_lieu.py) et `player.appentis.tas` (vide|maigre|moyen|gros, en mots).
// Trois choses dessinées, dans cet ordre (le plus loin d'abord) :
//   1. l'abri (`appentis`, cuit en 4 lacets) — face OUVERTE tournée hors de la maison ;
//   2. le TAS DE BOIS (`appentis_tas`, pose = le mot du pont ; rien si `vide`), sous le pan ;
//   3. les OUTILS RANGÉS (lieu `appentis`) COUCHÉS SOUS L'ABRI (FINITIONS INVENTAIRE ②, D1) : de
//      VRAIS outils (OutilNode, pièces cuites dans leur état : émoussé, rouillé, manche cassé…),
//      comme au jardin — axe long ∥ est-ouest monde, donc perpendiculaire au pignon : côte à côte,
//      sur deux rangs (longs au milieu, courts devant la face ouverte), à côté du tas. Les icônes
//      pendues de l'appentis ② (trop grosses au F5) restent dans DessinerOutilsPendus, non appelé.
//      PERSPECTIVE ④ (D185) : en jeu, seule la HACHE y est encore passée (WorldView.Appentis.cs).
// La vue montre, elle ne décide rien : charge du tas et lieu des outils viennent du moteur.
//
// Les cotes ci-dessous sont LUES par la cuisson (tools/splat/recettes/appentis.js, `dimCm`) :
// les changer recuit la pièce à la nouvelle taille. Elles recopient l'emprise du moteur
// (sim/appentis_lieu.py LONG_CM, PROF_CM, HAUTEUR_CM) — la pièce est cuite, pas étirée.
//
// 📖 Pédagogie Godot : un enfant se dessine APRÈS son parent — les outils passent donc par-dessus
// l'abri ; ENTRE eux, l'ordre des enfants fait le tri (du fond de l'écran vers l'avant). Le choix du LACET (PiecesSol.Lacet) projette la direction
// MONDE « hors de la maison » à l'écran : la même pièce tourne avec la vue D35.
//
// Repli sans splats : un pan, trois poteaux et un tas en aplats. Golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class AppentisNode : Node2D
	{
		internal const float LongCm = 300f;
		internal const float ProfCm = 150f;
		internal const float HautCm = 220f;
		internal const float AttacheCm = 110f;
		private const string RAbri = "appentis", RTas = "appentis_tas";
		private static readonly string[] Recettes = { RAbri, RTas };
		// Placeholders F5 : place du tas et des outils dans l'abri (repère local : x vers la face
		// ouverte depuis le centre, z le long du pignon), taille des icônes pendues.
		private const float TasXCm = 30f, TasZCm = -70f, OutilXCm = 62f, OutilZ0Cm = 10f, OutilPasCm = 32f;
		private const float OutilHautCm = 150f, OutilTailleCm = 55f;
		// Outils COUCHÉS (D1, placeholders F5) : rang des longs (≥ 70 cm, centre x = +15 : le manche
		// le plus long dépasse à peine de la face ouverte) et rang des courts devant (x = +60), chacun
		// réparti sur sa plage de z, à côté du tas (TasZCm < 0). Placement MONDE, fixe aux 4 vues :
		// mesuré au banc, le bardage du bout tourné vers la caméra cache le sol au fond (x < 0) dès
		// |z| > ~40 → les têtes au fond des derniers longs peuvent mordre sur lui dans UNE des deux
		// vues ouvertes (à juger au F5).
		private const float RangLongXCm = 15f, RangLongZ0Cm = -35f, RangLongZ1Cm = 125f;
		private const float RangCourtXCm = 60f, RangCourtZ0Cm = -5f, RangCourtZ1Cm = 135f;
		private static readonly HashSet<string> OutilsLongs = new() { "hache", "pioche", "beche", "grelinette" };
		private static readonly Color Bois = new("8a6a48"), Ardoise = new("56606a"), Ecorce = new("6e5038"),
			BoutScie = new("d8b884"), Lien = new("a08a4a");

		/// <summary>Centre MONDE (cm) de l'emprise : sert au clic.</summary>
		public Vector2 MondeCm;
		/// <summary>Direction MONDE unitaire de la face ouverte (hors de la maison).</summary>
		public Vector2 Sortant = Vector2.Right;
		/// <summary>Face ouverte côté caméra ? Sinon (abri derrière la maison) on ne voit que le dos du
		/// pan : tas et outils, dessinés PAR-DESSUS la pièce, ne sont pas posés (H les montrerait sur le toit).</summary>
		public bool Ouvert = true;
		private string _tas = "vide";
		private readonly List<(string Id, string[] Etat)> _outils = new();
		private string _cle = "";
		private int _signature = int.MinValue;
		private readonly Passes _passes = new();
		private Node2D _ranges;          // les OutilNode couchés sous l'abri (D1)
		private bool _rangesSales = true;

		/// <summary>Charge du tas et outils rangés (id, état). Redessine s'ils changent.</summary>
		public void PoserEtat(string tas, IEnumerable<(string Id, string[] Etat)> outils)
		{
			var l = new List<(string, string[])>(outils);
			string cle = tas + "|" + string.Join(";", l.ConvertAll(o => o.Item1 + ":" + string.Join(",", o.Item2)));
			if (cle == _cle) return;
			_cle = cle;
			_tas = tas ?? "vide";
			_outils.Clear();
			_outils.AddRange(l);
			QueueRedraw();
			_rangesSales = true;
		}

		/// <summary>Lu par le banc.</summary>
		public string Tas => _tas;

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

		// Point écran (relatif au nœud) d'un point local (x vers la face ouverte, z le long), à hauteur h.
		private Vector2 Local(float x, float z, float hCm)
		{
			Vector2 le = new(-Sortant.Y, Sortant.X);   // le long du pignon (sens du Z de la sculpture)
			Vector2 d = Sortant * x + le * z;
			return WorldView.WorldToScreenOffset(d.X, d.Y) - new Vector2(0f, hCm * WorldView.PxPerCmZ);
		}

		public override void _Draw()
		{
			var j = StructuresSplats.Jeu("appentis", Recettes);
			if (!StructuresSplats.Complet(j, Recettes)) { Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			int lacet = PiecesSol.Lacet(j, RAbri, Mathf.Atan2(Sortant.Y, Sortant.X));
			Poser(lot, j, RAbri, lacet, 0, Local(0f, 0f, AttacheCm), c => c == "toit" ? Ardoise : Bois);
			if (Ouvert && _tas != "vide" && j.Recettes[RTas].Poses.ContainsKey(_tas))
				Poser(lot, j, RTas, lacet, PiecesSol.Pose(j, RTas, _tas), Local(TasXCm, TasZCm, 0f),
					c => c == "bout" ? BoutScie : c == "lien" ? Lien : Ecorce);
			_passes.Dessiner(this);
		}

		// Toutes les couches d'une pièce à un lacet donné (StructuresSplats.Poser ne sert que le lacet 0).
		private static void Poser(LotTriangles lot, PiecesSol.Jeu j, string r, int lacet, int v, Vector2 centre,
			System.Func<string, Color> teinte)
		{
			var couches = j.Recettes[r].Couches;
			for (int c = 0; c < couches.Length; c++)
				PiecesSol.Poser(lot, j, new PiecesSol.Cle(r, 100, c, lacet, v), centre, StructuresSplats.Code(teinte(couches[c])));
		}

		/// <summary>Outil rangé sous la souris (canvas du monde), ou null — le clic le PREND (D5).</summary>
		public string OutilSous(Vector2 canvas, float rayonPx) => NoeudOutilSous(canvas, rayonPx)?.Outil;

		/// <summary>Le nœud de l'outil rangé sous la souris (RELIQUATS INVENTAIRE ① : la vue le
		/// surligne au survol), ou null. Même zone que le clic : le rayon autour de CentreClic.</summary>
		public OutilNode NoeudOutilSous(Vector2 canvas, float rayonPx)
		{
			if (!Ouvert || _ranges == null) return null;
			OutilNode vise = null;
			foreach (var n in _ranges.GetChildren())
				if (n is OutilNode o && !o.IsQueuedForDeletion())
				{
					float d = canvas.DistanceTo(Position + o.Position + o.CentreClic);
					if (d < rayonPx) { rayonPx = d; vise = o; }
				}
			return vise;
		}

		// Les outils rangés COUCHÉS sous l'abri (D1) : un OutilNode par outil, dans son état, sur
		// deux rangs ; enfants triés du fond de l'écran vers l'avant. Rien quand l'abri tourne le dos.
		private void Ranger()
		{
			if (_ranges == null) return;
			_rangesSales = false;
			foreach (var n in _ranges.GetChildren()) n.QueueFree();
			if (!Ouvert) return;
			var poses = new List<OutilNode>();
			foreach (bool longs in new[] { true, false })
			{
				var rang = _outils.FindAll(o => OutilsLongs.Contains(o.Id) == longs
					&& System.Array.IndexOf(OutilNode.Outils, o.Id) >= 0);
				rang.Sort((a, b) => System.Array.IndexOf(OutilNode.Outils, a.Id).CompareTo(System.Array.IndexOf(OutilNode.Outils, b.Id)));
				float z0 = longs ? RangLongZ0Cm : RangCourtZ0Cm, z1 = longs ? RangLongZ1Cm : RangCourtZ1Cm;
				float pas = (z1 - z0) / Mathf.Max(rang.Count, 1);
				for (int i = 0; i < rang.Count; i++)
				{
					var n = new OutilNode { Name = "Range_" + rang[i].Id, Outil = rang[i].Id, MondeCm = MondeCm,
						Position = Local(longs ? RangLongXCm : RangCourtXCm, z0 + (i + 0.5f) * pas, 0f) };
					n.PoserEtat(rang[i].Etat);
					poses.Add(n);
				}
			}
			poses.Sort((a, b) => a.Position.Y.CompareTo(b.Position.Y));
			foreach (var n in poses) _ranges.AddChild(n);
		}

		// APPENTIS VISIBLE ② (gardé, plus appelé depuis D1) : les outils rangés pendus à la
		// sablière, icône dans son état, la tête en bas — dessinés sur `cible`.
		private void DessinerOutilsPendus(CanvasItem cible)
		{
			if (!Ouvert) return;
			float taille = OutilTailleCm * WorldView.PxPerCmZ;
			float pas = _outils.Count > 1 ? Mathf.Min(OutilPasCm, (LongCm / 2f - OutilZ0Cm - 20f) / (_outils.Count - 1)) : 0f;
			for (int i = 0; i < _outils.Count; i++)
			{
				var tex = IconeOutil.Texture(_outils[i].Id, _outils[i].Etat, 4);
				Vector2 haut = Local(OutilXCm, OutilZ0Cm + i * pas, OutilHautCm);
				if (tex != null)
					cible.DrawTextureRect(tex, new Rect2(haut - new Vector2(taille / 2f, 0f), new Vector2(taille, taille)), false);
				else
					cible.DrawRect(new Rect2(haut - new Vector2(1f, 0f), new Vector2(2f, taille)), Bois);
			}
		}

		private void DessinerRepli()
		{
			float l = LongCm / 2f, p = ProfCm / 2f;
			Vector2[] pan = { Local(-p, -l, HautCm), Local(-p, l, HautCm), Local(p, l, HautCm - 55f), Local(p, -l, HautCm - 55f) };
			foreach (float z in new[] { -l, 0f, l })
				DrawLine(Local(p, z, 0f), Local(p, z, HautCm - 55f), Bois, 2f);
			DrawColoredPolygon(pan, Ardoise);
			if (_tas != "vide")
				DrawCircle(Local(TasXCm, TasZCm, 10f), _tas == "gros" ? 8f : _tas == "moyen" ? 6f : 4f, Ecorce);
		}
	}
}
