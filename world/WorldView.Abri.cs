// SYMBIOSE — WorldView.Abri.cs (partial de WorldView, sprint ABRI DE JARDIN ②, D185 §1)
// L'ABRI DE JARDIN, adossé au pignon OPPOSÉ à l'appentis : le moteur le PREND SUR L'EMPRISE de la
// maison (`world.abri`, sim/abri_lieu.py) — patron EXACT de l'appentis (WorldView.Appentis.cs).
// La vue en tire :
//  • le CORPS de la maison raccourci de la profondeur de l'abri côté de son pignon (`CorpsAbri`,
//    après `CorpsMaison`) : la maison est désormais rognée des DEUX côtés ; faîte, ombre portée
//    et clic du hub gardent l'emprise du moteur ;
//  • le nœud AbriNode (cabane fermée, outils rangés couchés sous l'avant-toit), reconstruit avec la
//    maison (rotation D35), outils au lieu `abri` lus au pont ;
//  • les OMBRES des plantes reçues sur ses faces (OmbresRecues.Boite, patron Atelier/boîte aux
//    lettres, D156) : une boîte de plus, recalculée au soleil fixe seulement — coût négligeable ;
//  • le CLIC : mains libres, un outil couché devant l'abri est PRIS (saisir → geste armé) ; sinon
//    la PIÈCE de l'abri en perspective (WorldView.PieceAppentis.cs, world/PlacesAbri.cs).
// PERSPECTIVE ④ (Nico, F5 du 2026-12-21) : plus AUCUN outil RANGÉ dessiné dehors, devant l'abri ni sous
// l'appentis, sauf la hache au bois ; ils se voient et se prennent dans la pièce. Dessin et clic « outil
// couché » gardés derrière `OutilsRangesDehors` (faux). Un outil POSÉ au jardin n'est pas concerné.
// Lecture TOLÉRANTE : `world.abri` absent (smoke, bancs, pont < 0.6.44) → rien, maison d'avant.
//
// 📖 Pédagogie : la vue ne décide pas OÙ est l'abri (le pignon opposé à l'appentis, moteur) ;
// elle décide seulement comment le MONTRER.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private AbriNode _abri;
		// Interrupteur (static readonly, pas const : le code débranché reste compilé sans alerte).
		private static readonly bool OutilsRangesDehors = false;

		// Lecture du bloc `world.abri` (null si absent).
		private static GDict GeometrieAbri(GDict world) =>
			world != null && world.ContainsKey("abri") && world["abri"].VariantType == Variant.Type.Dictionary
				? world["abri"].AsGodotDictionary() : null;

		/// <summary>BuildHouse : borne x du CORPS de la maison, rognée de l'abri côté pignon.</summary>
		private static void CorpsAbri(GDict world, ref float x0, ref float x1)
		{
			var g = GeometrieAbri(world);
			if (g == null) return;
			if (g["cote"].AsString() == "ouest") x0 = Mathf.Max(x0, (float)g["x1_cm"].AsDouble());
			else x1 = Mathf.Min(x1, (float)g["x0_cm"].AsDouble());
		}

		/// <summary>BuildHouse (construction et rotation) : l'abri, ses outils, ses ombres reçues.</summary>
		private void BuildAbri(GDict world)
		{
			var g = GeometrieAbri(world);
			if (g == null) { _abri = null; return; }
			float ax0 = (float)g["x0_cm"].AsDouble(), ay0 = (float)g["y0_cm"].AsDouble();
			float ax1 = (float)g["x1_cm"].AsDouble(), ay1 = (float)g["y1_cm"].AsDouble();
			var c = new Vector2((ax0 + ax1) / 2f, (ay0 + ay1) / 2f);
			var sortant = g["cote"].AsString() == "ouest" ? Vector2.Left : Vector2.Right;
			// Profondeur : le point de la façade décide si l'abri est devant ou derrière la maison.
			Vector2 face = c + sortant * ((ax1 - ax0) / 2f);
			_abri = new AbriNode
			{
				Name = "Abri", MondeCm = c, Sortant = sortant,
				Position = WorldToScreen(c.X, c.Y), ZIndex = ZObjet(face.X, face.Y),
			};
			_abri.Face = _abri.ZIndex == 0;
			_abri.PoserEtat(OutilsAbri());
			_objects.AddChild(_abri);
			OmbresRecues.Poser(_abri, _plantNodes.Values, c, (ax1 - ax0) / 2f, (ay1 - ay0) / 2f, 0f, AbriNode.EgoutCm);
		}

		// Les outils au lieu `abri` (id, état lisible), dans l'ordre des ids (dessin stable).
		private List<(string Id, string[] Etat)> OutilsAbri()
		{
			var l = new List<(string Id, string[] Etat)>();
			if (!OutilsRangesDehors) return l;
			foreach (var o in _outils.Values)
				if (o.Lieu == "abri") l.Add((o.Id, o.Etat));
			l.Sort((a, b) => string.CompareOrdinal(a.Id, b.Id));
			return l;
		}

		/// <summary>Outils rangés à l'abri (après AppliquerOutils).</summary>
		private void AppliquerAbri()
		{
			if (IsInstanceValid(_abri)) _abri.PoserEtat(OutilsAbri());
		}

		/// <summary>Clic gauche sur l'abri (façade côté caméra) : mains libres, un outil couché devant
		/// est PRIS (puis son geste armé, ApresPriseOutil) ; sinon — ou outil EN MAIN (les bâtiments
		/// s'ouvrent toujours, Nico 2026-12-18) — la pièce de l'abri.</summary>
		private bool ClicSurAbri(Vector2 canvas)
		{
			if (AbriJardinSous(canvas, OutilsRangesDehors && _gesteIndex < 0) is not ObjetVise v) return false;
			if (v.Outil != null)
			{
				string outil = v.Outil;
				if (CommandeOutil(() => _bridge.SaisirOutil(outil), $"saisir {outil} (abri)")) _armerApresPrise = outil;
				return true;
			}
			OuvrirPieceAbri();
			return true;
		}

		/// <summary>L'abri (ou un outil couché devant, prioritaire) sous la souris → sa zone de clic,
		/// que le survol surligne (ObjetsCliquables) ; null sinon. Patron AbriSous (appentis).</summary>
		private ObjetVise? AbriJardinSous(Vector2 canvas, bool outils = true)
		{
			if (!IsInstanceValid(_abri) || _abri.GetParent() != _objects || !_abri.Face) return null;
			float rOutil = Mathf.Max(OutilPickMinPx, OutilPickCm * PxPerCmX);
			OutilNode o = outils ? _abri.NoeudOutilSous(canvas, rOutil) : null;
			if (o != null)
				return new ObjetVise("abrijardin:" + o.Outil, _abri.Position + o.Position + o.CentreClic, rOutil * Mathf.Sqrt(5f), o.Outil);
			Vector2 milieu = _abri.Position - new Vector2(0f, AbriNode.AttacheCm * PxPerCmZ);
			float r = AbriNode.LongCm / 2f * PxPerCmX;
			return canvas.DistanceTo(milieu) > r ? null : new ObjetVise("abrijardin", milieu, r * Mathf.Sqrt(5f));
		}
	}
}
