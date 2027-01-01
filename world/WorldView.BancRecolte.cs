// SYMBIOSE — WorldView.BancRecolte.cs (partial de WorldView, sprint RÉCOLTE GARDÉE ⑥, D137)
// BANC VM de la CUEILLETTE AU CLIC : `tools/capture_vm.sh -b recolte_gardee -w 0 --recolte tout`. Pour chaque espèce
// demandée, le premier pied trouvé : photo, clic par le chemin du joueur (TryAction) sur UN fruit mûr ou UN brin
// dessiné, réponse du moteur, photo. Verdicts :
//   • fruit : le point cliqué est vide, aucun autre fruit n'a bougé (une poignée en ôte plusieurs) ;
//   • brin : la place cliquée est vide, c'est celle qu'on visait, (la maîtrise peut en faire prendre plusieurs) ; une seule
//     espèce demandée : on cueille tout, et un clic de plus doit recevoir le refus du moteur ;
//   • sinon (carotte, blé) : la plante entière est partie.
// Banc : le monde est modifié, golden non concerné.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureRecolte = ArgCapture("recolte");
		private static readonly string RecolteEspeces = ArgCapture("recolte-especes");
		private static readonly Vector2I CadreRecolte = new(640, 640);

		private async void LancerBancRecolte()
		{
			if (CaptureRecolte == null || _bridge == null) return;
			try { await DeroulerBancRecolte(); }
			catch (System.Exception e) { GD.Print($"[BancRecolte] ÉCHEC : {e}"); }
			GD.Print($"[BancRecolte] FIN → {CaptureRecolte}");
			GetTree().Quit();
		}

		private async Task DeroulerBancRecolte()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			await PipeLibre();
			var vues = new HashSet<string>();
			var demandees = RecolteEspeces == "tout" ? null : new HashSet<string>(RecolteEspeces.Split(','));
			foreach (var node in new List<PlantRenderer>(_plantNodes.Values))
				if (IsInstanceValid(node) && demandees?.Contains(node.Espece) != false && vues.Add(node.Espece))
					await CueillirSur(node);
		}

		private async Task CueillirSur(PlantRenderer node)
		{
			string nom = node.Espece;
			_gesteIndex = System.Array.FindIndex(Gestes, g => g.Item1 == "recolter");
			int vise = node.IndexFruitMur();   // un arbre déborde du cadre : on regarde le fruit qu'on va cueillir
			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f),
				vise >= 0 ? node.PointFruitCanvas(vise) : node.Position - new Vector2(0f, node.HauteurDessineePx * 0.5f));
			await PhotoRecolte(nom, "avant");
			if (node.NombreFruits > 0) await CueillirFruits(node, nom);
			else if (node.SitesBrins > 0) await CueillirBrins(node, nom);
			else
			{
				await CliquerRecolte(node.Position);
				GD.Print($"[BancRecolte] {nom} : pied entier, {(_plantNodes.ContainsValue(node) ? "encore là" : "parti")} — « {_lastActionMsg} »");
			}
			if (IsInstanceValid(node)) await PhotoRecolte(nom, "apres");
		}

		private async Task CueillirFruits(PlantRenderer node, string nom)
		{
			for (int tour = 0; tour < 2; tour++)
			{
				int mur = node.IndexFruitMur();
				if (mur < 0) { GD.Print($"[BancRecolte] {nom} : plus de fruit mûr"); return; }
				var avant = node.PointsFruits();
				Vector2 pt = node.PointFruitCanvas(mur);
				await CliquerRecolte(pt);
				var apres = node.NombreFruits > 0 ? node.PointsFruits() : new List<Vector2>();
				int bouges = apres.FindAll(q => !avant.Exists(p => q.DistanceTo(p) < 0.01f)).Count;   // un point neuf = un fruit qui a sauté
				bool parti = !apres.Exists(q => q.DistanceTo(pt) < 0.01f);
				GD.Print($"[BancRecolte] {nom} : {(parti && bouges == 0 && apres.Count < avant.Count ? "ok" : "ÉCHEC")} — fruit cliqué {(parti ? "parti" : "resté")}, "
					+ $"{avant.Count} → {apres.Count} dessinés, {bouges} déplacés — « {_lastActionMsg} »");
			}
		}

		private async Task CueillirBrins(PlantRenderer node, string nom)
		{
			int i = node.SitesBrins / 2, total = node.SitesBrins;
			Vector2 pt = node.PointBrinCanvas(i);
			int place = node.BrinSous(pt);
			await CliquerRecolte(pt);
			bool vide = node.BrinPris(place);
			GD.Print($"[BancRecolte] {nom} : {(vide ? "ok" : "ÉCHEC")} — place {place} visée, {(vide ? "vide" : "encore pleine")}, "
				+ $"{node.NombreBrinsPris} prise(s) par le geste, {total} → {node.SitesBrins} points dessinés — « {_lastActionMsg} »");
			await PhotoRecolte(nom, "un_brin");
			if (RecolteEspeces.Contains(',') || RecolteEspeces == "tout") return;   // tout cueillir monterait la maîtrise : poignées faussées ensuite
			int clics = 1;
			for (; clics < 24 && node.SitesBrins > 0; clics++) await CliquerRecolte(node.PointBrinCanvas(0));
			string dernier = _lastActionMsg;
			await CliquerRecolte(node.Position);
			GD.Print($"[BancRecolte] {nom} : tout pris en {clics} clics, {node.NombreBrinsPris} places vides, {node.SitesBrins} points restants — « {dernier} » puis « {_lastActionMsg} »");
		}

		// Le clic, la réponse, puis la nouvelle image cuite.
		private async Task CliquerRecolte(Vector2 pt)
		{
			_lastActionMsg = "";
			TryAction(pt, false);
			await Images(2);
			for (int k = 0; k < 200 && (_pendingAction != null || _queuedIntent != null); k++) await Images(1);
			await Images(20);
		}

		private async Task PhotoRecolte(string nom, string quand)
		{
			await ToSignal(GetTree().CreateTimer(1.2), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = GetViewport().GetTexture().GetImage();
			var coin = (img.GetSize() - CadreRecolte) / 2;
			img.GetRegion(new Rect2I(coin, CadreRecolte)).SavePng(CaptureRecolte.PathJoin($"recolte_{nom}_{quand}.png"));
		}
	}
}
