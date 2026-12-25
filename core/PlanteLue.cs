// SYMBIOSE — PlanteLue.cs (sprint FLUIDITÉ AN 2 ④ — lecture des plantes hors fil principal)
// Une plante du snapshot, LUE une fois en données C# pures : structure, symptômes,
// vitalité, strate… Tout ce que `MajPlante` (world/WorldView.Snapshot.cs) lisait
// dans le dictionnaire Godot sur le fil principal, ~1 ms/plante mesuré sur la VM.
//
// Où ça tourne : `SemaineRecue.Lire` est appelé DANS la tâche du step (thread du
// pool), juste après le parse JSON du pont. Le fil principal ne fait plus que
// poser des valeurs prêtes sur les nœuds.
//
// 📖 Pédagogie (règle de thread Godot, vue de l'embarqué) : l'arbre de scène est
// comme un périphérique partagé SANS verrou — seul le fil principal y touche. Ici
// on ne lit QUE le dictionnaire que la tâche vient elle-même de parser (personne
// d'autre ne le voit encore) et on fabrique des objets .NET ordinaires : aucun
// nœud, aucun état de WorldView, aucun appel RenderingServer. C'est l'équivalent
// d'une ISR qui remplit un tampon privé, consommé ensuite par la boucle principale.

using System.Collections.Generic;
using System.Globalization;
using GArray = Godot.Collections.Array;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public sealed class PlanteLue
	{
		public string Key, Tile, Species, Name, Tag;
		public float X, Y;
		public int NSegs;
		public bool Dead;
		public PlantStructure Structure;
		public string StadeMort, SupportKind, Strate, Silhouette;
		public float SupportHauteurCm, SupportDxCm, SupportDyCm;   // appui du haricot (FORMES ⑥, 0.6.8)
		public float Vitalite = 1f, Abri = 1f;
		public float Reserves = -1f;   // bilan carbone (⑥, 0.6.21) ; < 0 = absent (pont ancien)
		public string CauseBilan;      // ce qui mine la plante (stress au bilan ⑤, 0.6.24) ; null = rien
		public bool SoifFond;          // soif, et plus d'eau en bas non plus (trois profondeurs ⑥, 0.6.52)
		public string CausePourpre;    // « froid » ou « pauvre » (nourriture et racines ⑤, 0.6.55) ; null = pas pourpre
		public bool SaisonFroide;      // lue en automne ou en hiver : le pourpre cède à l'endurcissement
		public float RacinesCoupees;   // chevelu perdu au repiquage, pas encore refait (départ ⑥, 0.6.25)
		public bool Emitteur = true;
		// Niche thermique (pont 0.6.18-0.6.19) : posture ∈ [−1, 1], palier (null = étalé),
		// plage vivable en °C pour le survol G (null si absente ; NaN = valeur nulle).
		public float Posture;
		public string PalierTh;
		public float[] Plage;
		// Lignée vécue (pont 0.6.20, D139 caractères ⑤) : [fec, donne, auto], survol G.
		public float[] Fecondation;
		// Signes des caractères (pont 0.6.20, D139 caractères ⑥) : constants (null = ancien
		// serveur ou plante morte), rejets au pied ∈ [0, 1], fleurs fanées sans graines.
		public SignesCaracteres Signes;
		public float Rejets;
		public bool SansGraines;
		public readonly List<(string Cause, float Intensite)> Symptomes = new();

		// Clé stable d'une plante = tuile + espèce + position. Culture INVARIANTE :
		// la clé est fabriquée sur deux fils (pool et principal) qui n'ont pas
		// forcément la même culture courante → « 12,3 » ≠ « 12.3 » casserait le diff.
		public static string Cle(string tile, string species, double x, double y) =>
			string.Create(CultureInfo.InvariantCulture, $"{tile}|{species}|{x:F1}|{y:F1}");

		/// <summary>Lit la plante `p` (lecture seule, aucun nœud touché), `saison` = celle de
		/// son snapshot. Une plante sans segments (germination) ne lit que l'identité : rien
		/// à dessiner.</summary>
		public static PlanteLue Lire(GDict p, string saison)
		{
			var l = new PlanteLue
			{
				Tile = LectureSnap.S(p, "tile"),
				Species = LectureSnap.S(p, "species"),
				Name = LectureSnap.S(p, "name"),
				SaisonFroide = saison is "automne" or "hiver",
			};
			double x = LectureSnap.D(p, "x_cm"), y = LectureSnap.D(p, "y_cm");
			l.X = (float)x;
			l.Y = (float)y;
			l.Key = Cle(l.Tile, l.Species, x, y);
			if (LectureSnap.A(p, "segs_lus"))   // pont en delta (0.6.0, core/PontDelta.cs)
				l.NSegs = StructureLoader.SegsLus(p).Length / PontDelta.Pas;
			else
				using (var segs = LectureSnap.Tab(p, "segments")) l.NSegs = segs.Count;
			l.Dead = LectureSnap.A(p, "dead") && LectureSnap.B(p, "dead");
			if (l.NSegs == 0) return l;

			l.Structure = StructureLoader.FromSnapshot(p);
			// Nom AFFICHÉ (D141) : `name` = nom français du catalogue ; `Species` (nom de
			// classe) reste l'identifiant. Repli sur l'identifiant si pont ancien.
			l.Tag = $"{(l.Name.Length > 0 ? l.Name : l.Species)} · {LectureSnap.S(p, "stage_name")}";
			// Lectures TOLÉRANTES (clé absente = snapshot ancien → défaut neutre),
			// historique des clés dans MajPlante.
			if (l.Dead) l.StadeMort = LectureSnap.S(p, "stade_mort");
			if (LectureSnap.A(p, "leaf_symptoms"))
				using (var syms = LectureSnap.Tab(p, "leaf_symptoms"))
					LireSymptomes(syms, l.Symptomes);
			if (LectureSnap.A(p, "vitalite")) l.Vitalite = LectureSnap.F(p, "vitalite");
			if (LectureSnap.A(p, "reserves")) l.Reserves = LectureSnap.F(p, "reserves");
			l.CauseBilan = ChaineOuNull(p, "cause_bilan");
			l.SoifFond = LectureSnap.A(p, "soif_fond") && LectureSnap.B(p, "soif_fond");
			l.CausePourpre = ChaineOuNull(p, "cause_pourpre");
			l.RacinesCoupees = LireRacinesCoupees(p);
			if (LectureSnap.A(p, "support"))
				using (var sup = LectureSnap.Dico(p, "support"))
				{
					l.SupportKind = LectureSnap.S(sup, "type");
					l.SupportHauteurCm = LectureSnap.F(sup, "height_cm");
					if (LectureSnap.A(sup, "dx_cm"))
					{
						l.SupportDxCm = LectureSnap.F(sup, "dx_cm");
						l.SupportDyCm = LectureSnap.F(sup, "dy_cm");
					}
				}
			if (LectureSnap.A(p, "strate")) l.Strate = LectureSnap.S(p, "strate");
			if (LectureSnap.A(p, "silhouette")) l.Silhouette = LectureSnap.S(p, "silhouette");
			if (LectureSnap.A(p, "emitteur")) l.Emitteur = LectureSnap.B(p, "emitteur");
			if (LectureSnap.A(p, "abri")) l.Abri = LectureSnap.F(p, "abri");
			if (LectureSnap.A(p, "posture_thermique")) l.Posture = LectureSnap.F(p, "posture_thermique");
			l.PalierTh = ChaineOuNull(p, "palier_thermique");
			if (LectureSnap.A(p, "plage_thermique"))
				using (var pl = LectureSnap.Dico(p, "plage_thermique")) l.Plage = LirePlage(pl);
			if (LectureSnap.A(p, "fecondation"))
				using (var fc = LectureSnap.Dico(p, "fecondation")) l.Fecondation = LireFecondation(fc);
			if (LectureSnap.A(p, "signes_car"))
				using (var sc = LectureSnap.Dico(p, "signes_car")) l.Signes = SignesCaracteres.Lire(sc);
			if (LectureSnap.A(p, "rejets")) l.Rejets = LectureSnap.F(p, "rejets");
			l.SansGraines = LectureSnap.A(p, "sans_graines") && LectureSnap.B(p, "sans_graines");
			return l;
		}

		// Ordre de `PlantRenderer.PlageThermique` : limites puis températures vécues.
		private static readonly string[] ClesPlage = { "gel", "froid", "chaud", "brulure", "nuit", "feuille" };

		/// <summary>Plage vivable du pont (`plage_thermique`) en °C ; null JSON → NaN.</summary>
		public static float[] LirePlage(GDict d)
		{
			var v = new float[ClesPlage.Length];
			for (int i = 0; i < v.Length; i++)
			{
				string k = ClesPlage[i];
				v[i] = float.NaN;
				if (!LectureSnap.A(d, k)) continue;
				using Godot.Variant x = d[LectureSnap.Cle(k)];
				if (x.VariantType != Godot.Variant.Type.Nil) v[i] = (float)x.AsDouble();
			}
			return v;
		}

		/// <summary>Lignée vécue du pont (`fecondation` = {fec, donne, auto}) → float[3].</summary>
		public static float[] LireFecondation(GDict d) => new[]
		{
			LectureSnap.F(d, "fec"), LectureSnap.F(d, "donne"), LectureSnap.F(d, "auto"),
		};

		/// <summary>Choc de repiquage (`memoires.racines_coupees`, pont 0.6.25) ∈ [0, 1] ;
		/// 0 si absent (pont ancien, plante jamais repiquée).</summary>
		public static float LireRacinesCoupees(GDict p)
		{
			if (!LectureSnap.A(p, "memoires")) return 0f;
			using var m = LectureSnap.Dico(p, "memoires");
			return LectureSnap.A(m, "racines_coupees") ? LectureSnap.F(m, "racines_coupees") : 0f;
		}

		/// <summary>Chaîne sous `k`, ou null si la clé manque ou vaut null (JSON).</summary>
		public static string ChaineOuNull(GDict d, string k)
		{
			if (!LectureSnap.A(d, k)) return null;
			using Godot.Variant x = d[LectureSnap.Cle(k)];
			return x.VariantType == Godot.Variant.Type.Nil ? null : x.AsString();
		}

		/// <summary>Liste `leaf_symptoms` ({cause, intensity}) → couples C#.</summary>
		public static void LireSymptomes(GArray syms, List<(string, float)> dest)
		{
			for (int i = 0; i < syms.Count; i++)
			{
				using var d = LectureSnap.Dico(syms, i);
				dest.Add((LectureSnap.S(d, "cause"), LectureSnap.F(d, "intensity")));
			}
		}
	}

	/// <summary>Résultat d'un step : le snapshot parsé + ses plantes déjà lues
	/// (même indice que `snap["plants"]`). Construit sur le thread du pool.</summary>
	public sealed class SemaineRecue
	{
		public GDict Snap;
		public PlanteLue[] Plantes;
		public double LectureMs;   // temps de lecture des plantes (thread du pool, banc)

		public static SemaineRecue Lire(GDict snap)
		{
			if (snap == null) return null;
			long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
			var r = new SemaineRecue { Snap = snap };
			if (LectureSnap.A(snap, "plants"))
				using (var arr = LectureSnap.Tab(snap, "plants"))
				{
					r.Plantes = new PlanteLue[arr.Count];
					string saison = LectureSnap.S(snap, "season");
					for (int i = 0; i < arr.Count; i++)
						using (var p = LectureSnap.Dico(arr, i)) r.Plantes[i] = PlanteLue.Lire(p, saison);
				}
			r.LectureMs = System.Diagnostics.Stopwatch.GetElapsedTime(t0).TotalMilliseconds;
			return r;
		}
	}
}
