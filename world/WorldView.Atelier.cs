// SYMBIOSE — WorldView.Atelier.cs (partial de WorldView, sprint ATELIER BÂTI ③, D153 §4)
// L'ATELIER posé au jardin, lu au pont (`player.atelier`, tools/simserver/atelier_pont.py) :
//  • le nœud AtelierNode (chantier qui monte, bâtiment fini),
//    reposé à chaque snapshot (et après RebuildWorld : rotation D35, `_objects` recréé) ;
//  • les OMBRES REÇUES (D156) une fois bâti : le bâtiment vu comme une boîte (dessus à la hauteur
//    des murs + face sud) — approximation : le toit, plus haut, n'est pas un récepteur à part ;
//  • le CLIC sur le bâtiment, que le survol surligne : BÂTI → la PIÈCE de l'atelier (INTÉRIEUR ATELIER ④, D185,
//    world/PlacesAtelier.cs) ; en chantier → la page en texte de l'onglet Atelier (démonter s'y trouve).
// Les outils rangés ici ne sont plus dessinés couchés sous l'avant-toit (Nico, F5 du 2026-12-21, même règle que
// l'abri : `OutilsRangesDehors`, WorldView.Abri.cs) : ils se voient et se prennent dans la pièce. Code gardé.
// Lecture TOLÉRANTE : clé absente (smoke, bancs, vieux pont) → rien.
//
// 📖 Pédagogie : la vue ne décide ni OÙ ni QUAND (le moteur pose, bâtit au bout de 3 semaines,
// démonte) ; elle choisit seulement quelle pose cuite montrer et dans quel sens la tourner.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private AtelierNode _atelierNode;
		private GDict _atelierBloc;          // dernier `player.atelier` lu (null = clé absente)
		private string _atelierCle = "";      // rect + orientation + état : reconstruire si change

		// Façade : orientation moteur 0-3 = sud|est|nord|ouest → direction MONDE (x est, y sud).
		internal static Vector2 SortantAtelier(int orientation) => (orientation % 4) switch
		{
			0 => Vector2.Down, 1 => Vector2.Right, 2 => Vector2.Up, _ => Vector2.Left,
		};

		/// <summary>Snapshot : `player.atelier` → nœud posé, retiré ou mis à jour.</summary>
		private void AppliquerAtelier(GDict pl)
		{
			_atelierBloc = pl.ContainsKey("atelier") && pl["atelier"].VariantType == Variant.Type.Dictionary
				? pl["atelier"].AsGodotDictionary() : null;
			var b = _atelierBloc;
			if (b == null || !b.ContainsKey("rect") || b["rect"].VariantType != Variant.Type.Dictionary)
			{
				RetirerAtelier();
				return;
			}
			var r = b["rect"].AsGodotDictionary();
			float x0 = (float)r["x0_cm"].AsDouble(), y0 = (float)r["y0_cm"].AsDouble();
			float x1 = (float)r["x1_cm"].AsDouble(), y1 = (float)r["y1_cm"].AsDouble();
			int o = b["orientation"].AsInt32();
			string etat = b["etat"].AsString();
			string pose = AtelierNode.PoseDe(etat, b.ContainsKey("semaines") ? b["semaines"].AsInt32() : 0);
			string cle = $"{x0},{y0},{x1},{y1},{o},{pose}";
			bool vivant = IsInstanceValid(_atelierNode) && _atelierNode.GetParent() == _objects;
			if (!vivant || cle != _atelierCle)
			{
				RetirerAtelier();
				_atelierCle = cle;
				var c = new Vector2((x0 + x1) / 2f, (y0 + y1) / 2f);
				_atelierNode = new AtelierNode
				{
					Name = "Atelier", MondeCm = c, Sortant = SortantAtelier(o),
					Position = WorldToScreen(c.X, c.Y), ZIndex = ZObjet(c.X, c.Y),
				};
				_objects.AddChild(_atelierNode);
				if (pose == "bati")
					OmbresRecues.Poser(_atelierNode, _plantNodes.Values, c, (x1 - x0) / 2f, (y1 - y0) / 2f, 0f, AtelierNode.MurCm);
			}
			_atelierNode.PoserEtat(pose, OutilsAtelier());
		}

		private void RetirerAtelier()
		{
			if (IsInstanceValid(_atelierNode)) _atelierNode.QueueFree();
			_atelierNode = null;
			_atelierCle = "";
		}

		// Les outils au lieu `atelier` (rangés à l'abri de l'Atelier bâti), ordre des ids.
		private List<(string Id, string[] Etat)> OutilsAtelier()
		{
			var l = new List<(string Id, string[] Etat)>();
			if (!OutilsRangesDehors) return l;
			foreach (var o in _outils.Values)
				if (o.Lieu == "atelier") l.Add((o.Id, o.Etat));
			l.Sort((a, b) => string.CompareOrdinal(a.Id, b.Id));
			return l;
		}

		/// <summary>L'Atelier est-il fini (moteur) ? Alors il a une pièce ; sinon, la page en texte.</summary>
		private bool AtelierBati => _atelierBloc != null && _atelierBloc.ContainsKey("etat") && _atelierBloc["etat"].AsString() == "bati";

		/// <summary>Clic gauche sur le bâtiment (ou le chantier) : la pièce, ou la page Atelier du hub.</summary>
		private bool ClicSurAtelier(Vector2 canvas)
		{
			if (AtelierSous(canvas) == null) return false;
			OuvrirConsultation("Atelier");
			return true;
		}

		/// <summary>Le bâtiment (ou le chantier) sous la souris → sa zone de clic, que le survol surligne ; null sinon.</summary>
		private ObjetVise? AtelierSous(Vector2 canvas)
		{
			if (!IsInstanceValid(_atelierNode) || _atelierNode.GetParent() != _objects) return null;
			Vector2 milieu = _atelierNode.Position - new Vector2(0f, AtelierNode.MurCm / 2f * PxPerCmZ);
			float r = AtelierNode.LongCm / 2f * PxPerCmX;
			return canvas.DistanceTo(milieu) > r ? null : new ObjetVise("atelier", milieu, r * Mathf.Sqrt(5f));
		}
	}
}
