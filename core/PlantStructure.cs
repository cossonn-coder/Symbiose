// SYMBIOSE — PlantStructure.cs
// Miroir C# de la structure de croissance procédurale (tronçon 4 du sprint
// Croissance). C# est ici un CONSOMMATEUR PASSIF : zéro logique écologique,
// zéro RNG. Le moteur de croissance vit UNIQUEMENT en Python (source de vérité,
// data/code/sim/growth.py). Python EXPORTE la structure déjà calculée en JSON
// (tools/export_structure.py) ; ce fichier la LIT et la rend disponible au
// renderer (visuals/PlantRenderer.cs).
//
// Ne PAS confondre avec core/PlantData.cs : celui-là modélise la plante à
// l'ANCIEN modèle (offsets de plots, hérité d'avant la croissance procédurale)
// et survit pour le reste du code C# (non porté). Ici on n'ajoute QUE ce dont le
// rendu de structure a besoin : les segments de bois.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	// ---------------------------------------------------------------------------
	// SEGMENT — miroir minimal du Segment Python (plants/base.py)
	// ---------------------------------------------------------------------------
	// Pédagogie C# : un `record struct` est un type VALEUR (copié, pas référencé,
	// comme un struct C) doté de l'égalité par valeur et d'une syntaxe concise.
	// Idéal pour un petit agrégat de données immuables sans identité propre.
	// On ne mirrore QUE les champs utiles au rendu : base, dir, length, thickness,
	// is_apex — PLUS age_weeks depuis le sprint Rendu feuillage ⑤ (protocole 0.5.5,
	// croissance progressive des feuilles, E1) : l'âge du segment porteur sert de
	// proxy d'âge des feuilles qu'il porte → facteur `leafGrowth` côté renderer. Les
	// champs restants du Python (auxin, has_bud, organs) ne servent toujours pas au
	// dessin → non transportés. `Parent` (index du segment porteur, −1 = collet) est
	// lu depuis le sprint bois_arbres ① : il relie les segments en AXES pour le tube
	// lissé (visuals/BoisAxes.cs). Défaut −1 = flux qui ne le porte pas → chaque
	// segment est alors un axe isolé (repli sûr : dessin équivalent à l'ancien).
	public readonly record struct Segment(
		Vector3 Base,        // origine du segment (cm, espace sol 3D)
		Vector3 Dir,         // vecteur directeur unitaire 3D
		float LengthCm,      // longueur → extrémité = Base + Dir * LengthCm
		float ThicknessCm,   // épaisseur (vieux bois = épais) → largeur de trait
		bool IsApex,         // extrémité de croissance active (dessinée en vert)
		int AgeWeeks,        // âge du segment (sem.) — proxy d'âge des feuilles (⑤)
		int Parent = -1);    // segment porteur (index dans Segments), −1 = collet

	// ---------------------------------------------------------------------------
	// FRUIT — miroir d'un fruit tracé du moteur (plant.fruits, décompo·compost ③)
	// ---------------------------------------------------------------------------
	// VRAI état moteur (≠ proxy saisonnier `Organ`) : un fruit NOUE vert, MÛRIT
	// chaque semaine (maturité 0→1), sur-mûrit (>1.3 = MATURITE_CHUTE), tombe ou se
	// mange. `SegmentId` = index du segment porteur à la nouaison (repère VUE
	// best-effort, les indices glissent avec la croissance) → la vue ancre le
	// sprite au bout de ce segment. L'index DANS la liste = clé du `manger` ciblé.
	public readonly record struct FruitData(
		int SegmentId,       // segment porteur (index dans Segments, best-effort)
		float Maturite,      // 0→1 (mûr), >1.3 = sur-mûr/fermenté → teinte brune
		float Masse,         // masse d'UN fruit → taille du sprite (herbacées)
		int Nombre = 1);     // fruits de la cohorte (verger ③, 0.6.9) ; absent = 1

	// ---------------------------------------------------------------------------
	// PLANT STRUCTURE — un spécimen exporté (DTO)
	// ---------------------------------------------------------------------------
	// DTO = Data Transfer Object : sac de données issu du JSON, sans comportement.
	// HeightCm / CanopyRadiusCm = empreinte dérivée (§G) — sert à dessiner la
	// silhouette de couronne au LOD faible (zoom ×4), quand on ne rastérise pas
	// chaque brindille.
	public sealed class PlantStructure
	{
		public string Title = "";
		public string SpeciesName = "";
		public float HeightCm;
		public float CanopyRadiusCm;
		public Vector3 ColletCm;             // point sol du collet (origine projection)
		public List<Segment> Segments = new();

		// --- Hints d'organes (sprint Intégration t6·A, protocole 0.2.2) ---
		// PUR rendu, calculés côté Python (proxy saisonnier du prototype SVG,
		// cf. tools/render_structure.py) : la vue dessine, ne décide rien.
		public float FoliageDensity = 1f;    // 0..1, déjà saisonnier (caduc hiver = 0)
		public string Organ = "";            // ""|"flower"|"fruit_unripe"|"fruit_ripe"
		public string OrganSite = "terminal"; // "terminal"|"lateral" — où naissent fleurs/fruits

		// --- Fruits tracés (③, protocole 0.3.4) : VRAI état moteur ---
		// Les FLEURS restent sur le proxy `Organ` (pas d'état moteur de fleur) ;
		// les FRUITS basculent ici (maturité visible, déplétion par `manger`).
		// Ordre = ordre du snapshot = index moteur (clé du geste `manger` ciblé).
		public List<FruitData> Fruits = new();

		// --- Signaux phénologiques PAR-PLANTE (désync phénologie ②, tronçon ③) ---
		// Exportés par le pont (tools/simserver/serialize.py) : VRAI état moteur,
		// désynchronisé d'un individu à l'autre par le gène `phenologie_florale`.
		// Ils remplacent en vue les proxies SAISON GLOBALE (fleurs season-gated,
		// teinte automnale par `WorldView.CurrentSeason`) qui re-synchronisaient tout
		// le jardin au tick du passage de saison. La vue LIT ces scalaires, elle ne
		// recalcule AUCUNE phénologie (moteur = source de vérité, philo #3).
		public float Floraison;  // 0..1, scalaire moteur — pilote la densité de fleurs
		// Pied à quatre feuilles (TRÈFLE DOMINANT ③, 0.6.5) : clé présente seulement si vraie.
		public bool QuatreFeuilles;
		/// <summary>Brins déjà cueillis (pont 0.6.71, `brins_pris`) : le bit n° p = la place p est vide.</summary>
		public int BrinsPris;
		public float Automne;    // 0..1, phénophase de coloration foliaire (caducs)
		// Part de la couronne encore en place (AUTOMNE VISIBLE ③, pont 0.6.3) : 1 sauf
		// débourrement, largage et hiver d'un caduc. Absent du snapshot → 1.
		public float Feuillage = 1f;
		// Nom du stade moteur (FORMES DES PLANTES ②) : une bisannuelle lit sa hampe ici.
		public string StageName = "";
		// Coupe et pincement montrés (FORMES ②, pont 0.6.7) : 1 la semaine du geste, retour
		// à 0. Espèces non migrées seulement, clés absentes si nulles.
		public float Rabattu, Pince;
		// Moins de feuilles après une coupe, plus touffu après un pincement (conception §4.4).
		public float FacteurTaille => (1f - 0.5f * Rabattu) * (1f + 0.3f * Pince);
		// Part des feuilles PORTÉES selon le bilan carbone (PLANTE VIVANTE ⑥, pont 0.6.21,
		// clé `feuillage_bilan`) : broutées, gelées → moins ; refaites en saison → plus.
		// Distincte de `Feuillage` (phénologie) : la chute d'automne a sa propre couche.
		public float FeuillageBilan = 1f;
		// Une vivace gelée repart de sa souche (RELÈVE DES VIVACES ⑥) : la part refaite de ses
		// feuilles tant que le moteur la dit gelée, 1 sinon. Le port d'une herbe s'y abaisse
		// (PlantRenderer.Ports.AvecTaille). Une annuelle n'a pas de souche : toujours 1.
		public float Repousse = 1f;
		public bool Vivace;      // `cycle` (pont 0.6.60) : arbres compris, comme côté moteur
		// Ce que les ports dessinent : phénologie × bilan × taille (moins de feuilles,
		// jamais une teinte de dégât).
		public float PartPortee => Feuillage * FeuillageBilan * FacteurTaille;
		// Ce que la vue garde au hash : densité de l'espèce × part encore en place.
		// `FoliageDensity` seule resterait pleine jusqu'à l'hiver (elle règle la lumière).
		public float DensiteVisible => FoliageDensity * PartPortee;
	}

	// ---------------------------------------------------------------------------
	// CHARGEUR JSON
	// ---------------------------------------------------------------------------
	// Choix : `Json` natif de Godot (Json.ParseString) plutôt que System.Text.Json.
	// Pourquoi ? C'est l'API idiomatique du moteur, zéro dépendance .NET ajoutée,
	// et elle retourne des Variant/Dictionary/Array que Godot manipule nativement.
	// Compromis : peu typée (tout est Variant → on caste à la main, double pour les
	// nombres). Pour un DTO aussi simple, le coût de typage manuel est négligeable
	// et l'on évite d'introduire une stack de sérialisation .NET dans un projet où
	// Nico débute le frontend.
	public static class StructureLoader
	{
		// Chemin du JSON exporté par Python. On le lit DIRECTEMENT là où Python
		// l'écrit (data/code/tools/), sous res:// (= racine du projet Godot). Pas de
		// copie/duplication : source unique. NB : pour un export PCK packagé il
		// faudrait l'ajouter aux filtres d'export ; en éditeur/dev, FileAccess lit
		// le fichier projet sans souci.
		public const string DefaultPath = "res://data/code/tools/structure.json";

		public static List<PlantStructure> Load(string path = DefaultPath)
		{
			var result = new List<PlantStructure>();

			if (!FileAccess.FileExists(path))
			{
				GD.PrintErr($"[StructureLoader] Fichier introuvable : {path} "
							+ "(as-tu lancé `python3 -m tools.export_structure` ?)");
				return result;
			}

			using var file = FileAccess.Open(path, FileAccess.ModeFlags.Read);
			string text = file.GetAsText();

			// ParseString retourne un Variant ; il vaut `null` si le JSON est invalide.
			Variant parsed = Json.ParseString(text);
			if (parsed.VariantType != Variant.Type.Dictionary)
			{
				GD.PrintErr($"[StructureLoader] JSON racine invalide dans {path}");
				return result;
			}

			var root = parsed.AsGodotDictionary();
			if (!root.ContainsKey("specimens"))
			{
				GD.PrintErr("[StructureLoader] Clé 'specimens' absente.");
				return result;
			}

			var specimens = root["specimens"].AsGodotArray();
			foreach (var specVar in specimens)
				result.Add(ParseSpecimen(specVar.AsGodotDictionary()));

			GD.Print($"[StructureLoader] {result.Count} spécimens chargés depuis {path}.");
			return result;
		}

		private static PlantStructure ParseSpecimen(Godot.Collections.Dictionary spec)
		{
			var plant = new PlantStructure
			{
				Title = spec["title"].AsString(),
				SpeciesName = spec["species"].AsString(),
				ColletCm = ParseVec3(spec["collet_cm"].AsGodotArray()),
			};

			var fp = spec["footprint"].AsGodotDictionary();
			plant.HeightCm = (float)fp["height_cm"].AsDouble();
			plant.CanopyRadiusCm = (float)fp["canopy_radius_cm"].AsDouble();

			foreach (var segVar in spec["segments"].AsGodotArray())
				plant.Segments.Add(ParseSegment(segVar.AsGodotDictionary()));

			return plant;
		}

		// -------------------------------------------------------------------
		// POINT D'ENTRÉE SNAPSHOT (sprint Intégration, tranche 2)
		// Même schéma de segments que structure.json (format Croissance·6) mais
		// reçu par le PONT (SimBridge) au lieu d'un fichier, et par PLANTE du
		// snapshot au lieu d'un specimen complet : pas de collet_cm/footprint
		// dédiés. Le collet = base du PREMIER segment (exactement ce que fait
		// tools/export_structure.py côté Python). Le rayon de couronne n'est pas
		// exposé par le snapshot v0 → 0 (le LOD silhouette n'est pas utilisé en
		// tranche 2 ; si besoin un jour : l'exposer en LECTURE dans le snapshot
		// Python, jamais le recalculer ici).
		// -------------------------------------------------------------------

		// PERF VUE ④ : lecture par LectureSnap (clés en cache, valeurs et wrappers
		// disposés aussitôt) — c'est la boucle la plus dense du snapshot (~1 200
		// segments × 3 wrappers par semaine), source principale des finaliseurs.
		public static PlantStructure FromSnapshot(Godot.Collections.Dictionary plant)
		{
			var ps = new PlantStructure
			{
				Title = LectureSnap.S(plant, "name"),
				SpeciesName = LectureSnap.S(plant, "species"),
				HeightCm = LectureSnap.F(plant, "height_cm"),
				CanopyRadiusCm = 0f,
			};
			// Hints d'organes (t6·A). Lecture TOLÉRANTE (ContainsKey + défauts) :
			// un snapshot pré-0.2.2 reste lisible. `organ` JSON null → Variant
			// Nil → AsString() rend "" = « pas d'organe », exactement le défaut.
			if (LectureSnap.A(plant, "foliage_density"))
				ps.FoliageDensity = LectureSnap.F(plant, "foliage_density");
			if (LectureSnap.A(plant, "organ"))
				ps.Organ = LectureSnap.S(plant, "organ");
			if (LectureSnap.A(plant, "organ_site"))
				ps.OrganSite = LectureSnap.S(plant, "organ_site");
			// Signaux phénologiques par-plante (désync ②) : lecture TOLÉRANTE — un
			// snapshot pré-② n'a pas les clés → 0f (aucune fleur, aucune coloration
			// automnale = comportement d'été neutre). La vue ne recalcule rien.
			if (LectureSnap.A(plant, "floraison"))
				ps.Floraison = LectureSnap.F(plant, "floraison");
			ps.QuatreFeuilles = LectureSnap.A(plant, "quatre_feuilles");
			if (LectureSnap.A(plant, "brins_pris"))   // absente tant que rien n'est cueilli
			{
				using var pris = LectureSnap.Tab(plant, "brins_pris");
				for (int i = 0; i < pris.Count; i++) ps.BrinsPris |= 1 << pris[i].AsInt32();
			}
			if (LectureSnap.A(plant, "automne"))
				ps.Automne = LectureSnap.F(plant, "automne");
			if (LectureSnap.A(plant, "feuillage"))
				ps.Feuillage = LectureSnap.F(plant, "feuillage");
			if (LectureSnap.A(plant, "feuillage_bilan"))   // bilan carbone (⑥, 0.6.21)
				ps.FeuillageBilan = LectureSnap.F(plant, "feuillage_bilan");
			ps.Vivace = LectureSnap.A(plant, "cycle") && LectureSnap.S(plant, "cycle") == "vivace";
			if (ps.Vivace
				&& LectureSnap.A(plant, "palier_thermique")
				&& LectureSnap.S(plant, "palier_thermique") is "gel" or "effondre")
				ps.Repousse = ps.FeuillageBilan;
			ps.StageName = LectureSnap.S(plant, "stage_name");
			if (LectureSnap.A(plant, "rabattu")) ps.Rabattu = LectureSnap.F(plant, "rabattu");
			if (LectureSnap.A(plant, "pince")) ps.Pince = LectureSnap.F(plant, "pince");
			// Fruits tracés (③, 0.3.4) : lecture tolérante (un snapshot pré-0.3.4
			// ou une plante morte n'a pas la clé → liste vide, rien à dessiner).
			if (LectureSnap.A(plant, "fruits"))
			{
				using var fruits = LectureSnap.Tab(plant, "fruits");
				for (int i = 0; i < fruits.Count; i++)
				{
					using var f = LectureSnap.Dico(fruits, i);
					ps.Fruits.Add(new FruitData(
						LectureSnap.I(f, "segment"),
						LectureSnap.F(f, "maturite"),
						LectureSnap.F(f, "masse"),
						LectureSnap.A(f, "nombre") ? System.Math.Max(1, LectureSnap.I(f, "nombre")) : 1));
				}
			}
			// Pont en delta (0.6.0) : segments déjà reconstitués par PontDelta en un
			// tableau plat (`segs_lus`, PontDelta.Pas flottants par segment) ; sinon
			// la liste JSON historique (`segments` : conteneurs, serveur < 0.6.0).
			if (LectureSnap.A(plant, "segs_lus"))
			{
				float[] f = SegsLus(plant);
				for (int o = 0; o + PontDelta.Pas <= f.Length; o += PontDelta.Pas)
					ps.Segments.Add(new Segment(
						Base: new Vector3(f[o], f[o + 1], f[o + 2]),
						Dir: new Vector3(f[o + 3], f[o + 4], f[o + 5]),
						LengthCm: f[o + 6],
						ThicknessCm: f[o + 7],
						IsApex: f[o + 8] != 0f,
						AgeWeeks: (int)f[o + PontDelta.ColAge],
						Parent: (int)f[o + PontDelta.ColParent]));
			}
			else
				using (var segs = LectureSnap.Tab(plant, "segments"))
					for (int i = 0; i < segs.Count; i++)
					{
						using var seg = LectureSnap.Dico(segs, i);
						ps.Segments.Add(ParseSegment(seg));
					}
			if (ps.Segments.Count > 0)
				ps.ColletCm = ps.Segments[0].Base;
			return ps;
		}

		// Un segment JSON → Segment C# (champs communs structure.json/snapshot).
		// `age_weeks` est désormais LU (⑤, 0.5.5) — la morphogénèse l'émet déjà dans
		// les deux flux (Segment.to_dict côté Python). Lecture TOLÉRANTE (ContainsKey) :
		// un flux qui ne l'aurait pas → 0, soit leafGrowth = 0 ⇒ feuille naissante… mais
		// les segments établis ont un âge ≥ maturité ⇒ pour ÉVITER tout pop-in sur un
		// flux muet, le défaut sûr serait l'inverse ; le renderer gère ce cas en traitant
		// AgeWeeks==0 sur un segment épaissi comme « déjà mûr » (cf. PlantRenderer.Organs).
		// Les autres champs dynamiques (auxin…) restent ignorés.
		private static Segment ParseSegment(Godot.Collections.Dictionary seg)
		{
			using var b = LectureSnap.Tab(seg, "base");
			using var d = LectureSnap.Tab(seg, "dir");
			return new Segment(
				Base: ParseVec3(b),
				Dir: ParseVec3(d),
				LengthCm: LectureSnap.F(seg, "length_cm"),
				ThicknessCm: LectureSnap.F(seg, "thickness_cm"),
				IsApex: LectureSnap.B(seg, "is_apex"),
				AgeWeeks: LectureSnap.A(seg, "age_weeks") ? LectureSnap.I(seg, "age_weeks") : 0,
				Parent: LireParent(seg));
		}

		// `parent` : entier, ou null pour le collet (→ −1) ; absent (flux ancien) → −1.
		private static int LireParent(Godot.Collections.Dictionary seg)
		{
			if (!LectureSnap.A(seg, "parent")) return -1;
			using Variant v = seg[LectureSnap.Cle("parent")];
			return v.VariantType == Variant.Type.Nil ? -1 : (int)v.AsDouble();
		}

		/// <summary>Le tableau plat `segs_lus` posé par PontDelta (copie .NET).</summary>
		public static float[] SegsLus(Godot.Collections.Dictionary plant)
		{
			using Variant v = plant[LectureSnap.Cle("segs_lus")];
			return v.AsFloat32Array();
		}

		private static Vector3 ParseVec3(Godot.Collections.Array a) =>
			new Vector3((float)LectureSnap.D(a, 0), (float)LectureSnap.D(a, 1), (float)LectureSnap.D(a, 2));
	}
}
