// SYMBIOSE — WorldView.BancX64.cs (partial de WorldView, sprint SOL & MÉTÉO EN SPLATS ⑧)
// Le PALIER ×64, proof of concept DERRIÈRE UN INTERRUPTEUR DE BANC : absent du jeu
// normal, il n'existe que si le jeu est lancé avec la variable d'environnement
// `SYMBIOSE_X64=1` (banc VM : `SYMBIOSE_X64=1 tools/capture_vm.sh -z 64 …`). Sans elle,
// les paliers restent ×0,5 → ×32, à l'identique.
//
// PASSE PIXEL-ART ① (D145 P1) : depuis le plafond de densité, ×64 lit les planches de la
// densité max (×4 depuis STYLISATION ②) agrandies ×16 par la caméra (WorldView.Densite) ; les pièces `splats_x64/` ci-dessous ne
// sont plus demandées (manifestes encore superposés, conservés pour mémoire du POC).
// Ce que ×64 lisait en plus (cuit pour la seule scène du POC, `assets/splats_x64/`) :
// les pièces du chanvre (SplatPlanches, manifestes superposés) et le tapis de terre
// motteuse à P = 50 cm (TapisMateriaux). Tout le reste est servi par le palier le plus
// fin qui existe (×32, grossi 2×) — liste dans le 00_etat du sprint, tronçon ⑧.
//
// VUE NATIVE AGRANDIE (`SYMBIOSE_X64_VUE=LxH:chemin.png`) : à ×64 un chanvre de 3 m
// fait ~7 500 px internes de haut, 14 écrans. Plutôt qu'une mosaïque de captures (avec
// le HUD par-dessus), le SubViewport du monde est agrandi à L×H px internes — il cadre
// alors toute la plante — et son image est écrite à chaque rendu (la dernière gagne).
// 1 px de l'image = 1 texel cuit : c'est le « pixel natif » du palier, sans l'agrandissement
// ×2 de l'écran. Le culling suit (VisibleCanvasRect lit la taille du SubViewport).
//
// 📖 Pédagogie (embarqué) : un mode de test câblé par une broche d'option lue au reset —
// le firmware de série ne le voit jamais, la carte de banc l'active sans recompiler.
//
// Vue pure, déterministe à état de caméra égal : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		/// <summary>Interrupteur de banc : `SYMBIOSE_X64=1` ajoute le palier ×64.</summary>
		internal static readonly bool PalierX64 = System.Environment.GetEnvironmentVariable("SYMBIOSE_X64") == "1";

		// Paliers de zoom : ceux du jeu, + ×64 au banc. Méthode (et non champ lu) : l'ordre
		// d'initialisation des statiques entre fichiers d'une classe partielle n'est pas garanti.
		private static float[] PaliersZoom() =>
			System.Environment.GetEnvironmentVariable("SYMBIOSE_X64") == "1"
				? new[] { 0.5f, 1f, 2f, 4f, 8f, 16f, 32f, 64f }
				: new[] { 0.5f, 1f, 2f, 4f, 8f, 16f, 32f };

		private static readonly string VueX64 = System.Environment.GetEnvironmentVariable("SYMBIOSE_X64_VUE");
		private string _vueX64Chemin;
		private int _vueX64Images;

		// Appelé dans _Ready, après la mise à taille du conteneur : SubViewport agrandi,
		// écriture de son image à chaque fin de rendu.
		private void PreparerVueX64(SubViewportContainer container)
		{
			if (string.IsNullOrEmpty(VueX64) || !CaptureActive) return;
			string[] p = VueX64.Split(':', 2);
			string[] lh = p[0].Split('x');
			if (p.Length < 2 || lh.Length != 2 || !int.TryParse(lh[0], out int l) || !int.TryParse(lh[1], out int h))
			{
				GD.PushWarning($"[X64] SYMBIOSE_X64_VUE illisible : « {VueX64} » (attendu LxH:chemin.png).");
				return;
			}
			container.Stretch = false;
			_worldVp.Size = new Vector2I(l, h);
			_vueX64Chemin = p[1];
			RenderingServer.FramePostDraw += EcrireVueX64;
			GD.Print($"[X64] vue native {l}×{h} px internes → {_vueX64Chemin}");
		}

		private void EcrireVueX64()
		{
			if (!IsInstanceValid(this)) { RenderingServer.FramePostDraw -= EcrireVueX64; return; }
			if (++_vueX64Images < 3) return;   // amorçage : monde et premières cuissons
			_worldVp.GetTexture().GetImage().SavePng(_vueX64Chemin);
			const double Mo = 1048576.0;
			GD.Print($"[X64] image {_vueX64Images} écrite · précuisson {BudgetCuisson.Courant / Mo:F1} Mo "
				+ $"(pages {AtlasPages.TotalBytes / Mo:F1} · planches {SplatPlanches.OctetsCharges / Mo:F1} · "
				+ $"tapis {TapisMateriaux.Octets / Mo:F1} · sol {PiecesSol.Octets / Mo:F1} · lisière {DecorLayer.OctetsHauts / Mo:F1}) · "
				+ $"draw {Performance.GetMonitor(Performance.Monitor.RenderTotalDrawCallsInFrame):F0}");
		}
	}
}
