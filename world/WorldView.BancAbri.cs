// SYMBIOSE — WorldView.BancAbri.cs (partial de WorldView, sprint ABRI DE JARDIN ②, D185)
// BANC VM de l'ABRI DE JARDIN (les « yeux » de l'agent avant le F5, pas un livrable joueur), à
// chaque orientation de vue D35, juste après le banc de l'appentis (WorldView.BancAppentis.cs) :
//  • la maison ENTIÈRE à ×2 avec ses deux annexes, appentis d'un pignon, abri de l'autre —
//    `abri_o{vue}_maison_x2.png` (maison opaque : on juge le corps rogné des deux côtés) ;
//  • l'abri seul à ×4, sans outil puis avec TOUS les outils usés couchés sous l'avant-toit, et à ×8
//    avec les outils — `abri_o{vue}_vide_x4.png`, `abri_o{vue}_outils_x4.png`, `abri_o{vue}_x8.png`.
//    Abri DERRIÈRE la maison : maison transparente (touche H) le temps de ces clichés, aucun outil
//    posé (règle de AbriNode.Face) ; plantes masquées (elles cachaient le pied de la façade).
// Lancé par LancerBancOutils (`tools/capture_vm.sh -b full -X DIR`). L'état est forcé côté vue
// (PoserEtat) : le moteur n'est pas touché.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task BancAbri(int o)
		{
			if (!IsInstanceValid(_abri)) { GD.Print("[BancOutils] pas d'abri (monde sans abri ?)"); return; }
			bool ghost = _houseGhost;
			_houseGhost = false;
			ApplyHouseGhost();
			Vector2 centre = WorldToScreen((_hx0 + _hx1) / 2f, (_hy0 + _hy1) / 2f) - new Vector2(0f, _hWallCm * PxPerCmZ / 2f);
			await Cliche(System.Array.IndexOf(ZoomSteps, 2f), centre, $"abri_o{o}_maison_x2.png");

			var uses = new List<(string Id, string[] Etat)>();
			foreach (string id in OutilNode.Outils) uses.Add((id, EtatsUses[uses.Count % EtatsUses.Length]));
			bool derriere = !_abri.Face;
			_houseGhost = derriere;
			ApplyHouseGhost();
			foreach (var pn in _plantNodes.Values) pn.Visible = false;
			Vector2 milieu = _abri.Position - new Vector2(0f, 60f * PxPerCmZ);
			_abri.PoserEtat(new List<(string Id, string[] Etat)>());
			await Cliche(System.Array.IndexOf(ZoomSteps, 4f), milieu, $"abri_o{o}_vide_x4.png");
			_abri.PoserEtat(uses);
			await Cliche(System.Array.IndexOf(ZoomSteps, 4f), milieu, $"abri_o{o}_outils_x4.png");
			await Cliche(System.Array.IndexOf(ZoomSteps, 8f), milieu, $"abri_o{o}_x8.png");
			var clic = AbriJardinSous(milieu, true);
			GD.Print($"[BancOutils] vue {o} abri : {(derriere ? "derrière" : "devant")} la maison, "
				+ $"{_abri.OutilsPoses} outils couchés ; clic au milieu → {clic?.Cle ?? "rien"}.");
			_abri.PoserEtat(OutilsAbri());
			foreach (var pn in _plantNodes.Values) pn.Visible = true;
			_houseGhost = ghost;
			ApplyHouseGhost();
		}
	}
}
