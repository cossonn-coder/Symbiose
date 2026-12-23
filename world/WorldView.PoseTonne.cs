// SYMBIOSE — WorldView.PoseTonne.cs (partial de WorldView, sprint TONNE À EAU ②, D153 §7 T1)
// POSER UNE TONNE REÇUE : choisir un mur à gouttière.
//  • la pose S'ARME quand une tonne arrive (colis pris à la boîte, Atelier démonté), dès que le jardin est rendu ; plus
//    tard, par la ligne du Courrier (CourrierPanel) ;
//  • les murs possibles sont ceux du pont (`player.tonnes.murs`), avec la place que la tonne y prendrait : la vue les
//    montre au sol (vert, ou rouge si le moteur refuse) et la tonne en transparence au mur visé ;
//  • clic gauche = poser à CE mur, ou redire le refus du moteur ; clic droit ou Échap = plus tard.
// Un mur se vise par sa façade si on la voit, sinon par sa place ou son pied : la façade nord, dans la vue de départ, est
// derrière la maison, et son repère se dessine par-dessus.
//
// 📖 Pédagogie : contrairement à l'Atelier (sondé au moteur à chaque plot survolé), il n'y a ici qu'une poignée de murs :
// le moteur donne tous ses verdicts d'avance dans le snapshot, et viser ne coûte aucun aller-retour.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private const float PriseMurCm = 120f;     // au pied d'un mur, on le vise encore

		private bool _poseTonne;
		private int _tonnesAPoser = -1;            // -1 : aucun snapshot lu encore
		private TonneFantome _tonneFantome;
		private string _poseTonneCle;

		/// <summary>AppliquerTonnes : une tonne de plus à poser arme la pose (pas à l'ouverture d'un monde).</summary>
		private void SuivreTonnesAPoser()
		{
			int n = _tonnesBloc?["a_poser"].AsInt32() ?? 0, avant = _tonnesAPoser;
			_tonnesAPoser = n;
			_poseTonneCle = null;                  // les verdicts des murs ont pu changer
			if (n == 0) AnnulerPoseTonne();
			else if (avant >= 0 && n > avant) ArmerPoseTonne();
		}

		private void ArmerPoseTonne()
		{
			DesarmerGeste();
			AnnulerPoseAtelier();
			_poseTonne = true;
			_poseTonneCle = null;
			_consultation?.Fermer();
			_lastActionMsg = "Tonne à eau : choisis un mur sous une gouttière (clic droit : plus tard, au Courrier)";
			UpdateActionHud();
		}

		/// <summary>Clic droit / Échap, ou geste armé : la pose attendra. Vrai si elle était armée.</summary>
		private bool AnnulerPoseTonne()
		{
			if (!_poseTonne) return false;
			_poseTonne = false;
			if (IsInstanceValid(_tonneFantome)) _tonneFantome.Visible = false;
			_lastActionMsg = "";
			UpdateActionHud();
			return true;
		}

		/// <summary>Clic gauche pendant la pose : ce mur, ou le refus du moteur. Le jardin ne reçoit pas ce clic.</summary>
		private bool ClicPoseTonne(Vector2 canvas)
		{
			if (!_poseTonne) return false;
			if (MurSous(canvas) is not MurTonne m) return true;
			if (!m.Possible)
			{
				_lastActionMsg = "Tonne à eau : " + m.Message;
				FlashActionLabel();
				UpdateActionHud();
			}
			else if (CommandeOutil(() => _bridge.PoserTonne(m.Batiment, m.Facade), $"poser la tonne ({m.Batiment}, {m.Facade})"))
				AnnulerPoseTonne();
			return true;
		}

		/// <summary>Chaque image (UpdateCurseur) : les repères des murs, redessinés si le mur visé, la vue ou les verdicts changent.</summary>
		private void SuivrePoseTonne()
		{
			if (!_poseTonne) return;
			if (_gesteIndex >= 0 || _poseAtelier) { AnnulerPoseTonne(); return; }
			if (_poseTonneCle != null && !_survolSale) return;
			MurTonne? vise = MurSous(_sourisCanvas);
			string cle = $"{vise?.Batiment}|{vise?.Facade}|{_orientation}";
			if (cle == _poseTonneCle) return;
			_poseTonneCle = cle;
			if (!IsInstanceValid(_tonneFantome))
			{
				_tonneFantome = new TonneFantome { Name = "TonneFantome", ZIndex = 20 };   // patron AtelierFantome
				AddWorld(_tonneFantome);
			}
			var reperes = new List<TonneFantome.Mur>();
			foreach (var m in MursTonne())
				reperes.Add(new(WorldToScreen(m.A.X, m.A.Y), WorldToScreen(m.B.X, m.B.Y), m.Possible,
					m.Place is Vector2 p ? WorldToScreen(p.X, p.Y) : null, m.Batiment == vise?.Batiment && m.Facade == vise?.Facade));
			_tonneFantome.Poser(reperes);
			_tonneFantome.Visible = true;
			if (vise is MurTonne v)
			{
				_lastActionMsg = $"Tonne à eau : {v.Message}{(v.Possible ? " (clic gauche)" : "")}";
				UpdateActionHud();
			}
		}

		// Un mur du pont et son pied MONDE (cm), lu sur les bâtiments dessinés.
		private readonly record struct MurTonne(string Batiment, string Facade, bool Possible, string Message, Vector2? Place,
			Vector2 A, Vector2 B, float HautCm);

		private List<MurTonne> MursTonne()
		{
			var l = new List<MurTonne>();
			if (_tonnesBloc == null) return l;
			foreach (var v in _tonnesBloc["murs"].AsGodotArray())
			{
				var m = v.AsGodotDictionary();
				string b = m["batiment"].AsString(), f = m["facade"].AsString();
				if (PiedDuMur(b, DirectionFacade(f)) is not var (pa, pb, haut)) continue;
				Vector2? place = m["x_cm"].VariantType == Variant.Type.Nil ? null
					: new Vector2((float)m["x_cm"].AsDouble(), (float)m["y_cm"].AsDouble());
				l.Add(new(b, f, m["possible"].AsBool(), m["message"].AsString(), place, pa, pb, haut));
			}
			return l;
		}

		private (Vector2 A, Vector2 B, float HautCm)? PiedDuMur(string batiment, Vector2 sortant)
		{
			Vector2 centre, demi;                  // demi : (vers le jardin, le long du mur)
			float haut;
			if (batiment == "maison")
			{
				float x0 = _hx0, x1 = _hx1;    // le mur, sans l'appentis ni l'abri (comme BuildHouse)
				CorpsMaison(_world, ref x0, ref x1);
				CorpsAbri(_world, ref x0, ref x1);
				centre = new Vector2(x0 + x1, _hy0 + _hy1) / 2f;
				demi = new Vector2((_hy1 - _hy0) / 2f, (x1 - x0) / 2f);
				haut = _hWallCm;
			}
			else if (batiment == "appentis" && IsInstanceValid(_appentis))
				(centre, demi, haut) = (_appentis.MondeCm, new Vector2(AppentisNode.ProfCm, AppentisNode.LongCm) / 2f, TonneNode.EgoutAppentisCm);
			else if (batiment == "atelier" && IsInstanceValid(_atelierNode))
				(centre, demi, haut) = (_atelierNode.MondeCm, new Vector2(AtelierNode.ProfCm, AtelierNode.LongCm) / 2f, AtelierNode.MurCm);
			else return null;
			Vector2 pied = centre + sortant * demi.X, le = new(-sortant.Y, sortant.X);
			return (pied - le * demi.Y, pied + le * demi.Y, haut);
		}

		// Le mur visé : la tonne en transparence, puis une façade vue de face, puis le pied le plus proche.
		private MurTonne? MurSous(Vector2 canvas)
		{
			var murs = MursTonne();
			float rx = TonneNode.RayonCm * Mathf.Sqrt2 * PxPerCmX;
			foreach (var m in murs)
				if (m.Place is Vector2 p && canvas - WorldToScreen(p.X, p.Y) is var d && Mathf.Abs(d.X) <= rx
					&& d.Y <= rx / 2f && d.Y >= -TonneNode.HautCm * PxPerCmZ - rx / 2f) return m;
			foreach (var m in murs)
			{
				Vector2 a = WorldToScreen(m.A.X, m.A.Y), b = WorldToScreen(m.B.X, m.B.Y), h = new(0f, -m.HautCm * PxPerCmZ);
				if (VuDeFace(DirectionFacade(m.Facade)) && Geometry2D.IsPointInPolygon(canvas, new[] { a, b, b + h, a + h })) return m;
			}
			Vector2 monde = ScreenToWorld(canvas);
			MurTonne? proche = null;
			float best = PriseMurCm;
			foreach (var m in murs)
			{
				float e = monde.DistanceTo(Geometry2D.GetClosestPointToSegment(monde, m.A, m.B));
				if (e < best) (best, proche) = (e, m);
			}
			return proche;
		}
	}
}
