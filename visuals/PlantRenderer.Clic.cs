// SYMBIOSE — PlantRenderer.Clic.cs (partial de PlantRenderer, PALETTE & TIROIR ③)
// LE CLIC SUR UNE PLANTE : « le curseur touche-t-il ce qui est dessiné ? ». Sorti de
// PlantRenderer.cs le 2026-11-13 (le fichier passait 300 lignes de code avec le
// correctif D118 c) : un concept, un fichier. Sert la priorité de clic plante >
// maison (WorldView.PointeUnePlante) et la visée d'un port (WorldView.FindPortSous).
// Voisins : HampeSous (Ports.cs), Couronne (Paliers.cs), FindSegmentNear
// (PlantRenderer.cs — la visée d'UNE branche pour tailler).

using Godot;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		// D118 (c), cause isolée au banc `-M` (verger_mur, 2026-11-13) : la couronne d'un
		// ARBRE est une ellipse posée HAUT (centre aux deux tiers de la hauteur) — le tronc
		// et les charpentières basses sont dessinés mais HORS de l'ellipse. Cliquer le
		// tronc d'un arbre devant la maison n'était donc « pas une plante » → le clic
		// partait à la maison. On teste maintenant le bois DESSINÉ, avec la géométrie
		// exacte de DrawSegments (même Iso, comme FindSegmentNear), collet compris.
		// Réservé aux plantes SANS fiche de port : celles-là dessinent leurs segments ;
		// une herbacée à fiche dessine un port, ses segments ne sont pas à l'écran.
		private bool BoisSous(Vector2 local)
		{
			if (FicheDeLaPlante != null) return false;
			Vector3 collet = _structure.ColletCm;
			float marge = 4f / WorldView.CurrentZoom;          // 4 px d'écran de tolérance
			for (int i = 0; i < _structure.Segments.Count; i++)
			{
				var s = _structure.Segments[i];
				float demi = s.ThicknessCm * WorldView.PxPerCmX * WoodWidthFactor / 2f;
				if (DistanceAuBois(i, local, collet) <= demi + marge)   // courbe du tube (BOIS & ARBRES ①)
					return true;
			}
			return false;
		}

		/// <summary>GESTES DE MAIN ③ (D165) : la POINTE de jeune pousse (segment `IsApex`) la plus
		/// proche du curseur, à n'importe quelle distance, ou −1 (pas de squelette, ou pas
		/// d'apex). C'est ce que la vue ALLUME pour pincer — le bourgeon est invisible, la pointe
		/// non. Elle ne juge pas la lignification : le moteur s'aimante à l'apex TENDRE et
		/// refuse « borne » s'il n'y en a pas (la vue montre, le moteur décide).</summary>
		public int ApexPres(Vector2 canvasPos)
		{
			if (_structure == null || _structure.Segments.Count < 2) return -1;
			Vector2 local = ToLocal(canvasPos);
			Vector3 collet = _structure.ColletCm;
			int best = -1;
			float bestD = float.MaxValue;
			for (int i = 1; i < _structure.Segments.Count; i++)   // 0 = collet, jamais une pointe
			{
				if (!_structure.Segments[i].IsApex) continue;
				float d = DistanceAuBois(i, local, collet);
				if (d < bestD) { bestD = d; best = i; }
			}
			return best;
		}

		/// <summary>Le curseur (canvas) touche-t-il le corps visible de la plante ?
		/// Test de l'ellipse de couronne des paliers bas (Couronne, D106 T5 — même
		/// géométrie que la tache / le port dessinés) → forgiving, cohérent à tout
		/// zoom. Sert la priorité de clic plante > maison (WorldView.PointeUnePlante).
		/// NB T5 : l'ancienne silhouette lisait CanopyRadiusCm, que le snapshot ne
		/// porte pas (0) → ellipse vide, le test rendait toujours faux.</summary>
		public bool ContientCurseur(Vector2 canvasPos)
		{
			if (_structure == null) return false;
			Vector2 local = ToLocal(canvasPos);
			if (HampeSous(local)) return true;   // un port se vise aussi à sa hampe (Ports.cs)
			if (BoisSous(local)) return true;    // un ligneux se vise aussi à son bois (D118 c)
			var (center, rx, ry) = Couronne();   // PlantRenderer.Paliers.cs (T5)
			if (rx <= 0f || ry <= 0f) return false;
			Vector2 d = local - center;
			return d.X * d.X / (rx * rx) + d.Y * d.Y / (ry * ry) <= 1f;  // dans l'ellipse
		}
	}
}
