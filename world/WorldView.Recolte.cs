// SYMBIOSE — WorldView.Recolte.cs (partial de WorldView, GESTES LISIBLES ④, puis RÉCOLTE GARDÉE ⑥, D137 §3.1)
// LA DÉSIGNATION de `recolter` et de `manger` : on prend CE QU'ON CLIQUE, le fruit ou le brin dessiné. La vue
// dit lequel ; le moteur juge (mûr, trop jeune, déjà pris, bras fatigué) et répond en mots.
//
// `recolter`, dans cet ordre :
//  1. un fruit est dessiné sous le clic → on envoie CE fruit (`target.fruit`), mûr de préférence entre deux
//     plantes ; vert, c'est le moteur qui dit « pas encore mûr » ;
//  2. le clic tombe sur une plante qui porte un fruit mûr, mais à côté (tronc, feuille) → rien n'est envoyé, on dit
//     de viser le fruit : seule réponse écrite ici, car elle parle de la visée et non de la plante ;
//  3. plante à brins (basilic, thym…) → on envoie la place du brin le plus proche (`target.brin`,
//     visuals/PlantRenderer.Brins.cs) ;
//  4. le reste (carotte, blé, trèfle à quatre feuilles, plante sans rien) → la plante seule ; le moteur répond.
//
// 📖 Pédagogie : le fruit visé est retenu sous un nom stable (`FruitVise`), pas par son index. Un clic mis en file
// pendant qu'un autre part trouverait sinon un index décalé d'un cran ; LaunchAction le retraduit au départ.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private Dictionary<string, PlantRenderer> _noeudsAvantRotation;   // le temps de RebuildWorld (Camera.cs)
		private PlantRenderer.FruitVise? _fruitVise, _fruitEnVol;   // dernier clic ; celui de l'action partie

		/// <summary>Résout la cible de `recolter` (cf. en-tête). False = visée à reprendre, déjà dit au HUD.</summary>
		private bool CibleRecolte(Vector2 canvasPos, out PlantRenderer node, out GDict target)
		{
			target = null;
			_fruitVise = null;
			PlantRenderer porteur = FruitSous(canvasPos, murs: true) ?? FruitSous(canvasPos, murs: false);
			node = porteur ?? BrinDessineSous(canvasPos) ?? FindPlant(canvasPos, PickRadiusCm) ?? FindPortSous(canvasPos);
			string dire = node == null ? "récolter : aucune plante à portée du clic"
				: porteur == null && node.AFruitMur ? "récolter : visez un fruit mûr, pas la plante" : null;
			if (dire != null)
			{
				_lastActionMsg = dire;
				UpdateActionHud(); FlashActionLabel();
				return false;
			}
			target = new GDict
			{
				["tile"] = node.GetMeta("tile"),
				["x_cm"] = node.GetMeta("lx"),
				["y_cm"] = node.GetMeta("ly"),
			};
			if (porteur != null) ViserFruit(node, canvasPos, target);
			else ViserBrin(node, canvasPos, target);
			return true;
		}

		/// <summary>Le fruit le plus proche du clic, dans la cible (`manger` et `recolter`). False sans fruit.</summary>
		private bool ViserFruit(PlantRenderer node, Vector2 canvasPos, GDict target)
		{
			_fruitVise = node.ViserFruit(canvasPos);
			if (_fruitVise is not { } v) return false;
			target["fruit"] = node.IndexDe(v);
			return true;
		}

		/// <summary>Plante dont un brin est dessiné sous le clic, la plus proche, ou null.</summary>
		private PlantRenderer BrinDessineSous(Vector2 canvasPos)
		{
			PlantRenderer best = null;
			float bestD = float.PositiveInfinity;
			foreach (var node in _plantNodes.Values)
			{
				float d = node.DistanceBrin(canvasPos);
				if (d < bestD) { bestD = d; best = node; }
			}
			return best;
		}

		private static void ViserBrin(PlantRenderer node, Vector2 canvasPos, GDict target)
		{
			int place = node.BrinSous(canvasPos);
			if (place >= 0) target["brin"] = place;
		}

		// Places de brin par espèce : constantes du pont, lues une fois.
		private static void LirePlacesDeBrin(GDict snap)
		{
			if (PlantRenderer.PlacesDeBrin.Count > 0 || !snap.ContainsKey("player")) return;
			var pl = snap["player"].AsGodotDictionary();
			if (!pl.ContainsKey("places_de_brin")) return;
			foreach (var kv in pl["places_de_brin"].AsGodotDictionary()) PlantRenderer.PlacesDeBrin[kv.Key.AsString()] = kv.Value.AsInt32();
		}

		// Au départ de l'action : l'index a pu changer pendant l'attente du pipe.
		private void RetraduireFruit(string verb, GDict target, PlantRenderer node)
		{
			_fruitEnVol = null;
			if (verb is not ("recolter" or "manger") || target == null || !target.ContainsKey("fruit")) return;
			if (_fruitVise is not { } v || node == null || !IsInstanceValid(node)) return;
			_fruitEnVol = v;
			int i = node.IndexDe(v);
			if (i >= 0) target["fruit"] = i;
		}

		// Réponse du moteur : pris, le fruit cliqué quitte le dessin (avant d'appliquer le snapshot).
		private void ApresCueillette(bool applied, PlantRenderer node)
		{
			if (applied && _fruitEnVol is { } v && node != null && IsInstanceValid(node)) node.OterFruit(v);
			_fruitEnVol = null;
		}

		/// <summary>Plante dont un fruit (mûr si `murs`) est dessiné sous le clic, la plus proche, ou null.
		/// Balayage linéaire des plantes (patron FindFruitPortSous).</summary>
		private PlantRenderer FruitSous(Vector2 canvasMouse, bool murs)
		{
			PlantRenderer best = null;
			float bestD = float.PositiveInfinity;
			foreach (var node in _plantNodes.Values)
			{
				if (node.NombreFruits == 0) continue;
				float d = murs ? node.DistanceFruitMur(canvasMouse) : node.DistanceFruit(canvasMouse);
				if (d < bestD) { bestD = d; best = node; }
			}
			return best;
		}
	}
}
