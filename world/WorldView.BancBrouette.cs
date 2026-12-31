// SYMBIOSE — WorldView.BancBrouette.cs (partial de WorldView, sprint BROUETTE ②, D153 §5)
// BANC VM de la brouette (`tools/capture_vm.sh -b full --brouette`), les « yeux » de l'agent avant le F5 :
//  1. au VRAI pont : Atelier bâti, bois refusé puis coupé au jardin, brouette montée par de vrais clics sur l'établi,
//     prise dans la pièce, menée au jardin par un geste, laissée puis reprise d'un clic ; outils et broyeur pris avec elle ;
//     « broyer » armé sans elle (aucune saisie envoyée), puis refusé au loin ;
//  2. la terre (WorldView.BancTerreBrouette.cs) ;
//  3. blocs FORGÉS : vide, outils, broyeur, brancards cassés, aux 4 vues × (×4, ×8) ; inventaires à l'écran.
// Verdicts `[BancBrouette]` (ÉCHEC → code de sortie 1), images DOSSIER/brouette_*.png. Le monde du banc est modifié :
// jamais un chemin de jeu. Golden non concerné.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureBrouette = ArgCapture("brouette");
		private static readonly Vector2 BancBrouetteCm = new(780f, 1560f);   // tuile S, devant la maison
		private static readonly Vector2 BancBrouetteNordCm = new(1220f, 440f);   // vue 4 : le toit cache la tuile S

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancBrouette()
		{
			if (CaptureBrouette == null || _bridge == null) return;
			try { await DeroulerBancBrouette(); }
			catch (System.Exception e) { GD.Print($"[BancBrouette] ÉCHEC : {e}"); }
			GD.Print($"[BancBrouette] FIN → {CaptureBrouette}");
			GetTree().Quit();
		}

		private static void VerdictBrouette(string quoi, bool ok, string detail) =>
			GD.Print($"[BancBrouette] {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		private async Task DeroulerBancBrouette()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			await PipeLibre();
			GD.Print("[BancBrouette] DEBUT");
			ToutPosseder();
			await BatirAtelierBanc();
			await BrouetteReelle();
			await TerreReelle();
			await TerreForgee();
			await BrouetteForgee();
		}

		// --- 1. Le vrai moteur ------------------------------------------------------------

		private async Task BrouetteReelle()
		{
			SelectGeste(IndexDuVerbe("broyer"));   // broyeur rangé, pas de brouette
			VerdictBrouette("broyer armé sans brouette", _pendingAction == null && _lastActionMsg.Contains("travaille près de lui"), $"« {_lastActionMsg} »");
			await ClicheBrouetteEcran("brouette_ecran_broyer_arme.png");
			DesarmerGeste();

			string refus = await LigneEtabli("Monter une brouette");
			VerdictBrouette("sans bois", refus.Contains("pas assez de bois"), $"« {refus} »");
			await CouperBrin("brancards", (e, d, l, masse, droit) => e != "Willow" && droit && d >= 3.2f && l >= 85f && masse >= 4.5f);
			ReponseOutilDepuisPanneau(_bridge.RangerOutil("scie"));
			string dit = await LigneEtabli("Monter une brouette avec…", "brancards :");
			VerdictBrouette("montée", dit.StartsWith("une brouette") && _outils[Brouette].Lieu == "atelier", $"« {dit} »");
			if (!_outils.ContainsKey(Brouette)) return;

			await ClicObjetPiece("brouette —", "Prendre", "brouette_atelier.png");
			VerdictBrouette("prise dans l'atelier", BrouetteSuit && !_brouetteAuSol && _capaciteOutils >= 12 && _caseBrouette?.Visible == true, $"capacité {_capaciteOutils}");
			await ClicObjetPiece("brouette —", null, "brouette_atelier_silhouette.png");

			foreach (string id in new[] { "arrosoir", "beche" }) ReponseOutilDepuisPanneau(_bridge.SaisirOutil(id));
			await ArroserAuBanc();
			VerdictBrouette("suit le geste", _brouetteAuSol && _outilNodes.ContainsKey(Brouette) && ChargeBrouette() == "outils", $"garée ({_outils[Brouette].MondeCm.X:F0}, {_outils[Brouette].MondeCm.Y:F0})");
			PoserCamera(System.Array.IndexOf(ZoomSteps, 4f), WorldToScreen(BancBrouetteCm.X, BancBrouetteCm.Y));
			await ClicheBrouetteEcran("brouette_ecran_outils.png");

			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("broyeur"));
			VerdictBrouette("broyeur poussé", _outils["broyeur"].Lieu == "main" && ChargeBrouette() == "broyeur", $"{OutilsPortes().Count} outils, {_cases.Count} poches");
			await ClicheBrouetteEcran("brouette_ecran_broyeur.png");
			await ClicBrouette();
			VerdictBrouette("chargée, on ne la laisse pas", BrouetteSuit, $"« {_lastActionMsg} »");

			foreach (string id in new[] { "arrosoir", "beche", "broyeur" }) ReponseOutilDepuisPanneau(_bridge.RangerOutil(id));
			Vector2 avant = _outilNodes[Brouette].Position;
			await ClicBrouette();
			bool laissee = _outils[Brouette].Lieu == "jardin";
			VerdictBrouette("laissée d'un clic, sans sauter", laissee && _outilNodes[Brouette].Position.DistanceTo(avant) < 1f, $"« {_lastActionMsg} », {avant} → {_outilNodes[Brouette].Position}");

			var loin = _bridge.Action("broyer", new GDict { ["tile"] = TuileDe(BancBrouetteCm, out Vector2 l), ["x_cm"] = l.X, ["y_cm"] = l.Y }, null);
			var res = loin?["result"].AsGodotDictionary();
			VerdictBrouette("broyer au loin", res != null && MotRefusLourd(res) != null, $"« {(res == null ? "?" : MotRefusLourd(res) ?? res["message"].AsString())} »");
			await ClicBrouette();
			VerdictBrouette("reprise d'un clic", BrouetteSuit, $"« {_lastActionMsg} »");
		}

		// L'établi, de vrais clics ; `suite` = début de la ligne du sous-menu. Rend la phrase du moteur.
		private async Task<string> LigneEtabli(string ligne, string suite = null)
		{
			OuvrirPieceAtelier();
			var p = _piece;
			await Images(3);
			if (p.PointDe("établi") is Vector2 pt) await ClicReel(pt);
			await ClicheBrouetteEcran(suite == null ? "brouette_etabli_sans_bois.png" : "brouette_etabli.png");
			foreach (string t in suite == null ? new[] { ligne } : new[] { ligne, suite })
			{
				var b = p.BoutonsMenu().Find(x => x.Text.StartsWith(t));
				if (b == null) { VerdictBrouette($"ligne « {t} »", false, "absente du menu"); break; }
				await ClicReel(b.GetGlobalRect().GetCenter());
			}
			string dit = p.MessageAffiche;
			p.Fermer();
			await Images(2);
			return dit ?? "";
		}

		private async Task ClicObjetPiece(string bulle, string verbe, string image)
		{
			OuvrirPieceAtelier();
			var p = _piece;
			await Images(3);
			if (p.PointDe(bulle) is not Vector2 pt) { VerdictBrouette(image, false, "rien à viser"); p.Fermer(); await Images(2); return; }
			if (verbe != null) await ClicheBrouetteEcran(image.Replace(".png", "_repos.png"));   // sans le surlignage
			await ClicReel(pt);
			await ClicheBrouetteEcran(image);
			var b = verbe == null ? null : p.BoutonsMenu().Find(x => x.Text == verbe);
			if (b != null) await ClicReel(b.GetGlobalRect().GetCenter());
			if (IsInstanceValid(_piece)) _piece.Fermer();
			await Images(2);
		}

		private async Task ClicBrouette()
		{
			DesarmerGeste();
			var n = _outilNodes[Brouette];
			await Images(3);
			Vector2 c = n.Position + n.Silhouette.GetCenter();
			if (ObjetSous(c)?.Cle != "outil:" + Brouette || !ClicSurOutil(c)) VerdictBrouette("clic", false, "la brouette n'est pas visée");
			while (_pendingAction != null) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
			await Images(3);
		}

		private string TuileDe(Vector2 monde, out Vector2 local)
		{
			FindPlot(monde, out string t, out _, out _);
			local = t == null ? monde : monde - _origins[t];
			return t;
		}

		private async Task ArroserAuBanc()
		{
			string t = TuileDe(BancBrouetteCm, out Vector2 l);
			var r = _bridge.Action("arroser", new GDict { ["tile"] = t, ["r"] = (int)(l.Y / PlotCm), ["c"] = (int)(l.X / PlotCm), ["x_cm"] = l.X, ["y_cm"] = l.Y }, null);
			GD.Print($"[BancBrouette] arroser : « {r?["result"].AsGodotDictionary()["message"]} »");
			ReponseOutilDepuisPanneau(r);
			await Images(3);
		}

		// --- 3. Blocs forgés, 4 vues --------------------------------------------------------

		private async Task BrouetteForgee()
		{
			foreach (var pn in _plantNodes.Values) pn.Modulate = Colors.Transparent;   // rien devant elle
			for (int o = 0; o < 4; o++)
			{
				if (o > 0)
				{
					RotateView(+1);
					await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
					foreach (var pn in _plantNodes.Values) pn.Modulate = Colors.Transparent;
				}
				var (vide, outils) = (new GArray { "neuf" }, new[] { "beche", "secateur" });
				foreach (var (nom, etat, portes) in new[] { ("vide", vide, System.Array.Empty<string>()), ("outils", vide, outils),
					("broyeur", vide, new[] { "broyeur" }), ("cassee", new GArray { "manche_casse" }, System.Array.Empty<string>()) })
				{
					AppliquerOutils(BlocBrouette(etat, portes, o == 3 ? BancBrouetteNordCm : BancBrouetteCm));
					await Images(3);
					var n = _outilNodes[Brouette];
					foreach (float z in new[] { 4f, 8f })
					{
						PoserCamera(System.Array.IndexOf(ZoomSteps, z), n.Position + n.CentreClic);
						await ToSignal(GetTree().CreateTimer(1.0), SceneTreeTimer.SignalName.Timeout);
						await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
						_worldVp.GetTexture().GetImage().SavePng(CaptureBrouette.PathJoin($"brouette_o{o}_{nom}_x{z}.png"));
					}
					if (o == 0) await ClicheBrouetteEcran($"brouette_inventaire_{nom}.png");
				}
			}
		}

		private GDict BlocBrouette(GArray etat, string[] portes, Vector2 lieu)
		{
			bool sert = !etat.Contains("manche_casse");
			var b = Outil(Brouette, "suit", "neuf");
			b["etat"] = etat;
			b["x_cm"] = lieu.X;
			b["y_cm"] = lieu.Y;
			var l = new GArray();
			foreach (string id in portes)
			{
				var o = Outil(id, l.Count == 0 ? "main" : "porte", "neuf");
				o["x_cm"] = o["y_cm"] = default(Variant);
				o["places"] = id == "broyeur" ? 2 : 1;
				l.Add(o);
			}
			l.Add(b);
			return new GDict { ["outils"] = l, ["capacite_outils"] = sert ? 12 : 2 };
		}

		private async Task ClicheBrouetteEcran(string nom)
		{
			await ToSignal(GetTree().CreateTimer(1.0), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng(CaptureBrouette.PathJoin(nom));
		}
	}
}
