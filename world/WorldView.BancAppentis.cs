// SYMBIOSE — WorldView.BancAppentis.cs (partial de WorldView, sprint APPENTIS VISIBLE ②)
// BANC VM de l'APPENTIS (les « yeux » de l'agent avant le F5, pas un livrable joueur) : à chaque
// orientation de vue D35, l'abri au pignon avec son tas VIDE → MAIGRE → MOYEN → GROS à ×4, puis le
// tas gros à ×8 ; les outils qui ont une icône pendus à la sablière (états variés : neuf, émoussé,
// rouillé, manche cassé). Quand l'abri est DERRIÈRE la maison (ZIndex −1), la maison est rendue
// transparente le temps des clichés (touche H) — sinon l'image ne montrerait que le mur.
// Images `appentis_o{vue}_{tas}_x4.png`, `appentis_o{vue}_gros_x8.png` dans le dossier de
// `--capture-outils` (lancé par LancerBancOutils, `tools/capture_vm.sh -b full -X DIR`).
// L'état est forcé côté vue (PoserEtat) : le moteur n'est pas touché.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string[] TasBanc = { "vide", "maigre", "moyen", "gros" };
		private static readonly string[][] EtatsPendus =
			{ new[] { "neuf" }, new[] { "emousse" }, new[] { "rouille" }, new[] { "manche_casse" } };

		private async Task BancAppentis(int o)
		{
			if (!IsInstanceValid(_appentis)) { GD.Print("[BancOutils] pas d'appentis (monde sans appentis ?)"); return; }
			var pendus = new List<(string Id, string[] Etat)>();
			foreach (string id in OutilNode.Outils)
				if (IconeOutil.Existe(id)) pendus.Add((id, EtatsPendus[pendus.Count % EtatsPendus.Length]));
			bool derriere = _appentis.ZIndex != 0;
			bool ghost = _houseGhost;
			_houseGhost = derriere;
			ApplyHouseGhost();
			Vector2 milieu = _appentis.Position - new Vector2(0f, AppentisNode.AttacheCm * PxPerCmZ);
			foreach (string tas in TasBanc)
			{
				_appentis.PoserEtat(tas, pendus);
				await Cliche(System.Array.IndexOf(ZoomSteps, 4f), milieu, $"appentis_o{o}_{tas}_x4.png");
			}
			await Cliche(System.Array.IndexOf(ZoomSteps, 8f), milieu, $"appentis_o{o}_gros_x8.png");
			GD.Print($"[BancOutils] vue {o} appentis : {(derriere ? "derrière" : "devant")} la maison, tas {_appentis.Tas}, {pendus.Count} outils pendus.");
			_appentis.PoserEtat(_appentisTas, OutilsRanges());
			_houseGhost = ghost;
			ApplyHouseGhost();
		}
	}
}
