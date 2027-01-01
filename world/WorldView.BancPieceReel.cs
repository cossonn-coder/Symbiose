// SYMBIOSE — WorldView.BancPieceReel.cs (partial de WorldView, sprint PERSPECTIVE DES INTÉRIEURS ④, D185)
// BANC VM des pièces intérieures, seconde partie : le VRAI pont (la première, WorldView.BancPiece.cs,
// juge le dessin et le clic sur des blocs forgés).
//  1. l'avatar commande tout le catalogue, une semaine passe, il prend ses colis et range tout ;
//  2. les ACCÈS : clic sur le bâtiment au jardin (vue où sa façade est visible) et onglet du hub ;
//  3. pour CHAQUE outil dessiné dans la pièce : clic sur l'outil, clic sur « Prendre » → l'outil est en
//     main au moteur, la pièce est fermée, son geste armé ; puis « Ranger ici » sur sa silhouette (le
//     broyeur, lui, est refusé sans brouette) ;
//  4. le bâtiment vu DEHORS, tout étant rangé : `piece_{lieu}_dehors.png` (aucun outil devant).
// Le monde du banc est modifié (commandes réelles) : c'est un banc, jamais un chemin de jeu.

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task BancPieceReel()
		{
			ToutPosseder();
			await Images(5);
			if (BancLieu == "atelier") RangerALAtelier();
			await BancAcces();
			int bons = 0, n = 0;
			foreach (string id in new List<string>(_outils.Keys))
			{
				string lieu = _outils[id].Lieu;
				bool ici = BancLieu switch
				{
					"abri" => lieu == "abri" && id is not ("broyeur" or "composteur"),
					"atelier" => lieu == "atelier" && System.Array.IndexOf(OutilNode.Outils, id) >= 0,
					_ => id is "hache" or "broyeur",
				};
				if (!ici) continue;
				n++;
				if (await PrendreEtRanger(id)) bons++;
			}
			GD.Print($"[BancPiece] BILAN réel : {bons}/{n} outils : pris puis rangés, ou refusé comme il se doit.");
			if (BancLieu == "abri") { await GesteSurReel(); await AffuterReel(); await OutilPoseAuJardin(); }
			if (BancLieu == "atelier") await VerbesAtelierReels();
			await ClicheDehors();
			if (BancLieu == "atelier") await DemonterReel();
		}

		// « Affûter » : pièce forgée (scie émoussée), vrai moteur (scie et pierre à l'abri) → sa réponse en mots.
		private async Task AffuterReel()
		{
			var bloc = BlocMele();
			var p = PieceBanc(() => bloc);
			await Images(2);
			if (p.PointDe("scie —") is Vector2 pt) await ClicReel(pt);
			var b = p.BoutonsMenu().Find(x => x.Text == "Affûter");
			if (b != null) await ClicReel(b.GetGlobalRect().GetCenter());
			await JouerSiJeu(p, 22.5f);
			GD.Print($"[BancPiece] affûter : {(p.MessageAffiche == "scie affûté" ? "ok" : "ÉCHEC")} — « {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}

		// Un outil POSÉ au jardin reste dessiné, s'allume au survol et se prend d'un clic (inchangé).
		private async Task OutilPoseAuJardin()
		{
			DesarmerGeste();
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));
			ReponseOutilDepuisPanneau(_bridge.PoserOutil("beche", BancPoseCm.X, BancPoseCm.Y));
			PoserCamera(System.Array.IndexOf(ZoomSteps, 4f), WorldToScreen(BancPoseCm.X, BancPoseCm.Y));
			await ToSignal(GetTree().CreateTimer(1.0), SceneTreeTimer.SignalName.Timeout);
			bool dessine = _outilNodes.TryGetValue("beche", out var n) && n.Silhouette.HasArea();
			Vector2 c = dessine ? n.Position + n.Silhouette.GetCenter() : default;
			bool survol = dessine && ObjetSous(c)?.Cle == "outil:beche", clic = dessine && ClicSurOutil(c);
			while (_pendingAction != null) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
			await Images(3);
			bool main = _outils["beche"].Lieu == "main";
			GD.Print($"[BancPiece] outil posé au jardin : {(dessine && survol && clic && main ? "ok" : "ÉCHEC")} — dessiné {dessine}, survol {survol}, pris {main}");
			ReponseOutilDepuisPanneau(_bridge.RangerOutil("beche"));
			DesarmerGeste();
		}

		// Tout commander, attendre une semaine, prendre les colis, ranger ce qu'on porte et ce qui traîne.
		private void ToutPosseder()
		{
			foreach (var v in _bridge.MagazineObjets())
				// La tonne armerait sa pose (BancTonne.cs) ; treize arbres en pot encombreraient le jardin.
				if (v.AsGodotDictionary()["objet"].AsString() is string objet && objet != "tonne" && v.AsGodotDictionary()["type"].AsString() != "jeune_arbre")
					_bridge.CommanderObjet(objet);
			var snap = _bridge.StepWeek();
			if (snap != null) ApplySnapshot(snap, fade: false);
			ReponseOutilDepuisPanneau(_bridge.PrendreColis());
			foreach (string sorte in new[] { "sur soi", "jardin" })
				foreach (string id in new List<string>(_outils.Keys))
				{
					string lieu = _outils[id].Lieu;
					if (sorte == "jardin" ? lieu != "jardin" : lieu != "main" && lieu != "porte") continue;
					if (sorte == "jardin") ReponseOutilDepuisPanneau(_bridge.SaisirOutil(id));
					ReponseOutilDepuisPanneau(_bridge.RangerOutil(id));
				}
			var l = new List<string>();
			foreach (var o in _outils.Values) l.Add($"{o.Id}:{o.Lieu}");
			GD.Print($"[BancPiece] réel, lieux : {string.Join(" ", l)}");
		}

		private async Task BancAcces()
		{
			bool abri = BancLieu == "abri", atelier = BancLieu == "atelier";
			string onglet = abri ? "Abri" : atelier ? "Atelier" : "Appentis";
			for (int q = 0; q < 4 && !atelier && !(abri ? _abri?.Face == true : _appentis?.Ouvert == true); q++)
			{
				RotateView(+1);
				await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
			}
			foreach (string porte in new[] { "clic au jardin", "clic, outil en main", "onglet", "onglet choisi" })
			{
				bool avant = GetTree().Paused;
				if (porte == "clic, outil en main") _gesteIndex = 0;
				if (porte.StartsWith("clic"))
				{
					Vector2 m = atelier ? _atelierNode.Position - new Vector2(0f, AtelierNode.MurCm / 2f * PxPerCmZ) : abri ? _abri.Position - new Vector2(0f, AbriNode.AttacheCm * PxPerCmZ)
						: _appentis.Position - new Vector2(0f, AppentisNode.AttacheCm * PxPerCmZ);
					if (atelier) { if (ObjetSous(m)?.Cle == "atelier") ClicSurAtelier(m); }   // même cible au survol et au clic
					else if (abri) ClicSurAbri(m); else ClicSurAppentis(m);
				}
				else if (porte == "onglet") OuvrirConsultation(onglet);
				else
				{
					OuvrirConsultation("Carnet");
					var tabs = _consultation.FindChildren("*", "TabContainer", true, false)[0] as TabContainer;
					for (int i = 0; i < tabs.GetTabCount(); i++)
						if (tabs.GetTabTitle(i) == onglet) tabs.CurrentTab = i;
				}
				await Images(3);
				bool ok = IsInstanceValid(_piece) && GetTree().Paused
					&& (abri ? _piece.Contenu is PlacesAbri : atelier ? _piece.Contenu is PlacesAtelier : _piece.Contenu is PlacesAppentis);
				if (IsInstanceValid(_piece)) _piece.Fermer();
				await Images(2);
				ok &= GetTree().Paused == avant;
				_gesteIndex = -1;
				GD.Print($"[BancPiece] accès « {porte} » : {(ok ? "ok (pause rendue)" : "ÉCHEC")}");
			}
		}

		private async Task<bool> PrendreEtRanger(string id)
		{
			string nom = NomObjet(id) + " —";
			DesarmerGeste();
			if (id == "broyeur") return await RefusSansBrouette(nom);
			bool pris = await VerbeReel(nom, "Prendre") && _piece == null && _outils[id].Lieu == "main";
			string geste = _gesteIndex >= 0 ? Gestes[_gesteIndex].Verb : null;
			bool sert = geste != null && _gestesOutil.TryGetValue(geste, out string o) && o == id;
			bool ouvert = false, exige = false;   // un geste de l'outil est-il ouvert (savoir) ? sinon rien à armer
			foreach (var v in PlacesPiece.ParId(JoueurAffiche())[id]["gestes"].AsGodotArray())
			{
				int g = IndexDuVerbe(v.AsString());
				if (g < 0 || !EstDebloque(g)) continue;
				ouvert = true;
				exige |= _gestesOutil.ContainsKey(v.AsString());
			}
			bool arme = ouvert ? geste != null && (sert || !exige) : geste == null;
			DesarmerGeste();
			bool silhouette = id is not ("arrosoir" or "broyeur");
			if (id == "arrosoir" && BancLieu == "atelier") await VerbeReel("établi", "Ranger ici : arrosoir");
			else if (silhouette) await VerbeReel(nom, "Ranger ici");
			else ReponseOutilDepuisPanneau(_bridge.RangerOutil(id));   // gros objet au sol : pas de silhouette
			if (IsInstanceValid(_piece)) _piece.Fermer();
			await Images(2);
			string attendu = BancLieu == "atelier" ? "atelier" : id == "hache" ? "appentis" : "abri";
			bool range = _outils[id].Lieu == attendu;
			bool ok = pris && arme && range;
			GD.Print($"[BancPiece] réel {id} : {(ok ? "ok" : "ÉCHEC")} — en main {pris}, geste armé {geste ?? "(aucun geste ouvert)"}, "
				+ $"rangé {(silhouette ? "par la silhouette" : BancLieu == "atelier" ? "par l'établi" : "par le pont (sans silhouette)")} {range}");
			return ok;
		}

		// Le broyeur est trop lourd à porter (sprint BROUETTE ①) : sans brouette, « Prendre » est refusé et la pièce dit
		// pourquoi. Le broyeur poussé est jugé par WorldView.BancBrouette.cs.
		private async Task<bool> RefusSansBrouette(string nom)
		{
			await VerbeReel(nom, "Prendre");
			string dit = IsInstanceValid(_piece) ? _piece.MessageAffiche : "(pièce fermée)", lieu = _outils["broyeur"].Lieu;
			bool ok = dit.Contains("trop lourd") && lieu == "abri" && _gesteIndex < 0;
			if (IsInstanceValid(_piece)) _piece.Fermer();
			await Images(2);
			GD.Print($"[BancPiece] réel broyeur, sans brouette : {(ok ? "ok" : "ÉCHEC")} — « {dit} », resté à l'{lieu}");
			return ok;
		}

		// Ouvre la pièce, clique l'objet, clique son verbe — par de vrais événements souris.
		private async Task<bool> VerbeReel(string nom, string verbe)
		{
			if (BancLieu == "abri") OuvrirPieceAbri(); else if (BancLieu == "atelier") OuvrirPieceAtelier(); else OuvrirPieceAppentis();
			var p = _piece;
			await Images(2);
			if (p.PointDe(nom) is not Vector2 pt) { GD.Print($"[BancPiece] ÉCHEC : « {nom} » introuvable"); return false; }
			await ClicReel(pt);
			var b = p.BoutonsMenu().Find(x => x.Text == verbe);
			if (b == null) { GD.Print($"[BancPiece] ÉCHEC : pas de « {verbe} » sur « {nom} »"); return false; }
			await ClicReel(b.GetGlobalRect().GetCenter());
			return true;
		}

		// Le bâtiment dehors, tous les outils rangés : rien devant l'abri ; hache et bois à l'appentis.
		private async Task ClicheDehors()
		{
			Node2D n = BancLieu == "abri" ? _abri : BancLieu == "atelier" ? _atelierNode : _appentis;
			foreach (var pn in _plantNodes.Values) pn.Modulate = Colors.Transparent;   // Visible est repris par le tri de vue
			PoserCamera(System.Array.IndexOf(ZoomSteps, 4f), n.Position - new Vector2(0f, 60f * PxPerCmZ));
			await ToSignal(GetTree().CreateTimer(1.5), SceneTreeTimer.SignalName.Timeout);
			await ClichePieceImage($"piece_{BancLieu}_dehors.png");
			if (BancLieu == "appentis")
			{
				var o = _appentis.NoeudOutilSous(n.Position, 1e6f);
				GD.Print($"[BancPiece] dehors : outil sous l'appentis {o?.Outil ?? "aucun"}{(o?.Outil == "hache" && o.Silhouette.HasArea() ? "" : " ÉCHEC")} "
					+ $"(pos {o?.Position}, {o?.Silhouette}, visible {o?.IsVisibleInTree()}, lus {OutilsRanges().Count}, ouvert {_appentis.Ouvert}, pause {GetTree().Paused})");
			}
			if (BancLieu == "atelier") GD.Print($"[BancPiece] dehors : {OutilsAtelier().Count} outil devant l'atelier{(OutilsAtelier().Count > 0 ? " ÉCHEC" : "")}");
			if (BancLieu == "abri") GD.Print($"[BancPiece] dehors : {_abri.OutilsPoses} outil devant l'abri{(_abri.OutilsPoses > 0 ? " ÉCHEC" : "")}");
		}
	}
}
