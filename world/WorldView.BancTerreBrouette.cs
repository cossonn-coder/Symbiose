// SYMBIOSE — WorldView.BancTerreBrouette.cs (partial de WorldView, PETITS CORRECTIFS ④ d)
// Suite du BANC DE LA BROUETTE (`tools/capture_vm.sh -b full --brouette`), la terre :
//  1. au VRAI pont, de vrais clics : un tas, la brouette (dessinée puis par sa case), une autre tuile ;
//     refus, terre lâchée, brouette laissée pleine ;
//  2. blocs FORGÉS : caisse vide, à moitié, pleine, mélanges, outils et broyeur par-dessus, aux 4 vues ;
//     l'inventaire à treize places et onze outils.
// Verdicts `[BancBrouette]`, images `terre_*.png`.

using System.Linq;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task TerreReelle()
		{
			if (!_outils.ContainsKey(Brouette)) { VerdictBrouette("terre", false, "pas de brouette"); return; }
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));
			SelectGeste(IndexDuVerbe("creuser"));
			// Un trou loin de la brouette : elle vient s'y garer, son tas est à côté.
			string t = TuileDe(BancBrouetteCm, out Vector2 l);
			int r0 = (int)(l.Y / PlotCm), c0 = (int)(l.X / PlotCm);
			ReponseOutilDepuisPanneau(_bridge.Action("creuser", new GDict { ["tile"] = t, ["r"] = r0, ["c"] = c0 }, null));
			await Images(3);
			if (!_lastSnap.ContainsKey("tas_de_terre")) { VerdictBrouette("un tas", false, "aucun"); return; }
			var (tuile, tas) = PremierTas();
			Vector2 ecranTas = PointDessine(_origins[tuile] + new Vector2(tas.C + 0.5f, tas.R + 0.5f) * PlotCm);
			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), ecranTas);
			await Images(3);
			string relief = Json.Stringify(_lastSnap["altitude"]);

			VerdictBrouette("brouette vide, bêche vide : elle ne prend pas le clic", BrouetteDeTerre(CentreBrouette()) == null, $"garée {CentreBrouette()}");
			VerdictBrouette("1er clic, le tas", BrouetteDeTerre(ecranTas) == null, "le tas n'est pas sous la brouette");
			TryAction(ecranTas, false);
			VerdictBrouette("terre en main", _grabbedTas != null && ObjetSous(CentreBrouette())?.Cle == "outil:" + Brouette, $"« {_lastActionMsg} »");
			await SurvolerBrouette();
			VerdictBrouette("le bandeau le dit au survol", _actionLabel.Text.Contains("y mettre la terre"), $"« {_actionLabel.Text} »");
			await ClicheBrouetteEcran("terre_1_survol.png");
			bool pris = ClicSurOutil(CentreBrouette());
			await ReponseBrouette();
			VerdictBrouette("2e clic, dans la brouette", pris && _grabbedTas == null && TerreBrouette != null && Json.Stringify(_lastSnap["altitude"]) != relief, $"« {_lastActionMsg} », libre {TerreBrouette?.Libre}");
			VerdictBrouette("la case le nomme", _caseBrouette.TooltipText.StartsWith("brouette : rien que"), $"« {_caseBrouette.TooltipText} »");
			await SurvolerBrouette();
			VerdictBrouette("bandeau de la caisse", _actionLabel.Text.Contains("en prendre une pelletée"), $"« {_actionLabel.Text} »");
			await ClicheBrouetteEcran("terre_2_chargee.png");

			ClicSurOutil(CentreBrouette());
			VerdictBrouette("pelletée prise dans la caisse", _grabbedTerre && VerbeEnMain() == "porter_terre" && _pendingAction == null, $"« {_lastActionMsg} »");
			LacherObjetEnMain();
			VerdictBrouette("lâchée : rien n'a bougé", !_grabbedTerre && TerreBrouette != null, $"« {_lastActionMsg} »");

			// Par la case, vers une autre tuile.
			_caseBrouette.OnClic(Brouette);
			string loin = t == "NE" ? "SO" : "NE";
			var (r, c) = ParcelleDegagee(loin);
			Vector2 la = PointDessine(_origins[loin] + new Vector2(c + 0.5f, r + 0.5f) * PlotCm);
			PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), la);
			await Images(3);
			bool enMain = _grabbedTerre;
			TryAction(la, false);
			await ReponseBrouette();
			VerdictBrouette($"versée sur {loin}, loin de {t}", enMain && TasEn(loin, r, c) && TerreBrouette == null, $"« {_lastActionMsg} »");
			await ClicheBrouetteEcran("terre_3_versee_au_loin.png");

			// Laissée pleine au jardin, mains libres : le clic d'aujourd'hui.
			TryAction(la, false);
			ClicTerreBrouette();
			await ReponseBrouette();
			bool pleine = TerreBrouette != null;
			await ClicBrouette();
			VerdictBrouette("mains libres, on la laisse avec sa terre", pleine && _outils[Brouette].Lieu == "jardin" && TerreBrouette != null, $"« {_lastActionMsg} »");
			await ClicBrouette();
			VerdictBrouette("reprise, la terre avec", BrouetteSuit && TerreBrouette != null, $"« {_lastActionMsg} »");
		}

		private Vector2 CentreBrouette() => _outilNodes[Brouette].Position + _outilNodes[Brouette].Silhouette.GetCenter();

		private async Task SurvolerBrouette()
		{
			Input.WarpMouse(CanvasVersSouris(CentreBrouette()));
			ResemerSouris();
			await AttenteTrou(0.5);
		}

		private async Task ReponseBrouette()
		{
			while (_pendingAction != null || _queuedIntent != null) await Images(1);
			await Images(3);
		}

		// --- Blocs forgés ---------------------------------------------------------------------

		private async Task TerreForgee()
		{
			DesarmerGeste();
			foreach (var pn in _plantNodes.Values) pn.Modulate = Colors.Transparent;
			var tous = OutilNode.Outils.Where(o => o != Brouette).ToArray();
			var cas = new (string Nom, (string, float)[] Terre, string[] Outils)[]
			{
				("vide", null, System.Array.Empty<string>()), ("une", new[] { ("terre", 15f) }, new[] { "beche" }),
				("moitie", new[] { ("terre", 75f) }, System.Array.Empty<string>()), ("pleine", new[] { ("terre", 150f) }, System.Array.Empty<string>()),
				("pleine_sable", new[] { ("sable", 150f) }, System.Array.Empty<string>()), ("pleine_argile", new[] { ("argile", 150f) }, System.Array.Empty<string>()),
				("pleine_melange", new[] { ("sable", 100f), ("terre", 50f) }, System.Array.Empty<string>()),
				("moitie_outils", new[] { ("terre", 75f) }, new[] { "beche", "scie", "hache" }),
				("moitie_broyeur", new[] { ("terre", 75f) }, new[] { "beche", "broyeur" }),
				("cinq_outils", null, new[] { "beche", "scie", "hache", "pioche", "arrosoir" }), ("tout", null, tous),
			};
			foreach (var (nom, terre, outils) in cas)
			{
				AppliquerOutils(BlocTerre(terre, outils, BancBrouetteCm));
				await Images(3);
				PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), CentreBrouette());
				await ClicheMondeTerre($"terre_{nom}_x8.png");
				if (nom is "vide" or "une" or "pleine" or "tout") await ClicheBrouetteEcran($"terre_ecran_{nom}.png");
			}
			// Le plus large possible : treize places, onze outils ou treize poches vides.
			foreach (var (nom, outils) in new[] { ("treize_vides", System.Array.Empty<string>()), ("treize_pleines", tous) })
			{
				var bloc = BlocTerre(null, outils, BancBrouetteCm);
				bloc["capacite_outils"] = 13;
				AppliquerOutils(bloc);
				await Images(3);
				Rect2 r = _inventaireBox.GetGlobalRect(), ecran = GetViewport().GetVisibleRect();
				VerdictBrouette($"inventaire {nom} tient à l'écran", ecran.Encloses(r), $"{_cases.Count} poches, {r} dans {ecran.Size}");
				await ClicheBrouetteEcran($"terre_inventaire_{nom}.png");
			}
			for (int o = 1; o < 4; o++)
			{
				RotateView(+1);
				await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
				foreach (var pn in _plantNodes.Values) pn.Modulate = Colors.Transparent;
				AppliquerOutils(BlocTerre(new[] { ("sable", 100f), ("terre", 50f) }, System.Array.Empty<string>(), o == 3 ? BancBrouetteNordCm : BancBrouetteCm));
				await Images(3);
				PoserCamera(System.Array.IndexOf(ZoomSteps, 8f), CentreBrouette());
				await ClicheMondeTerre($"terre_pleine_melange_o{o}_x8.png");
			}
			RotateView(+1);   // retour à la vue de départ pour la suite du banc
			await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
		}

		private GDict BlocTerre((string Sorte, float Cm)[] terre, string[] outils, Vector2 lieu)
		{
			var bloc = BlocBrouette(new GArray { "neuf" }, outils, lieu);
			if (terre == null) return bloc;
			var sortes = new GDict();
			foreach (var (sorte, cm) in terre) sortes[sorte] = cm;
			int n = Mathf.CeilToInt(terre.Sum(x => x.Cm) / 15f);
			bloc["outils"].AsGodotArray()[^1].AsGodotDictionary()["terre"] = new GDict { ["sortes"] = sortes, ["pelletees"] = n, ["libre"] = 10 - n, ["mots"] = "forgé" };
			bloc["capacite_outils"] = 12 - n;
			return bloc;
		}

		private async Task ClicheMondeTerre(string nom)
		{
			await ToSignal(GetTree().CreateTimer(1.0), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			_worldVp.GetTexture().GetImage().SavePng(CaptureBrouette.PathJoin(nom));
		}
	}
}
