// SYMBIOSE — WorldView.BancOutils.cs (partial de WorldView, sprint OUTILS INCARNÉS ⑦)
// BANC VM des OUTILS INCARNÉS : les « yeux » de l'agent avant le F5, pas un livrable joueur.
//  • une GRILLE d'outils posés au sol (OutilNode temporaires, hors moteur) : une rangée par
//    outil, une colonne par état lisible (neuf, émoussé, rouillé, manche cassé, sans manche),
//    vue en entier à ×4 et en partie à ×8 ;
//  • la BOÎTE AUX LETTRES drapeau bas puis levé avec deux colis, et le chemin dans la lisière ;
//  • aux 4 orientations de vue D35. Une image par cadrage dans le dossier donné :
//    `outils_o{vue}_x{palier}.png`, `boite_o{vue}_{bas|leve}.png` ;
//  • en tête, l'INVENTAIRE visible (inventaire ②) : `inventaire_*.png`, `pose_sol_x4.png` ;
//  • l'APPENTIS au pignon, tas vide → gros, outils pendus (appentis visible ②) : `appentis_*.png` ;
//  • l'ABRI DE JARDIN au pignon opposé (abri de jardin ②, D185) : `abri_*.png`.
// Inactif sans `--capture-outils=DIR` (`tools/capture_vm.sh -b full -X DIR`). Sans Movie
// Maker : temps réel, le jeu quitte seul. Les états de la boîte sont forcés côté vue
// (PoserEtat) : le moteur n'est pas touché.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureOutils = ArgCapture("outils");
		private static readonly string[][] EtatsBanc =
			{ new[] { "neuf" }, new[] { "emousse" }, new[] { "rouille" }, new[] { "manche_casse" }, new[] { "sans_manche" } };
		private const float BancColCm = 120f, BancRangCm = 45f;
		private static readonly Vector2 BancOrigineCm = new(650f, 1470f);   // tuile S, devant la maison

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancOutils()
		{
			if (CaptureOutils == null || _camera == null || _bridge == null) return;
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			GD.Print("[BancOutils] DEBUT");
			await BancInventaire();   // inventaire visible (WorldView.BancInventaire.cs, inventaire ②)
			for (int o = 0; o < 4; o++)
			{
				if (o > 0)
				{
					RotateView(+1);
					await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
				}
				var grille = PoserGrilleBanc();
				Vector2 centre = WorldToScreen(BancOrigineCm.X + 2f * BancColCm, BancOrigineCm.Y + 4f * BancRangCm);
				await Cliche(System.Array.IndexOf(ZoomSteps, 4f), centre, $"outils_o{o}_x4.png");
				Vector2 coin = WorldToScreen(BancOrigineCm.X + 1f * BancColCm, BancOrigineCm.Y + 1.5f * BancRangCm);
				await Cliche(System.Array.IndexOf(ZoomSteps, 8f), coin, $"outils_o{o}_x8.png");
				foreach (var n in grille) n.QueueFree();
				if (!IsInstanceValid(_boite)) { GD.Print("[BancOutils] pas de boîte (monde sans outils incarnés ?)"); continue; }
				foreach (bool leve in new[] { false, true })
				{
					_boite.PoserEtat(leve, leve ? 2 : 0);
					await Cliche(System.Array.IndexOf(ZoomSteps, 4f), _boite.Position + new Vector2(0f, -60f * PxPerCmZ),
						$"boite_o{o}_{(leve ? "leve" : "bas")}.png");
					GD.Print($"[BancOutils] vue {o} boîte : drapeau {(_boite.DrapeauLeve ? "levé" : "bas")}.");
				}
				_boite.PoserEtat(_boiteDrapeau, _boiteColis);
				await BancAppentis(o);   // APPENTIS VISIBLE ② (WorldView.BancAppentis.cs)
				await BancAbri(o);       // ABRI DE JARDIN ② (WorldView.BancAbri.cs)
			}
			GD.Print($"[BancOutils] FIN → {CaptureOutils}");
			GetTree().Quit();
		}

		// La grille temporaire : rangée = outil, colonne = état.
		private List<OutilNode> PoserGrilleBanc()
		{
			var l = new List<OutilNode>();
			for (int r = 0; r < OutilNode.Outils.Length; r++)
				for (int c = 0; c < EtatsBanc.Length; c++)
				{
					var p = BancOrigineCm + new Vector2(c * BancColCm, r * BancRangCm);
					var n = new OutilNode { Outil = OutilNode.Outils[r], MondeCm = p, Position = WorldToScreen(p.X, p.Y), ZIndex = ZObjet(p.X, p.Y) };
					n.PoserEtat(EtatsBanc[c]);
					_objects.AddChild(n);
					l.Add(n);
				}
			return l;
		}

		// Caméra au palier `idx` sur `pos`, une seconde de rendu, image du SubViewport du monde.
		private async System.Threading.Tasks.Task Cliche(int idx, Vector2 pos, string nom)
		{
			PoserCamera(idx, pos);
			await ToSignal(GetTree().CreateTimer(1.5), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = _worldVp.GetTexture().GetImage();
			GD.Print($"[BancOutils] {nom} ({img.SavePng(CaptureOutils.PathJoin(nom))})");
		}
	}
}
