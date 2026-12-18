// SYMBIOSE — WorldView.PoseAtelier.cs (partial de WorldView, sprint ATELIER BÂTI ③, D153 §4)
// POSER L'ATELIER, un mode à part (ce n'est PAS un geste de palette : `poser_atelier` est une
// commande du pont, patron `construire`, verdict ① au 00_etat du sprint) :
//  • ARMÉ depuis l'onglet Atelier du hub (« Bâtir l'atelier au jardin… », AtelierPanel) une fois
//    Gaston venu (`player.atelier.permis`) ; le panneau se ferme, le curseur prend l'icône
//    `poser_atelier` ;
//  • la POSE FANTÔME (AtelierFantome) suit la souris : à chaque changement de plot ou
//    d'orientation, la vue demande au moteur `sonder_atelier` (lecture pure) et teinte
//    l'emprise selon SA réponse — la vue ne duplique aucune règle (ligneux, mare, structure,
//    perches) ; le refus, en mots, va au HUD. Pont occupé (semaine en vol) → teinte neutre,
//    on redemande dès qu'il se libère (jamais d'attente bloquante du fil principal) ;
//  • Maj+molette TOURNE la façade (sud → est → nord → ouest) — la molette seule zoome, Ctrl+molette
//    fait défiler la palette, PageUp/PageDown tournent la caméra : aucun conflit ;
//  • clic gauche = poser AU POINT SONDÉ (le fantôme montré est exactement ce qui se pose) ;
//    clic droit ou Échap = annuler.
// DEBUG Maj+F10 (demande Nico 2026-12-18) : `debug_atelier` — 1ʳᵉ pression, la lettre de Gaston
// arrive au Courrier ; pressions suivantes, six perches sèches à l'appentis et le désir comblé
// (permis) : la pose s'ouvre sans attendre casse + gestes.
//
// 📖 Pédagogie : « sonder » = poser la question au moteur sans rien changer. Le prix : un aller-retour
// de tube par plot survolé (quelques ms, sans snapshot) — d'où la clé (plot, orientation).

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private bool _poseAtelier;
		private int _poseOrientation;
		private string _sondeCle;             // plot + orientation de la dernière sonde FAITE
		private GDict _sonde;                 // sa réponse
		private (string Tile, float X, float Y) _sondePoint;   // point TUILE-local sondé
		private AtelierFantome _fantome;
		private Vector2? _bancSouris;         // banc VM seulement : point MONDE imposé à la place de la souris

		/// <summary>AtelierPanel : armer la pose (le panneau se ferme).</summary>
		private void ArmerPoseAtelier()
		{
			DesarmerGeste();
			_poseAtelier = true;
			_sondeCle = null;
			_consultation?.Fermer();
			_lastActionMsg = "Atelier : choisis sa place (Maj+molette : tourner la façade, clic droit : annuler)";
			UpdateActionHud();
		}

		/// <summary>Clic droit / Échap : annule la pose. Vrai si elle était armée.</summary>
		private bool AnnulerPoseAtelier()
		{
			if (!_poseAtelier) return false;
			_poseAtelier = false;
			if (IsInstanceValid(_fantome)) _fantome.Visible = false;
			_lastActionMsg = "";
			UpdateActionHud();
			return true;
		}

		/// <summary>Maj+molette pendant la pose : la façade fait un quart de tour.</summary>
		private bool TournerPoseAtelier(int dir)
		{
			if (!_poseAtelier) return false;
			_poseOrientation = ((_poseOrientation + dir) % 4 + 4) % 4;
			return true;
		}

		/// <summary>Clic gauche : pose au point sondé si le moteur l'a accepté ; sinon redit le refus.</summary>
		private bool ClicPoseAtelier()
		{
			if (!_poseAtelier) return false;
			if (_sonde == null || !_sonde["possible"].AsBool())
			{
				_lastActionMsg = _sonde != null ? _sonde["message"].AsString() : "le moteur réfléchit encore";
				FlashActionLabel();
				UpdateActionHud();
				return true;
			}
			var (tile, x, y) = _sondePoint;
			int o = _poseOrientation;
			if (CommandeOutil(() => _bridge.PoserAtelier(tile, x, y, o), $"poser l'atelier ({tile}, {x:F0}, {y:F0}, o{o})"))
				AnnulerPoseAtelier();
			return true;
		}

		/// <summary>Chaque image (UpdateCurseur) : le fantôme suit la souris, sondé au changement de plot.</summary>
		private void SuivrePoseAtelier()
		{
			if (!_poseAtelier || _bridge == null) return;
			if (!IsInstanceValid(_fantome))
			{
				_fantome = new AtelierFantome { Name = "AtelierFantome", ZIndex = 20 };   // au-dessus des objets (10) : lisible sous les arbres
				AddWorld(_fantome);   // enfant direct du SubViewport : survit à RebuildWorld
			}
			Vector2 souris = _bancSouris ?? _sourisMonde;
			if (_origins == null || !FindPlot(souris, out string tile, out int r, out int c)
				|| !_origins.TryGetValue(tile, out Vector2 org))
			{
				_fantome.Visible = false;
				return;
			}
			_fantome.Visible = true;
			string cle = $"{tile}|{r}|{c}|{_poseOrientation}|{_orientation}";
			if (cle == _sondeCle) return;
			Vector2 local = souris - org;
			GDict rep = PipeFree ? _bridge.SonderAtelier(tile, local.X, local.Y, _poseOrientation) : null;
			if (rep != null) { _sondeCle = cle; _sonde = rep; _sondePoint = (tile, local.X, local.Y); }
			else _sonde = null;   // pont occupé : teinte neutre, on redemande à l'image suivante
			DessinerFantome(org, r, c);
			if (_sonde != null && !_sonde["possible"].AsBool()) _lastActionMsg = "Atelier : " + _sonde["message"].AsString();
			else if (_sonde != null) _lastActionMsg = "Atelier : " + _sonde["message"].AsString() + " (clic gauche)";
			UpdateActionHud();
		}

		// Emprise : le `rect` MONDE rendu par le moteur ; hors tuile, un rectangle aux cotes de
		// l'Atelier centré sur le plot (visuel seulement, la pose y sera refusée).
		private void DessinerFantome(Vector2 org, int r, int c)
		{
			bool long_EO = _poseOrientation % 2 == 0;
			float w = long_EO ? AtelierNode.LongCm : AtelierNode.ProfCm, h = long_EO ? AtelierNode.ProfCm : AtelierNode.LongCm;
			float x0 = org.X + (c + 0.5f) * PlotCm - w / 2f, y0 = org.Y + (r + 0.5f) * PlotCm - h / 2f;
			if (_sonde != null && _sonde.ContainsKey("rect"))
			{
				var rc = _sonde["rect"].AsGodotDictionary();
				x0 = (float)rc["x0_cm"].AsDouble(); y0 = (float)rc["y0_cm"].AsDouble();
				w = (float)rc["x1_cm"].AsDouble() - x0; h = (float)rc["y1_cm"].AsDouble() - y0;
			}
			Vector2[] m = { new(x0, y0), new(x0 + w, y0), new(x0 + w, y0 + h), new(x0, y0 + h) };
			// Façade = le côté de l'emprise qui regarde la direction de l'orientation.
			Vector2 s = SortantAtelier(_poseOrientation);
			int a = _poseOrientation switch { 0 => 2, 1 => 1, 2 => 0, _ => 3 };   // sud : (x1,y1)→(x0,y1)…
			Vector2 fa = m[a], fb = m[(a + 1) % 4], pointe = (fa + fb) / 2f + s * 60f;
			var coins = new Vector2[4];
			for (int i = 0; i < 4; i++) coins[i] = WorldToScreen(m[i].X, m[i].Y);
			var v = _sonde == null ? AtelierFantome.Verdict.Inconnu
				: _sonde["possible"].AsBool() ? AtelierFantome.Verdict.Possible : AtelierFantome.Verdict.Refuse;
			_fantome.Poser(coins, WorldToScreen(fa.X, fa.Y), WorldToScreen(fb.X, fb.Y), WorldToScreen(pointe.X, pointe.Y), v);
		}

		/// <summary>DEBUG Maj+F10 : la lettre de Gaston, puis perches + permis (pont `debug_atelier`).</summary>
		private void DebugGaston() =>
			CommandeOutil(() => _bridge.DebugAtelier(), "DEBUG lettre de Gaston / perches");
	}
}
