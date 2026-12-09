// SYMBIOSE — PrecuissonPlantes.cs (sprint RETOURS F5 SPLATS ①, D146 t)
// Le DÉTAIL de la famille « plantes » de la précuisson, pour le rapport C. Le rapport F5 du
// 2026-12-09 montrait ×4 62 Mo → ×16 123 Mo alors que ×16 voit 16× moins de jardin : il
// faut savoir OÙ part la mémoire des plantes. Trois suspects, un compteur chacun :
//  • pages d'atlas PARTAGÉES (2048², 16 Mo) : octets ALLOUÉS vs OCCUPÉS (aire des
//    rectangles) — une page creuse ne rend rien au GPU tant qu'elle n'est pas vide ;
//  • pages DÉDIÉES (grandes plantes) et pages en RÉSERVE (vides, gardées pour ne pas les
//    recréer) — comptées dans le total, invisibles jusqu'ici ;
//  • planches de codes splat en mémoire (jamais rendues hors pression du budget) ;
//  • plantes cuites et part de leurs pixels HORS écran : une plante à demi visible est
//    cuite ENTIÈRE, et à ×16 un arbre déborde largement de l'écran.
//
// 📖 Pédagogie (analogie embarqué) : c'est un `malloc_stats()` — on lit l'état de
// l'allocateur (taille des arènes, octets réellement utilisés, blocs libres gardés en
// cache) sans rien y changer. Aucune éviction, aucun budget touché.
//
// La part hors écran est une APPROXIMATION : l'emprise de la plante (boîte de dessin à la
// pose courante) projetée à l'écran, intersectée avec le cadre ; la fraction hors cadre
// est appliquée aux pixels de son rectangle cuit (toutes poses côte à côte, même échelle).
//
// Purement visuel : golden non concerné.

namespace Symbiose
{
	internal static class PrecuissonPlantes
	{
		internal readonly record struct Releve(
			long Alloue, long Occupe, int Partagees, int Dediees, long DedieesOctets,
			int Reserve, long ReserveOctets, long PlanchesOctets, int Planches,
			int Cuites, long PxCuits, long PxHorsEcran);

		/// <summary>Relevé maintenant. Parcourt les plantes cuisables (une fois par fenêtre
		/// ~1 s au plus, ou au rapport) : coût négligeable devant une image.</summary>
		internal static Releve Lire()
		{
			var (alloue, occupe, part, ded, dedOct, res, resOct) = AtlasPages.Etat();
			int cuites = 0;
			long px = 0, hors = 0;
			foreach (var p in BakeQueue.All)
			{
				if (!Godot.GodotObject.IsInstanceValid(p) || !p.HasBakedImage) continue;
				long n = p.Baker.PixelsAffiches;
				cuites++;
				px += n;
				hors += (long)(n * FractionHorsEcran(p));
			}
			return new Releve(alloue, occupe, part, ded, dedOct, res, resOct,
				SplatPlanches.OctetsCharges, SplatPlanches.NbEnMemoire, cuites, px, hors);
		}

		/// <summary>Une ligne lisible du relevé (Mo, comptes, %).</summary>
		internal static string Ligne(Releve r)
		{
			string Mo(long o) => PrecuissonFamilles.Mo(o);
			double remplissage = r.Alloue > 0 ? 100.0 * r.Occupe / r.Alloue : 0;
			double horsPct = r.PxCuits > 0 ? 100.0 * r.PxHorsEcran / r.PxCuits : 0;
			return $"{r.Partagees} pages partagées {Mo(r.Alloue)} allouées / {Mo(r.Occupe)} occupées "
				+ $"({remplissage:F0} %) · {r.Dediees} dédiées {Mo(r.DedieesOctets)} "
				+ $"· réserve {r.Reserve} {Mo(r.ReserveOctets)} · {r.Planches} planches {Mo(r.PlanchesOctets)} "
				+ $"· {r.Cuites} plantes cuites, {Mo(4 * r.PxCuits)} de rectangles dont {horsPct:F0} % hors écran";
		}

		// Fraction [0,1] de l'emprise projetée hors du cadre du viewport monde.
		private static double FractionHorsEcran(PlantRenderer p)
		{
			Godot.Rect2 vp = p.GetViewportRect();
			Godot.Rect2 e = p.EmpriseCanvas;
			var locale = new Godot.Rect2(e.Position - p.Position, e.Size);
			Godot.Rect2 r = p.GetGlobalTransformWithCanvas() * locale;
			double aire = (double)r.Size.X * r.Size.Y;
			if (aire <= 0) return r.Intersects(vp, includeBorders: true) ? 0 : 1;
			Godot.Rect2 vu = r.Intersection(vp);
			return 1.0 - System.Math.Clamp((double)vu.Size.X * vu.Size.Y / aire, 0, 1);
		}
	}
}
