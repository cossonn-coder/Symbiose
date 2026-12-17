// SYMBIOSE — WorldView.BancAppentis.cs (partial de WorldView, sprint APPENTIS VISIBLE ②, FINITIONS ②)
// BANC VM de l'APPENTIS (les « yeux » de l'agent avant le F5, pas un livrable joueur) : à chaque
// orientation de vue D35 :
//  • la MAISON entière (non transparente) à ×1, ×2 et ×4, centrée sur le corps : le triangle du PIGNON
//    sur le corps raccourci (FINITIONS ②, D8) — `maison_o{vue}_x{1|2|4}.png` ;
//  • l'abri au pignon avec son tas VIDE → MAIGRE → MOYEN → GROS à ×4 et TOUS les outils couchés
//    dessous, d'abord NEUFS puis USÉS (émoussé, rouillé, manche cassé, sans manche) ; puis le tas
//    gros à ×8, outils usés — `appentis_o{vue}_{tas}_x4.png`, `appentis_o{vue}_neufs_x4.png`,
//    `appentis_o{vue}_gros_x8.png`. Quand l'abri est DERRIÈRE la maison (ZIndex −1), la maison est
//    rendue transparente le temps de ces clichés (touche H) — rien n'est posé sous l'abri (règle) ;
//    les plantes sont masquées le temps de ces clichés (elles cachaient le sol de l'abri) ;
//  • en vue 0 seulement, un GESTE D'AUTOMATE (GesteMonde, `tailler`) posé au même point et pris à
//    ×4, ×8, ×16 : il doit garder la même taille écran (D9) — `geste_auto_x{4|8|16}.png`.
// Dossier de `--capture-outils` (lancé par LancerBancOutils, `tools/capture_vm.sh -b full -X DIR`).
// L'état est forcé côté vue (PoserEtat) : le moteur n'est pas touché.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string[] TasBanc = { "vide", "maigre", "moyen", "gros" };
		private static readonly string[][] EtatsUses =
			{ new[] { "emousse" }, new[] { "rouille" }, new[] { "manche_casse" }, new[] { "emousse", "rouille" }, new[] { "sans_manche" } };
		private static readonly Vector2 BancGesteCm = new(750f, 1500f);   // tuile S, devant la maison

		private async Task BancAppentis(int o)
		{
			if (!IsInstanceValid(_appentis)) { GD.Print("[BancOutils] pas d'appentis (monde sans appentis ?)"); return; }
			Vector2 faite = WorldToScreen((_hx0 + _hx1) / 2f, (_hy0 + _hy1) / 2f) - new Vector2(0f, _hWallCm * PxPerCmZ);
			bool ghost = _houseGhost;
			_houseGhost = false;
			ApplyHouseGhost();
			foreach (float z in new[] { 1f, 2f, 4f })
				await Cliche(System.Array.IndexOf(ZoomSteps, z), faite, $"maison_o{o}_x{z}.png");

			var neufs = new List<(string Id, string[] Etat)>();
			var uses = new List<(string Id, string[] Etat)>();
			foreach (string id in OutilNode.Outils)
			{
				neufs.Add((id, new[] { "neuf" }));
				uses.Add((id, EtatsUses[uses.Count % EtatsUses.Length]));
			}
			bool derriere = _appentis.ZIndex != 0;
			_houseGhost = derriere;
			ApplyHouseGhost();
			Vector2 milieu = _appentis.Position - new Vector2(0f, 40f * PxPerCmZ);   // le sol sous l'abri
			foreach (var pn in _plantNodes.Values) pn.Visible = false;   // les plantes devant cachaient le sol
			_appentis.PoserEtat("vide", neufs);
			await Cliche(System.Array.IndexOf(ZoomSteps, 4f), milieu, $"appentis_o{o}_neufs_x4.png");
			foreach (string tas in TasBanc)
			{
				_appentis.PoserEtat(tas, uses);
				await Cliche(System.Array.IndexOf(ZoomSteps, 4f), milieu, $"appentis_o{o}_{tas}_x4.png");
			}
			await Cliche(System.Array.IndexOf(ZoomSteps, 8f), milieu, $"appentis_o{o}_gros_x8.png");
			GD.Print($"[BancOutils] vue {o} appentis : {(derriere ? "derrière" : "devant")} la maison, tas {_appentis.Tas}, "
				+ $"{uses.Count} outils, {(derriere ? "aucun posé" : "couchés")} ; clic au centre → {_appentis.OutilSous(milieu, 1e6f) ?? "rien"}.");
			_appentis.PoserEtat(_appentisTas, OutilsRanges());
			foreach (var pn in _plantNodes.Values) pn.Visible = true;
			_houseGhost = ghost;
			ApplyHouseGhost();
			if (o == 0) await BancGesteAutomate();
		}

		// Un geste d'automate au même point MONDE, à trois paliers : même taille écran (D9). La suite
		// est allongée (première image répétée) pour durer le temps des trois clichés.
		private async Task BancGesteAutomate()
		{
			Texture2D[] images = AnimationGeste.TexturesMonde("tailler", 1);
			if (images == null || !IconeGeste.PointChaud("tailler", out var chaud)) { GD.Print("[BancOutils] geste « tailler » sans images"); return; }
			var longue = new Texture2D[60];
			for (int i = 0; i < longue.Length; i++) longue[i] = images[0];
			Vector2 p = WorldToScreen(BancGesteCm.X, BancGesteCm.Y);
			var g = new GesteMonde { Name = "geste_banc", Position = p, ZIndex = ZObjet(BancGesteCm.X, BancGesteCm.Y) };
			g.Init(longue, new Vector2(chaud.X + 0.5f, chaud.Y + 0.5f), 0);
			_objects.AddChild(g);
			foreach (float z in new[] { 4f, 8f, 16f })
			{
				await Cliche(System.Array.IndexOf(ZoomSteps, z), p, $"geste_auto_x{z}.png");
				GD.Print($"[BancOutils] geste automate ×{z} : échelle {g.Scale.X:F4}, texture {g.Texture?.GetWidth()} px "
					+ $"→ {g.Texture?.GetWidth() * g.Scale.X * z:F1} px internes.");
			}
			if (IsInstanceValid(g)) g.QueueFree();
		}
	}
}
