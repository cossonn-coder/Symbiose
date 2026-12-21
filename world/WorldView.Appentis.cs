// SYMBIOSE — WorldView.Appentis.cs (partial de WorldView, sprint APPENTIS VISIBLE ②, D153 §3)
// L'APPENTIS adossé au pignon (AP1) : le moteur le PREND SUR L'EMPRISE de la maison
// (`world.appentis`, sim/appentis_lieu.py) — aucun plot du jardin consommé. La vue en tire :
//  • le CORPS de la maison raccourci de la profondeur de l'appentis du côté de son pignon
//    (`CorpsMaison`) : sans cela l'abri serait DANS la boîte des murs, invisible. Le faîte garde
//    l'axe de l'emprise entière (les pignons restent est/ouest) ; l'ombre portée et la zone de
//    clic du hub gardent l'emprise du moteur (c'est elle qui ombre le jardin) ;
//  • le nœud AppentisNode (abri, tas de bois, outils rangés couchés), reconstruit avec la maison
//    (rotation D35), dans l'état lu au pont (`player.appentis.tas`, outils au lieu `appentis`) ;
//  • le CLIC sur l'abri : ouvre la PIÈCE de l'appentis vue de face (INTÉRIEUR APPENTIS ④,
//    WorldView.PieceAppentis.cs ; avant : l'onglet Appentis, le stock en mots). L'Atelier reste un onglet
//    du hub ; tant qu'aucun Atelier n'est bâti, « construire » y reçoit le refus du moteur.
//    FINITIONS INVENTAIRE ② (D1/D5) : un clic SUR un outil couché sous l'abri le PREND — saisi
//    (`saisir_outil`, créneau des actions), puis, accepté, son geste principal armé (ArmerOutilPris).
//    PERSPECTIVE ④ (D185) : débranché (`OutilsRangesDehors`, WorldView.Abri.cs) — seule la hache reste
//    dessinée dehors, et tout clic ouvre la pièce.
// Lecture TOLÉRANTE : `world.appentis` absent ou nul (smoke, bancs, vieux pont) → maison entière,
// pas d'appentis.
//
// 📖 Pédagogie : la vue ne décide pas OÙ est l'appentis (hash du seed, moteur) ; elle décide
// seulement comment le MONTRER. Même règle que la boîte aux lettres.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private AppentisNode _appentis;
		private string _appentisTas = "vide";

		// Lecture du bloc `world.appentis` (null si absent).
		private static GDict GeometrieAppentis(GDict world) =>
			world != null && world.ContainsKey("appentis") && world["appentis"].VariantType == Variant.Type.Dictionary
				? world["appentis"].AsGodotDictionary() : null;

		/// <summary>BuildHouse : borne x du CORPS de la maison, rognée de l'appentis côté pignon.</summary>
		private static void CorpsMaison(GDict world, ref float x0, ref float x1)
		{
			var g = GeometrieAppentis(world);
			if (g == null) return;
			if (g["cote"].AsString() == "ouest") x0 = (float)g["x1_cm"].AsDouble();
			else x1 = (float)g["x0_cm"].AsDouble();
		}

		/// <summary>BuildHouse (construction et rotation) : l'appentis, dans son état courant.</summary>
		private void BuildAppentis(GDict world)
		{
			var g = GeometrieAppentis(world);
			if (g == null) return;
			float ax0 = (float)g["x0_cm"].AsDouble(), ay0 = (float)g["y0_cm"].AsDouble();
			float ax1 = (float)g["x1_cm"].AsDouble(), ay1 = (float)g["y1_cm"].AsDouble();
			var c = new Vector2((ax0 + ax1) / 2f, (ay0 + ay1) / 2f);
			var sortant = g["cote"].AsString() == "ouest" ? Vector2.Left : Vector2.Right;
			// Profondeur : le point de la face ouverte décide si l'abri est devant ou derrière la maison.
			Vector2 face = c + sortant * ((ax1 - ax0) / 2f);
			_appentis = new AppentisNode
			{
				Name = "Appentis", MondeCm = c, Sortant = sortant,
				Position = WorldToScreen(c.X, c.Y), ZIndex = ZObjet(face.X, face.Y),
			};
			_appentis.Ouvert = _appentis.ZIndex == 0;
			_appentis.PoserEtat(_appentisTas, OutilsRanges());
			_objects.AddChild(_appentis);
		}

		// Les outils au lieu `appentis` (id, état lisible), dans l'ordre des ids (dessin stable).
		private List<(string Id, string[] Etat)> OutilsRanges()
		{
			var l = new List<(string Id, string[] Etat)>();
			foreach (var o in _outils.Values)
				if (o.Lieu == "appentis" && (OutilsRangesDehors || o.Id == "hache"))   // la hache reste près du bois
					l.Add((o.Id, o.Etat));
			l.Sort((a, b) => string.CompareOrdinal(a.Id, b.Id));
			return l;
		}

		/// <summary>`player.appentis.tas` + outils rangés (après AppliquerOutils).</summary>
		private void AppliquerAppentis(GDict pl)
		{
			if (pl.ContainsKey("appentis") && pl["appentis"].VariantType == Variant.Type.Dictionary)
			{
				var ap = pl["appentis"].AsGodotDictionary();
				if (ap.ContainsKey("tas")) _appentisTas = ap["tas"].AsString();
			}
			if (IsInstanceValid(_appentis)) _appentis.PoserEtat(_appentisTas, OutilsRanges());
		}

		/// <summary>Clic gauche sur l'abri (s'il est du côté caméra) : mains libres, un outil couché
		/// sous l'abri est PRIS (puis son geste armé, ApresPriseOutil) ; sinon — ou outil EN MAIN
		/// (Nico 2026-12-18 : les bâtiments s'ouvrent toujours facilement ; R2 : jamais de
		/// ramassage geste armé) — l'onglet Appentis.</summary>
		private bool ClicSurAppentis(Vector2 canvas)
		{
			bool mainsLibres = OutilsRangesDehors && _gesteIndex < 0;   // PERSPECTIVE ④ : la hache se prend dans la pièce
			if (AbriSous(canvas, mainsLibres) is not ObjetVise v) return false;
			if (v.Outil != null)
			{
				string outil = v.Outil;
				if (CommandeOutil(() => _bridge.SaisirOutil(outil), $"saisir {outil} (appentis)")) _armerApresPrise = outil;
				return true;
			}
			OuvrirPieceAppentis();   // INTÉRIEUR APPENTIS ④ : la pièce plein écran (WorldView.PieceAppentis.cs)
			return true;
		}

		/// <summary>L'abri (ou un outil rangé dessous, prioritaire) sous la souris → sa zone de
		/// clic, que le survol surligne (ObjetsCliquables) ; null sinon. Zones inchangées : rayon
		/// autour de chaque outil couché, disque de l'abri.</summary>
		private ObjetVise? AbriSous(Vector2 canvas, bool outils = true)
		{
			if (!IsInstanceValid(_appentis) || _appentis.GetParent() != _objects || _appentis.ZIndex != 0) return null;
			float rOutil = Mathf.Max(OutilPickMinPx, OutilPickCm * PxPerCmX);
			OutilNode o = outils ? _appentis.NoeudOutilSous(canvas, rOutil) : null;   // outil en main : l'abri seul
			if (o != null)
				return new ObjetVise("abri:" + o.Outil, _appentis.Position + o.Position + o.CentreClic, rOutil * Mathf.Sqrt(5f), o.Outil);
			Vector2 milieu = _appentis.Position - new Vector2(0f, AppentisNode.AttacheCm * PxPerCmZ);
			float r = AppentisNode.LongCm / 2f * PxPerCmX;
			return canvas.DistanceTo(milieu) > r ? null : new ObjetVise("abri", milieu, r * Mathf.Sqrt(5f));
		}
	}
}
