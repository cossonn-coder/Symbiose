// SYMBIOSE — ParoisTrou.Racines.cs (partial de ParoisTrou, LIRE SOUS TERRE ④, EX-43)
// Ce qui TRAVERSE les parois : les racines des plantes voisines et les réseaux de champignons.
//
// 📖 Racines — chaque plante a son faisceau, tracé d'un seul tenant : une racine part de la surface
// (ou du côté de sa plante), descend, et s'arrête dans le dernier étage où la plante en a assez.
// Leur nombre à chaque étage suit la densité du pont, arrondie AU PLUS PROCHE : une herbe qui n'a
// presque rien au fond n'y montre rien. Le bois est épais et brun, l'herbe fine et pâle.
//
// 📖 Le côté — les deux parois se déplient en un ruban, du coin gauche au coin droit. L'angle sous
// lequel on voit la plante depuis le trou donne la place sur ce ruban : derrière la paroi gauche,
// ses racines sortent au milieu de cette paroi ; de notre côté, elles entrent par le bord.
//
// 📖 Fils — les mêmes éventails et les mêmes teintes que ceux que la bêche tranche
// (FilsCoupes.cs), dans la bande du haut seulement. Le parasite n'est pas un fil : c'est un cordon
// noir, long et peu ramifié.
//
// Chaque racine a son propre dé (plante + rang) : quand la densité change, les racines déjà là ne
// bougent pas, il en vient ou il en part.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class ParoisTrou
	{
		// Racines d'une plante de densité 1 (la moyenne de ses parcelles), par étage.
		private static readonly float[] RacinesParDensite = { 5f, 4f, 4f };
		private const int RacinesMax = 12;
		private const int FilsPleins = 30, FilsParEventail = 4;   // comme FilsCoupes
		private const int CordonsPleins = 8;

		private void PeindreRacines()
		{
			// Une plante peut être à plusieurs étages : on réunit d'abord ses trois densités.
			var plantes = new Dictionary<string, (RacinesVues P, int[] N)>();
			for (int e = 0; e < 3; e++)
				foreach (var p in _coupe.Etages[e].Racines)
				{
					if (!plantes.TryGetValue(p.Cle, out var v)) plantes[p.Cle] = v = (p, new int[3]);
					v.N[e] = Mathf.Min(RacinesMax, Mathf.RoundToInt(p.Densite * RacinesParDensite[e]));
				}
			// Les herbes d'abord : le bois, plus gros, passe devant.
			foreach (bool ligneux in new[] { false, true })
				foreach (var (cle, (p, n)) in plantes)
					if (p.Ligneux == ligneux)
						for (int i = 0; i < Mathf.Max(n[0], Mathf.Max(n[1], n[2])); i++)
							Racine(p, n, i, TracesSolMotifs.Hash($"{_graine}|{cle}|{i}"));
		}

		private void Racine(RacinesVues p, int[] n, int rang, uint graine)
		{
			var d = new TracesSolMotifs.Des(graine);
			d.Suivant();   // le premier tirage d'un xorshift suit de trop près sa graine
			int debut = rang < n[0] ? 0 : rang < n[1] ? 1 : 2;
			int fin = rang < n[2] ? 2 : rang < n[1] ? 1 : 0;
			float hautDebut = debut == 0 ? 0f : Bas[debut - 1], hautFin = fin == 0 ? 0f : Bas[fin - 1];
			float dFin = Mathf.Lerp(hautFin, Bas[fin], 0.35f + 0.55f * d.Suivant());
			float cote = Cote(p.Vers), s0, d0;
			bool parLeBord = Mathf.Abs(cote) >= 1f;
			if (parLeBord)
			{
				d0 = Mathf.Lerp(hautDebut, Bas[debut], 0.08f + 0.85f * d.Suivant());
				s0 = cote * LargeurVue(d0);
			}
			else
			{
				d0 = debut == 0 ? 0f : hautDebut + 0.3f;
				s0 = Mathf.Clamp(cote * DemiL + d.Pm(3f), -DemiL * 0.95f, DemiL * 0.95f);
			}
			// Elle s'éloigne de sa plante, sans sortir de ce qu'on voit de la paroi.
			float portee = parLeBord ? -cote * (3f + 14f * d.Suivant()) : d.Pm(7f);
			float sFin = Mathf.Clamp(s0 + portee, -LargeurVue(dFin) * 0.85f, LargeurVue(dFin) * 0.85f);
			float phase = d.Suivant() * Mathf.Tau, ampleur = 0.35f + 0.45f * d.Suivant();
			Vector2 Point(float t) => new(
				Mathf.Lerp(s0, sFin, parLeBord ? t : t * t) + ampleur * Mathf.Sin(phase + t * 9f) * t,
				Mathf.Lerp(d0, dFin, parLeBord ? t * t : t) + ampleur * 0.5f * Mathf.Sin(phase + t * 7f) * t);
			bool Permis(int e) => e is >= 0 and < 3 && rang < n[e];
			float gros = p.Ligneux ? 0.42f + 0.28f * d.Suivant() : 0f;
			// Les radicelles sous le tronc commun, puis le tronc.
			for (int b = 0; b < 3; b++)
			{
				float t0 = 0.3f + 0.22f * b + 0.1f * d.Suivant(), sens = d.Suivant() < 0.5f ? -1f : 1f;
				Vector2 a = Point(t0), bout = a + new Vector2(sens * (0.7f + 1.5f * d.Suivant()), 0.7f + 1.3f * d.Suivant());
				Trait(t => new Vector2(Mathf.Lerp(a.X, bout.X, Mathf.Sqrt(t)), Mathf.Lerp(a.Y, bout.Y, t)), 0f, 0f, p.Ligneux, Permis);
			}
			Trait(Point, gros, gros * 0.3f, p.Ligneux, Permis);
		}

		// Demi-largeur de paroi encore visible à la profondeur d (le bord de devant cache le reste).
		private static float LargeurVue(float d) => DemiL * Mathf.Max(0f, 1f - d / (2f * DemiH));

		// Place de la plante sur le ruban des deux parois : −1 = bord gauche, 0 = coin du fond,
		// +1 = bord droit. La vue tourne : on passe donc par l'écran, qui tourne avec elle.
		private static float Cote(Vector2 vers)
		{
			Vector2 e = WorldView.WorldToScreenOffset(vers.X, vers.Y);
			if (Mathf.Abs(vers.X) <= DemiPlotCm && Mathf.Abs(vers.Y) <= DemiPlotCm)
				return e.X / DemiL * 0.9f;   // sur la parcelle : à l'aplomb de son pied
			float angle = Mathf.Atan2(e.X / WorldView.PxPerCmX, -e.Y / WorldView.PxPerCmY);
			return Mathf.Clamp(angle / (Mathf.Pi / 2f), -1f, 1f);
		}

		// Un trait de paroi, large de `gros0` px au départ et `gros1` au bout (0 = un pixel), souligné
		// d'une ombre : il se détache aussi bien d'un sable clair que d'une argile sombre.
		private void Trait(System.Func<float, Vector2> point, float gros0, float gros1, bool bois, System.Func<int, bool> permis)
		{
			float longueur = 0f;
			for (int k = 0; k < 16; k++) longueur += point(k / 16f).DistanceTo(point((k + 1) / 16f));
			int pas = Mathf.Max(2, Mathf.CeilToInt(longueur * _grain * 1.6f));
			foreach (bool ombre in new[] { true, false })
				for (int k = 0; k <= pas; k++)
				{
					float t = k / (float)pas;
					Vector2 p = point(t);
					Vector2I c = Pixel(p.X, p.Y);
					int l = Mathf.Max(1, Mathf.RoundToInt(Mathf.Lerp(gros0, gros1, t) * _grain));
					for (int y = 0; y < l; y++)
						for (int x = 0; x < l; x++)
						{
							Vector2I q = c + new Vector2I(x - l / 2, y - l / 2 + (ombre ? 1 : 0));
							int e = Bande(q);
							if (e == Dehors || !permis(e)) continue;
							Color col = TeinteRacine(e, bois);
							Poser(q, ombre ? Teinte(Mathf.Min(e, 2)).Darkened(0.5f)
								: l > 2 && y == l - 1 ? col.Darkened(0.25f) : col);
						}
				}
		}

		// Pâle dans une terre sombre ; brune dans un sable sec, trop clair pour qu'on l'y voie.
		private Color TeinteRacine(int e, bool bois)
		{
			bool clair = _coupe.Etages[e].Terre == "sable" && _coupe.Etages[e].Eau < 0.5f;
			return clair ? Palette16.RacineSurSable : bois ? Palette16.RacineBois : Palette16.RacineHerbe;
		}

		private void PeindreFils()
		{
			bool Haut(int e) => e == 0;
			var d = new TracesSolMotifs.Des(TracesSolMotifs.Hash($"{_graine}|fils"));
			d.Suivant();
			int fils = Mathf.RoundToInt(FilsPleins * Mathf.Clamp(_coupe.FilsBlancs, 0f, 1f));
			Vector2 noeud = Vector2.Zero;
			float cap = 0f;
			for (int i = 0; i < fils; i++)
			{
				int j = i % FilsParEventail;
				if (j == 0)
				{
					float p = 0.8f + d.Suivant() * (Bas[0] - 2f);
					noeud = new Vector2(d.Pm(LargeurVue(p) * 0.9f), p);
					cap = d.Suivant() * Mathf.Tau;
				}
				Fil(noeud, cap + (j - 1.5f) * 0.8f, 7, 0.8f, 0,
					j == 2 ? Palette16.FilTerreux : Palette16.FilBlanc, ref d, Haut);
			}
			int cordons = Mathf.RoundToInt(CordonsPleins * Mathf.Clamp(_coupe.Parasite, 0f, 1f));
			for (int i = 0; i < cordons; i++)
			{
				float p = 1f + d.Suivant() * (Bas[0] - 2f), sens = d.Suivant() < 0.5f ? 0f : Mathf.Pi;
				Fil(new Vector2(d.Pm(LargeurVue(p)), p), sens + d.Pm(0.4f), 12, 1f, Mathf.Max(1, Mathf.RoundToInt(_grain * 0.3f)), Palette16.CordonNoir, ref d, Haut);
			}
		}

		// Une ligne brisée qui serpente (tracé de FilsCoupes), `epais` = pixels de plus en largeur.
		private void Fil(Vector2 p, float cap, int troncons, float pasPx, int epais, Color col,
			ref TracesSolMotifs.Des d, System.Func<int, bool> permis)
		{
			for (int k = 0; k < troncons; k++)
			{
				cap += d.Pm(0.6f);
				Vector2 a = p, b = p + new Vector2(Mathf.Cos(cap), Mathf.Sin(cap)) * pasPx * (0.7f + 0.6f * d.Suivant());
				int pas = Mathf.CeilToInt(a.DistanceTo(b) * _grain * 1.6f);
				for (int i = 0; i <= pas; i++)
				{
					Vector2 m = a.Lerp(b, i / (float)pas);
					Vector2I c = Pixel(m.X, m.Y);
					for (int y = 0; y <= epais; y++)
						// Un cordon luit sur le dessus : sans ce reflet, il se perdrait dans une terre mouillée.
						if (permis(Bande(c + new Vector2I(0, y))))
							Poser(c + new Vector2I(0, y), epais > 0 && y == 0 ? Palette16.CordonReflet : col);
				}
				p = b;
			}
		}
	}
}
