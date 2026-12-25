// SYMBIOSE — FilsCoupes.cs (sprint RÉSEAUX FONGIQUES ⑤, EX-26)
// Les FILS BLANCS d'une motte qu'on vient de retourner : le réseau de champignons que la
// bêche a tranché, visible un instant, là où il vivait. Un nœud par coup de bêche ; il se
// dessine, s'efface et se libère seul au bout de `Duree` secondes.
//
// 📖 Pédagogie — pourquoi pas une trace du sol (TracesSolLayer) ? Une trace est un ÉTAT :
// le moteur la garde six semaines et la vue la relit à chaque snapshot. Les fils, eux, sont
// un ÉVÉNEMENT : l'air et la lumière les dessèchent, il n'en reste rien. Le moteur dit
// combien il en a coupé (`reseau_coupe`, une seule fois, dans la réponse du geste) ; la vue
// montre ce nombre puis l'oublie. Rien de coupé → rien de dessiné.
//
// 📖 Forme — un réseau ne pousse pas en brins épars mais en ÉVENTAILS : plusieurs fils
// partent d'un même point et se ramifient. Le nombre de fils suit `reseau_coupe` ; leur
// tracé vient d'un dé déterministe (même parcelle → même dessin, philo #3).
//
// Grain : chaque pixel est calé sur la grille des pièces du sol (1 / ZoomDensite), donc ni
// flou ni demi-pixel, et le même grain que la motte dessous. Le temps avance par pas de
// 1/12 s : douze images par seconde, comme une animation 16 bits, et douze redessins au plus.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class FilsCoupes : Node2D
	{
		public const float Duree = 2f;              // s : apparition, tenue, effacement
		private const float Sortie = 0.25f;         // s : les fils se tendent quand la motte s'ouvre
		private const float DebutFin = 1.3f;        // s : le premier fil commence à disparaître
		private const float Retrait = 0.4f;         // s : un fil met ce temps à disparaître
		private const float Pas = 1f / 12f;
		private const float MinZoom = 1f;           // comme les traces : sous ×1, trop petit
		// Fils d'un réseau plein. À l'ouverture d'un jardin (0,3), il en reste neuf. Arrondi au
		// plus proche : une terre bêchée la semaine d'avant (moins de 0,02) n'en montre aucun.
		private const int FilsPleins = 30;
		private const int FilsParEventail = 4;
		private const float DemiPlotCm = 21f;       // on reste dans la terre retournée
		private const float RayonNoeudsCm = 17f;    // les éventails partent de là-dedans
		private const float AngleOr = 2.39996f;     // tournesol : chaque nœud loin des précédents

		private sealed class Fil
		{
			public readonly List<Vector2> Points = new();   // cm MONDE autour du centre du plot
			public Color Couleur;
			public float Fin;                               // s : début de son retrait
		}

		private readonly List<Fil> _fils = new(), _branches = new();
		private readonly LotTriangles _lot = new();
		private readonly HashSet<Vector2I> _peints = new();   // un pixel n'est posé qu'une fois
		private float _xCm, _yCm, _relief;
		private int _pasVu = -1;

		/// <summary>Âge en secondes (lu par le banc de capture).</summary>
		public float Age { get; private set; }
		/// <summary>Nombre de fils dessinés, 0 si rien n'a été coupé.</summary>
		public int Nombre => _fils.Count;

		/// <summary>`coupe` ∈ [0, 1] : part du réseau tranchée. Centre du plot en cm MONDE,
		/// `reliefPx` = hauteur du sol à cet endroit (px vers le haut).</summary>
		public static FilsCoupes Creer(float coupe, float xCm, float yCm, float reliefPx, uint graine)
		{
			var n = new FilsCoupes { _xCm = xCm, _yCm = yCm, _relief = reliefPx };
			n.Semer(Mathf.RoundToInt(FilsPleins * Mathf.Clamp(coupe, 0f, 1f)), graine);
			return n;
		}

		private void Semer(int nombre, uint graine)
		{
			var d = new TracesSolMotifs.Des(graine);
			int eventails = (nombre + FilsParEventail - 1) / FilsParEventail;
			float tour = d.Suivant() * Mathf.Tau;
			for (int i = 0; i < nombre; i++)
			{
				// Un fil à chaque éventail tour à tour : k = lequel, j = combien il en a déjà.
				int k = i % eventails, j = i / eventails;
				float a = tour + k * AngleOr;
				Vector2 noeud = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * RayonNoeudsCm * Mathf.Sqrt((k + 0.5f) / eventails);
				float cap = a * 3f + (j - (FilsParEventail - 1) / 2f) * 0.8f;   // l'éventail s'ouvre
				var fil = new Fil
				{
					Couleur = j == 2 ? Palette16.FilTerreux : Palette16.FilBlanc,
					Fin = DebutFin + d.Suivant() * (Duree - DebutFin - Retrait),
				};
				Tracer(fil.Points, noeud, cap + d.Pm(0.2f), 6 + (int)(d.Suivant() * 4f), ref d);
				_fils.Add(fil);
				// Une ramification, plus courte, part du milieu du fil.
				var branche = new Fil { Couleur = fil.Couleur, Fin = fil.Fin };
				Tracer(branche.Points, fil.Points[fil.Points.Count / 2],
					cap + (d.Suivant() < 0.5f ? -0.9f : 0.9f), 3 + (int)(d.Suivant() * 2f), ref d);
				_branches.Add(branche);
			}
		}

		// Une ligne brisée qui serpente, tenue dans la terre retournée.
		private static void Tracer(List<Vector2> pts, Vector2 p, float cap, int troncons, ref TracesSolMotifs.Des d)
		{
			var bord = new Vector2(DemiPlotCm, DemiPlotCm);
			pts.Add(p);
			for (int k = 0; k < troncons; k++)
			{
				cap += d.Pm(0.6f);
				p = (p + new Vector2(Mathf.Cos(cap), Mathf.Sin(cap)) * (1.5f + 1.3f * d.Suivant())).Clamp(-bord, bord);
				pts.Add(p);
			}
		}

		public override void _Process(double delta)
		{
			Age += (float)delta;
			if (Age >= Duree) { QueueFree(); return; }
			int pas = (int)(Age / Pas);
			if (pas == _pasVu) return;
			_pasVu = pas;
			QueueRedraw();
		}

		public override void _Draw()
		{
			_lot.Vider();
			_peints.Clear();
			if (WorldView.CurrentZoom < MinZoom) return;
			// Même matière que la motte (TracesSolLayer) : la palette indexée éclaire et teinte
			// les fils comme la terre, le soir comme à midi. Pièces coupées → couleur nue.
			var jeu = TracesSolMotifs.JeuDuPalier();
			Material = jeu != null ? PiecesSol.Materiau : null;
			_lot.Encodeur = jeu != null ? PiecesSol.EncoderAplat : null;
			float t = Mathf.Max(0, _pasVu) * Pas;
			foreach (var f in _fils) Peindre(f, t);
			foreach (var f in _branches) Peindre(f, t);
			_lot.Dessiner(this, jeu?.Tex);
		}

		// Le fil se tend depuis son nœud, tient, puis se retire vers lui.
		private void Peindre(Fil f, float t)
		{
			float part = Mathf.Min(t / Sortie, 1f - (t - f.Fin) / Retrait);
			if (part <= 0f) return;
			float grain = Mathf.Max(1f, WorldView.ZoomDensite);
			Vector2 centre = WorldView.WorldToScreen(_xCm, _yCm) - new Vector2(0f, _relief);
			Vector2I Texel(Vector2 cm) =>
				(Vector2I)((centre + WorldView.WorldToScreenOffset(cm.X, cm.Y)) * grain).Floor();
			float reste = Mathf.Min(part, 1f) * (f.Points.Count - 1);   // en tronçons
			for (int k = 0; k + 1 < f.Points.Count && reste > 0f; k++, reste -= 1f)
				Ligne(Texel(f.Points[k]), Texel(f.Points[k].Lerp(f.Points[k + 1], Mathf.Min(1f, reste))), grain, f.Couleur);
		}

		// Trait d'un pixel d'épaisseur, pixel par pixel (Bresenham) : c'est ce qui garde le
		// crénelage net du pixel-art, là où un trait vectoriel tomberait entre deux grains.
		private void Ligne(Vector2I a, Vector2I b, float grain, Color col)
		{
			int dx = Mathf.Abs(b.X - a.X), dy = -Mathf.Abs(b.Y - a.Y);
			int sx = a.X < b.X ? 1 : -1, sy = a.Y < b.Y ? 1 : -1, err = dx + dy;
			while (true)
			{
				if (_peints.Add(a))
				{
					Vector2 o = (Vector2)a / grain;
					float c = 1f / grain;
					_lot.PolygoneConvexe(new[] { o, o + new Vector2(c, 0f), o + new Vector2(c, c), o + new Vector2(0f, c) }, col);
				}
				if (a == b) return;
				int e2 = 2 * err;
				if (e2 >= dy) { err += dy; a.X += sx; }
				if (e2 <= dx) { err += dx; a.Y += sy; }
			}
		}
	}
}
