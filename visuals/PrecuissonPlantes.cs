// SYMBIOSE — PrecuissonPlantes.cs (sprint RETOURS F5 SPLATS ①, D146 t)
// Le DÉTAIL de la famille « plantes » de la précuisson, pour le rapport C. Le rapport F5 du
// 2026-12-09 montrait ×4 62 Mo → ×16 123 Mo alors que ×16 voit 16× moins de jardin : il
// faut savoir OÙ part la mémoire des plantes. Trois suspects, un compteur chacun :
//  • pages d'atlas PARTAGÉES (2048², 16 Mo) : octets ALLOUÉS vs OCCUPÉS (aire des
//    rectangles) — une page creuse ne rend rien au GPU tant qu'elle n'est pas vide ;
//  • pages DÉDIÉES (grandes plantes) et pages en RÉSERVE (vides, gardées pour ne pas les
//    recréer) — comptées dans le total, invisibles jusqu'ici ;
//  • planches de codes splat en mémoire (jamais rendues hors pression du budget) ;
//  • plantes cuites et VENTILATION de leurs rectangles (CUISSON CADRÉE ①, ci-dessous).
//
// 📖 Pédagogie (analogie embarqué) : c'est un `malloc_stats()` — on lit l'état de
// l'allocateur (taille des arènes, octets réellement utilisés, blocs libres gardés en
// cache) sans rien y changer. Aucune éviction, aucun budget touché.
//
// CUISSON CADRÉE ① (D146 t) : l'ancien « % hors écran » appliquait la fraction hors cadre de
// l'EMPRISE (pose courante) à TOUT le rectangle, poses vides comprises — deux gaspillages
// mêlés. Il est REMPLACÉ (non comparable) par une ventilation exacte, cellule par cellule :
//  • PEINTS = cellules des poses réellement cuites (PlantBaker.CellulesPeintes) ;
//  • RÉSERVÉS VIDES = cellules réservées au-delà (poses jamais atteintes au vent courant) —
//    ce que le remède ② (réserver les seules poses atteignables) rendrait ;
//  • BOURRAGE = le reste du rectangle (cellules moins hautes que la plus haute) ;
//  • parmi les peints, la part HORS CADRE (hors MargeVue.Cadre, le cadre stable que le
//    remède ③ prendrait pour recadrer) et HORS ÉCRAN (hors MargeVue.Visible), mesurée sur
//    la boîte de CHAQUE cellule peinte posée à son ancrage (pas sur l'emprise de la plante).
//
// Purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	internal static class PrecuissonPlantes
	{
		internal readonly record struct Releve(
			long Alloue, long Occupe, int Partagees, int Dediees, long DedieesOctets,
			int Reserve, long ReserveOctets, long PlanchesOctets, int Planches,
			int Cuites, long PxCuits, long PxPeints, long PxVides, long PxHorsCadre, long PxHorsEcran);

		/// <summary>Relevé maintenant. Parcourt les plantes cuisables (une fois par fenêtre
		/// ~1 s au plus, ou au rapport) : coût négligeable devant une image.</summary>
		internal static Releve Lire()
		{
			var (alloue, occupe, part, ded, dedOct, res, resOct) = AtlasPages.Etat();
			int cuites = 0;
			long px = 0, peints = 0, vides = 0, horsCadre = 0, horsEcran = 0;
			foreach (var p in BakeQueue.All)
			{
				if (!GodotObject.IsInstanceValid(p) || !p.HasBakedImage) continue;
				PlantBaker b = p.Baker;
				cuites++;
				px += b.PixelsAffiches;
				Transform2D xf = p.GetGlobalTransform();   // local → canvas du monde
				for (int k = 0; k < b.CellulesReservees; k++)
				{
					long n = b.PixelsCellule(k);
					if (k >= b.CellulesPeintes) { vides += n; continue; }
					peints += n;
					b.Region(k, out _, out Rect2 local, out _);
					Rect2 r = xf * local;
					horsCadre += (long)(n * FractionHors(r, MargeVue.Cadre));
					horsEcran += (long)(n * FractionHors(r, MargeVue.Visible));
				}
			}
			return new Releve(alloue, occupe, part, ded, dedOct, res, resOct,
				SplatPlanches.OctetsCharges, SplatPlanches.NbEnMemoire, cuites, px,
				peints, vides, horsCadre, horsEcran);
		}

		/// <summary>Une ligne lisible du relevé (Mo, comptes, %).</summary>
		internal static string Ligne(Releve r)
		{
			string Mo(long o) => PrecuissonFamilles.Mo(o);
			double Pct(long a, long b) => b > 0 ? 100.0 * a / b : 0;
			double remplissage = Pct(r.Occupe, r.Alloue);
			long bourrage = r.PxCuits - r.PxPeints - r.PxVides;
			return $"{r.Partagees} pages partagées {Mo(r.Alloue)} allouées / {Mo(r.Occupe)} occupées "
				+ $"({remplissage:F0} %) · {r.Dediees} dédiées {Mo(r.DedieesOctets)} "
				+ $"· réserve {r.Reserve} {Mo(r.ReserveOctets)} · {r.Planches} planches {Mo(r.PlanchesOctets)} "
				+ $"· {r.Cuites} plantes cuites, {Mo(4 * r.PxCuits)} de rectangles : "
				+ $"peints {Pct(r.PxPeints, r.PxCuits):F0} % (dont {Pct(r.PxHorsCadre, r.PxPeints):F0} % hors cadre, "
				+ $"{Pct(r.PxHorsEcran, r.PxPeints):F0} % hors écran) · réservés vides {Pct(r.PxVides, r.PxCuits):F0} % "
				+ $"· bourrage {Pct(bourrage, r.PxCuits):F0} %";
		}

		// Fraction [0,1] du rectangle `r` (canvas) hors de `cadre` ; cadre vide (caméra pas
		// encore posée) = tout est dedans.
		private static double FractionHors(Rect2 r, Rect2 cadre)
		{
			if (cadre.Size == Vector2.Zero) return 0;
			double aire = (double)r.Size.X * r.Size.Y;
			if (aire <= 0) return cadre.HasPoint(r.Position) ? 0 : 1;
			Rect2 vu = r.Intersection(cadre);
			return 1.0 - System.Math.Clamp((double)vu.Size.X * vu.Size.Y / aire, 0, 1);
		}
	}
}
