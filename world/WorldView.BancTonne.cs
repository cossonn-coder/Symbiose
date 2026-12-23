// SYMBIOSE — WorldView.BancTonne.cs (partial de WorldView, sprint TONNE À EAU ②, D153 §7)
// BANC VM de la tonne à eau (`tools/capture_vm.sh -b full --tonne`), les « yeux » de l'agent avant le F5 :
//  1. au VRAI pont : catalogue, colis pris à la boîte, pose armée, remise au Courrier, façade cliquée, menu, refus à vide,
//     l'eau qui monte de semaine en semaine, l'arrosoir rempli « arroser » armé, tonne vidée, couvercle refusé puis construit ;
//  2. blocs FORGÉS : les neuf états et la glace, aux 4 vues × (×2, ×4, ×8), puis aux trois bâtiments.
// Verdicts `[BancTonne]` (ÉCHEC → code de sortie 1), images DOSSIER/tonne_*.png. Le monde du banc est modifié : jamais un
// chemin de jeu. Golden non concerné.

using System.Linq;
using System.Threading.Tasks;
using Godot;
using GArray = Godot.Collections.Array;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureTonne = ArgCapture("tonne");

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancTonne()
		{
			if (CaptureTonne == null || _bridge == null) return;
			try { await DeroulerBancTonne(); }
			catch (System.Exception e) { GD.Print($"[BancTonne] ÉCHEC : {e}"); }
			GD.Print($"[BancTonne] FIN → {CaptureTonne}");
			GetTree().Quit();
		}

		private static void VerdictTonne(string quoi, bool ok, string detail) =>
			GD.Print($"[BancTonne] {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		private async Task DeroulerBancTonne()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			await PipeLibre();
			GD.Print("[BancTonne] DEBUT");
			if (_curseurTemoin == null) PoserTemoinCurseur();
			if (ArgCapture("tonne-forge") == null) await TonneReelle();
			await TonnesForgees();
		}

		// --- 1. Le vrai moteur ------------------------------------------------------------

		private async Task TonneReelle()
		{
			OuvrirConsultation("Magazine");
			await ClicheTonneEcran("tonne_ecran_catalogue.png");
			_consultation.Fermer();
			ReponseOutilDepuisPanneau(_bridge.CommanderObjet("tonne"));
			SemaineTonne();
			VerdictTonne("colis à la boîte", _boiteColis > 0, $"{_boiteColis} colis");
			ClicSurBoite(_boite.Position);
			await Images(3);
			_consultation?.Fermer();
			while (_pendingAction != null) await Images(1);
			await Images(3);
			VerdictTonne("colis pris, pose armée", _poseTonne && _tonnesAPoser == 1, $"« {_lastActionMsg} »");

			await ViserTonne(WorldToScreen(1700f, 1700f), 1f);
			await ClicheTonneEcran("tonne_ecran_murs.png");
			VerdictTonne("clic loin des murs", await CliquerTonne(WorldToScreen(1700f, 1700f), 1f) && _poseTonne && _tonnesAPoser == 1, $"« {_lastActionMsg} »");
			AnnulerPoseTonne();
			OuvrirConsultation("Courrier");
			await ClicheTonneEcran("tonne_ecran_courrier.png");
			ArmerPoseTonne();
			await Images(2);
			VerdictTonne("remise, puis reprise au Courrier", _poseTonne && _consultation == null, $"« {_lastActionMsg} »");

			Vector2 facade = WorldToScreen((_hx0 + _hx1) / 2f, _hy1) - new Vector2(0f, 150f * PxPerCmZ);
			await ViserTonne(facade, 2f);
			await ClicheTonneEcran("tonne_ecran_facade.png");
			await CliquerTonne(facade, 2f);
			bool posee = _tonnes.Count == 1 && !_poseTonne;
			VerdictTonne("façade sud cliquée", posee, $"« {_lastActionMsg} »");
			if (!posee) return;
			var n = _tonnes.Values.First();
			Vector2 corps = n.Pied - new Vector2(0f, 60f * PxPerCmZ);

			await ViserTonne(corps);
			VerdictTonne("survol", ObjetSous(_sourisCanvas)?.Cle == $"tonne:{n.Id}", $"{ObjetSous(_sourisCanvas)?.Cle}");
			await CliquerTonne(corps);
			VerdictTonne("menu mains libres", _menuTonne?.Visible == true && _menuTonne.ItemCount == 4, $"{_menuTonne?.ItemCount} lignes, « {_menuTonne?.GetItemText(0)} »");
			await ClicheTonneEcran("tonne_ecran_menu.png");
			await ChoisirTonne(MenuTonneVider);
			VerdictTonne("vider à vide", _lastActionMsg.Contains("déjà vide"), $"« {_lastActionMsg} »");
			await ChoisirTonne(MenuTonneCouvercle);
			VerdictTonne("couvercle sans Atelier", n.Pose == "vide", $"« {_lastActionMsg} »");

			await CommandeOutilBanc(() => _bridge.SaisirOutil(Arrosoir), "saisir arrosoir");
			SelectGeste(IndexDuVerbe("arroser"));
			await CliquerTonne(corps);
			VerdictTonne("remplir à une tonne vide", _verdictGeste == AnimationGeste.Sorte.Refus, $"« {_lastActionMsg} »");
			// Les moustiques demandent un départ au printemps (`-w 2`) : au défaut, elle se remplit en automne.
			int nuee = 0, depuis = 0;
			for (int s = 0; s < 14 && (_tonnes[n.Id].Pose != "pleine" || depuis < 3); s++)
			{
				string avant = n.Pose;
				SemaineTonne();
				if (MoustiquesPres(n) is int vus && vus > 0 && ++depuis == 3)   // la nuée s'est étoffée
				{
					nuee = vus;
					foreach (Vector2 p in _macroLife.ProiesDeMare.Where(p => p.DistanceTo(ScreenToWorld(n.Pied)) < 150f))
						GD.Print($"[BancTonne] faune de mare en {p}, tonne en {ScreenToWorld(n.Pied)}, moustiques envoyés : {MoustiquesEnvoyes()}");
					await ViserTonne(corps + new Vector2(-50f, 20f), 8f);   // la nuée est au sol, au plot voisin
					await ToSignal(GetTree().CreateTimer(4.0), SceneTreeTimer.SignalName.Timeout);   // fondu d'entrée
					await ClicheTonneEcran("tonne_ecran_moustiques.png");
				}
				if (n.Pose != avant) GD.Print($"[BancTonne] semaine {s + 1} : {avant} → {n.Pose}");
			}
			VerdictTonne("la pluie la remplit", n.Pose is "moitie" or "pleine", n.Pose);
			Vector2 terre = TerrePresDuPuits();
			for (int i = 0; i < 4 && EauLue != "eau_vide"; i++) await ClicEau(terre);
			string bas = EauLue;
			await CliquerTonne(corps);
			VerdictTonne("« arroser » armé : elle remplit", bas != "eau_plein" && EauLue == "eau_plein", $"{bas} → {EauLue}, « {_lastActionMsg} »");
			GD.Print($"[BancTonne] faune de mare peinte près de la tonne ouverte : {nuee} plot(s)");

			DesarmerGeste();
			await ChoisirTonne(MenuTonneVider);
			VerdictTonne("vidée", n.Pose == "vide", $"« {_lastActionMsg} »");
			await CouvercleReel(n);
		}

		private async Task CouvercleReel(TonneNode n)
		{
			await BatirAtelierBanc();
			ReponseOutilDepuisPanneau(_bridge.CommanderObjet("scie"));
			SemaineTonne();
			ReponseOutilDepuisPanneau(_bridge.PrendreColis());
			for (int i = 0; i < 4 && !AppentisLu(JoueurAffiche())["bois_couvercle"].AsBool(); i++)
				await CouperBrin("planches", (e, d, _, masse, _) => e != "Willow" && d >= 2f && masse >= 2f);
			_tonneDuMenu = n.Id;
			await ChoisirTonne(MenuTonneCouvercle);
			VerdictTonne("couvercle construit", n.Pose == "couvercle", $"« {_lastActionMsg} »");
		}

		private int MoustiquesEnvoyes() => _lastSnap["sprites"].AsGodotDictionary().Values.Sum(t =>
			t.AsGodotDictionary() is GDict d && d.ContainsKey("moustique") ? d["moustique"].AsGodotArray().Count : 0);

		private int MoustiquesPres(TonneNode n) =>
			_macroLife.ProiesDeMare.Count(p => p.DistanceTo(ScreenToWorld(n.Pied)) < 150f);

		private void SemaineTonne()
		{
			if (_bridge.StepWeek() is GDict snap) ApplySnapshot(snap, fade: false);
		}

		private async Task ChoisirTonne(int choix)
		{
			_menuTonne.Hide();
			ChoixMenuTonne(choix);
			while (_pendingAction != null) await Images(1);
			await Images(2);
		}

		private async Task ViserTonne(Vector2 canvas, float zoom = 4f) => await ViserEau(canvas, zoom);

		private async Task<bool> CliquerTonne(Vector2 canvas, float zoom = 4f)
		{
			_verdictGeste = default;
			await ClicEau(canvas, zoom);
			return true;
		}

		// --- 2. Blocs forgés ----------------------------------------------------------------

		private static GDict TonneForgee(int id, string batiment, string facade, Vector2 p, string niveau, bool couvercle = false, bool saute = false) => new()
		{
			["id"] = id, ["batiment"] = batiment, ["facade"] = facade, ["x_cm"] = p.X, ["y_cm"] = p.Y, ["rayon_cm"] = 25f,
			["niveau"] = niveau, ["couvercle"] = couvercle, ["cerclage"] = saute ? "sauté" : "bon",
		};

		private void PoserForgees(bool gel, params GDict[] posees) =>
			AppliquerTonnes(new GDict { ["tonnes"] = new GDict { ["a_poser"] = 0, ["murs"] = new GArray(), ["posees"] = new GArray(posees.Select(p => (Variant)p)) } },
				new GDict { ["weather"] = new GDict { ["t_air"] = gel ? -3.0 : 12.0 } });

		private async Task TonnesForgees()
		{
			for (int o = 0; o < 4; o++)
			{
				if (o > 0)
				{
					RotateView(+1);
					await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
				}
				foreach (var pn in _plantNodes.Values) pn.Modulate = Colors.Transparent;   // rien devant elles
				string f = VuDeFace(Vector2.Down) ? "sud" : "nord";
				Vector2 M(int i) => new((_hx0 + _hx1) / 2f + (i - 2) * 75f, f == "sud" ? _hy1 + 25f : _hy0 - 25f);
				PoserForgees(false, TonneForgee(1, "maison", f, M(0), "vide"), TonneForgee(2, "maison", f, M(1), "basse"),
					TonneForgee(3, "maison", f, M(2), "à moitié"), TonneForgee(4, "maison", f, M(3), "pleine"), TonneForgee(5, "maison", f, M(4), "pleine", couvercle: true));
				await ClichesTonne($"tonne_o{o}_niveaux", M(2), 2f, 4f, 8f);
				var sautees = new[] { TonneForgee(1, "maison", f, M(0), "vide", saute: true), TonneForgee(2, "maison", f, M(1), "basse", saute: true),
					TonneForgee(3, "maison", f, M(2), "à moitié", saute: true), TonneForgee(4, "maison", f, M(3), "à moitié", couvercle: true, saute: true) };
				PoserForgees(false, sautees);
				await ClichesTonne($"tonne_o{o}_saute", M(2), 4f, 8f);
				if (o == 0)
				{
					PoserForgees(true, TonneForgee(1, "maison", f, M(0), "basse"), TonneForgee(2, "maison", f, M(1), "à moitié"), TonneForgee(3, "maison", f, M(2), "pleine"), sautees[2], sautees[3]);
					await ClichesTonne("tonne_o0_glace", M(2), 4f, 8f);
				}
				await TonnesAuxMurs(o);
			}
		}

		// Appentis et Atelier (s'il est bâti) : la tonne à l'angle, de face ou de dos selon la vue.
		private async Task TonnesAuxMurs(int o)
		{
			foreach (var (nom, centre, sortant, prof, large) in new[] {
				("appentis", IsInstanceValid(_appentis) ? _appentis.MondeCm : Vector2.Zero, _appentis?.Sortant ?? Vector2.Zero, AppentisNode.ProfCm, AppentisNode.LongCm),
				("atelier", IsInstanceValid(_atelierNode) ? _atelierNode.MondeCm : Vector2.Zero, IsInstanceValid(_atelierNode) ? _atelierNode.Sortant : Vector2.Zero, AtelierNode.ProfCm, AtelierNode.LongCm) })
			{
				if (sortant == Vector2.Zero) continue;
				Vector2 le = new(-sortant.Y, sortant.X), pied = centre + sortant * (prof / 2f + 25f);
				string f = sortant.X > 0.5f ? "est" : sortant.X < -0.5f ? "ouest" : sortant.Y > 0f ? "sud" : "nord";
				PoserForgees(false, TonneForgee(1, nom, f, pied - le * (large / 2f - 25f), "à moitié"), TonneForgee(2, nom, f, pied + le * (large / 2f - 25f), "pleine"));
				await ClichesTonne($"tonne_o{o}_{nom}_{(VuDeFace(sortant) ? "face" : "dos")}", centre, 4f);
			}
		}

		private async Task ClichesTonne(string nom, Vector2 mondeCm, params float[] zooms)
		{
			await Images(3);
			foreach (float z in zooms)
			{
				PoserCamera(System.Array.IndexOf(ZoomSteps, z), WorldToScreen(mondeCm.X, mondeCm.Y) - new Vector2(0f, 60f * PxPerCmZ));
				await ToSignal(GetTree().CreateTimer(1.5), SceneTreeTimer.SignalName.Timeout);
				await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
				_worldVp.GetTexture().GetImage().SavePng(CaptureTonne.PathJoin($"{nom}_x{z}.png"));
			}
		}

		private async Task ClicheTonneEcran(string nom)
		{
			await ToSignal(GetTree().CreateTimer(0.8), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng(CaptureTonne.PathJoin(nom));
		}
	}
}
