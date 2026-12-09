// SYMBIOSE — BakeQueue.cs (sprint JARDIN VIVANT T2 — file de re-cuisson étalée)
// L'ORDONNANCEUR de la pré-cuisson. Exigence Nico : JAMAIS toutes les plantes
// recuites au même moment. Une semaine simulée salit tout le jardin, un cran de
// molette aussi : la file recuit au plus PlantsPerFrame plantes par frame, et
// SEULEMENT celles que la caméra cadre (+ la marge du culling) — l'écran d'abord.
// Une plante hors marge reste « sale » sans rien coûter ; elle est recuite quand
// la caméra l'approche. Pendant l'attente elle garde son ancienne image (ou se
// dessine en direct si elle n'en a pas) : jamais de trou.
//
// 📖 Pédagogie (analogie embarqué) : c'est un ordonnanceur à budget fixe par
// tick, comme une boucle principale qui ne traite que N messages d'une FIFO par
// passage pour ne jamais rater son échéance temps réel.
//
// Marge = celle de WorldView.CullPlants (Visible=false au-delà, world/MargeVue.cs) :
// une seule définition du « près de l'écran ».
//
// D106 T4 : la file ne rebalaye plus TOUTES les plantes sales à chaque frame. Elle
// tient à part les ÉLIGIBLES (sales ET dans la marge), mis à jour aux seuls
// événements qui les changent — une plante salie (MarkDirty), une plante qui entre
// ou sort de la marge (VisibiliteChangee, appelé par CullPlants). Cas normal : les
// sales sont hors marge → zéro éligible → la frame ne coûte rien ici.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class BakeQueue : Node
	{
		// Budget par frame, DOUBLE : au plus PlantsPerFrame plantes ET au plus
		// SegmentsPerFrame segments (le coût du pinceau suit le nombre de segments :
		// ~0,06 ms/segment mesuré sur la VM, un vieil arbre de 67 segments ≈ 4 ms).
		// Toujours au moins 1 plante par frame (un arbre seul passe quand même).
		// 6 → 300 plantes cadrées en 50 frames ≈ 0,8 s à 60 FPS (cible kickoff :
		// file vidée en ~1-2 s). Valeurs à confirmer au F4 de Nico.
		private const int PlantsPerFrame = 6;
		private const int SegmentsPerFrame = 80;
		private const long BudgetUs = 4000;   // temps max de préparation par image (PERF VUE ④)
		// Écran de chargement (HOUPPIER ④) : personne ne regarde la fluidité, la file peut remplir
		// une image entière. Le budget de temps reste celui d'une image à 30 FPS sur le PC.
		private const int PlantsPerFrameChargement = 64, SegmentsPerFrameChargement = 1600;
		private const long BudgetUsChargement = 33000;
		internal static bool ModeChargement;
		private static int BudgetPlantes => ModeChargement ? PlantsPerFrameChargement : PlantsPerFrame;
		private static int BudgetSegments => ModeChargement ? SegmentsPerFrameChargement : SegmentsPerFrame;
		/// <summary>Plus rien à cuire qui puisse l'être, et rien en vol : le cadre est prêt.</summary>
		internal static bool AuRepos { get; private set; }
		// RETOURS F5 SPLATS ② (remède D146 t) : palier vu par la file et image de son changement ;
		// la réserve de pages est rendue quand le cadre du nouveau palier est prêt (≥ 2 images
		// après, comme la mesure d'arrivée de WorldView.PerfPaliers : pas un repos d'avant la salissure).
		private static float _palierVu = -1f;
		private static ulong _imagePalier;
		private static bool _reserveARendre;
		// Libération des images hors champ : balayage espacé (pas chaque frame).
		private const int ReleaseEveryFrames = 15;

		private static readonly HashSet<PlantRenderer> _all = new();
		private static readonly HashSet<PlantRenderer> _dirty = new();
		private static readonly HashSet<PlantRenderer> _eligibles = new();   // ⊂ _dirty, Visible
		private readonly List<(PlantRenderer Node, ulong Frame)> _inFlight = new();
		private readonly List<PlantRenderer> _pick = new();
		private int _pickSegs;

		// Matériau partagé : l'image cuite sur fond transparent sort PRÉMULTIPLIÉE
		// (rgb déjà × alpha, ex. feuilles à 0,92) ; on la remet en alpha DROIT pour
		// que le mélange avec le sol soit celui du dessin direct (sinon feuillage
		// assombri ~8 %). Texture blanche du dessin direct (a = 1) → sans effet.
		public static readonly ShaderMaterial Unpremultiply = new()
		{
			Shader = new Shader
			{
				Code = "shader_type canvas_item;\n"
					 + "void fragment() {\n"
					 + "\tfloat a = texture(TEXTURE, UV).a;\n"
					 + "\tif (a > 0.0) COLOR.rgb /= a;\n"
					 + "}\n",
			},
		};

		// Mesures (gravées dans 00_etat.md) : rafale = depuis la 1re cuisson jusqu'à
		// file vide. Le temps CPU du pinceau est mesuré dans son _Draw.
		private int _burstCount;
		private ulong _burstStartFrame;
		private ulong _burstStartUsec;
		private static double _drawMsSum, _drawMsMax;
		private static int _drawCount, _drawMaxSegs;
		// Diagnostic FLUIDITÉ AN 2 ④ : sous-postes de la file sur l'IMAGE courante
		// (rendu→affiché / libération hors champ / pire Begin), imprimés si l'image
		// dépasse ImageLenteUs — pour savoir CE QUI coûte dans une cuisson lente.
		private const long ImageLenteUs = 20000;
		private long _commitUs, _releaseUs, _beginUsMax;
		private int _beginMaxSegs, _beginNb;

		/// <summary>Toutes les plantes cuisables (lu par l'onde de vent, T3).</summary>
		public static IReadOnlyCollection<PlantRenderer> All => _all;
		/// <summary>Plantes sales ET dans la marge = la file à cuire (outil à-coup de zoom).</summary>
		public static int FileEligibles => _eligibles.Count;
		public static void Register(PlantRenderer p) => _all.Add(p);
		public static void Unregister(PlantRenderer p)
		{
			_all.Remove(p);
			_dirty.Remove(p);
			_eligibles.Remove(p);
			BudgetCuisson.Sortir(p);
		}

		/// <summary>La plante passe au tapis de son plot (D106 T5) : plus rien à cuire.</summary>
		public static void Retirer(PlantRenderer p)
		{
			_dirty.Remove(p);
			_eligibles.Remove(p);
			BudgetCuisson.Sortir(p);
		}

		/// <summary>Plantes salies depuis le lancement, doublons de la file exclus (HOUPPIER ④) : la
		/// demande de recuisson, là où `Cuissons` plafonne au débit de la file.</summary>
		internal static long Salissures;

		public static void MarkDirty(PlantRenderer p)
		{
			if (_dirty.Add(p)) Salissures++;
			if (p.Visible) _eligibles.Add(p);
		}

		/// <summary>La plante vient d'entrer dans la marge ou d'en sortir (T4).</summary>
		public static void VisibiliteChangee(PlantRenderer p)
		{
			if (p.Visible && _dirty.Contains(p)) _eligibles.Add(p);
			else _eligibles.Remove(p);
		}

		// Trace du coût par espèce (FORMES DES PLANTES ③, tools/cout_cuisson.py) : une ligne
		// `[cout]` par coup de pinceau, seulement si la variable d'environnement est posée.
		internal static readonly bool TraceCout =
			System.Environment.GetEnvironmentVariable("SYMBIOSE_COUT_CUISSON") == "1";

		/// <summary>Temps CPU cumulé des coups de pinceau depuis le lancement (HOUPPIER ④).</summary>
		internal static double PinceauMsCumul;

		public static void RecordBrushDraw(double ms, int segs, string espece = null)
		{
			_drawMsSum += ms;
			PinceauMsCumul += ms;
			_drawCount++;
			if (ms > _drawMsMax) { _drawMsMax = ms; _drawMaxSegs = segs; }
			// Rapport C (bois_arbres ①) : la pire cuisson depuis le lancement et son espèce,
			// jamais remise à zéro par la vidange de file (le rapport se lit après coup).
			if (ms > PinceauMaxMs) { PinceauMaxMs = ms; PinceauMaxEspece = espece ?? "?"; }
		}

		/// <summary>Pire temps de pinceau d'UNE cuisson depuis le lancement (ms) et son espèce.</summary>
		public static double PinceauMaxMs { get; private set; }
		public static string PinceauMaxEspece { get; private set; } = "";

		// ② : les pages d'atlas communes (AtlasPages.cs) sont rangées sous la file.
		public override void _EnterTree() => AtlasPages.Hote = this;
		// Sortie (retour à l'accueil) : les pages meurent avec nous → on les oublie.
		public override void _ExitTree() { if (AtlasPages.Hote == this) AtlasPages.Oublier(); }

		// Banc PERF VUE ① : chronométré (PerfPostes), corps inchangé.
		// Banc E en 3 phases, phase B (FLUIDITÉ PC ①) : le rendu est suspendu → une
		// page d'atlas lancée ne serait jamais rendue, et sa « cuisson » validée à
		// l'image suivante afficherait un rectangle vide. La file se fige pendant B
		// (WorldView.Banc3Phases.cs encadre la bascule d'une image de garde).
		public static bool Suspendue;

		public override void _Process(double delta)
		{
			if (Suspendue) return;
			long t0 = PerfPostes.Debut();
			// ③ : palettes ajoutées à l'image précédente par les pinceaux → LUT au GPU avant
			// qu'une image validée ci-dessous (Commit) ne s'affiche (filet du différé).
			PaletteIndexee.Televerser();
			ulong u0 = Time.GetTicksUsec();
			_commitUs = _releaseUs = _beginUsMax = 0;
			_beginMaxSegs = _beginNb = 0;
			AtlasPages.CreationUs = 0;
			AtlasPages.Creees = 0;
			ProcessFile();
			AuRepos = _inFlight.Count == 0 && (_eligibles.Count == 0 || _pick.Count == 0);
			RendreReserveAuPalier();
			long us = (long)(Time.GetTicksUsec() - u0);
			if (us > ImageLenteUs)
				GD.Print($"[Cuisson] image lente {us / 1000.0:F1} ms : rendu→affiché {_commitUs / 1000.0:F1} ms, "
					+ $"libération hors champ {_releaseUs / 1000.0:F1} ms, {_beginNb} Begin dont le pire "
					+ $"{_beginUsMax / 1000.0:F1} ms ({_beginMaxSegs} seg.), {AtlasPages.Creees} page(s) "
					+ $"créée(s) en {AtlasPages.CreationUs / 1000.0:F1} ms, {AtlasPages.Pages} pages.");
			PerfPostes.Fin(PerfPostes.Poste.CuissonFile, t0);
		}

		private static void RendreReserveAuPalier()
		{
			ulong image = Engine.GetProcessFrames();
			if (WorldView.CurrentZoom != _palierVu)
			{
				_reserveARendre = _palierVu >= 0f;   // le montage n'est pas un changement
				_palierVu = WorldView.CurrentZoom;
				_imagePalier = image;
				return;
			}
			if (!_reserveARendre || !AuRepos || image < _imagePalier + 2) return;
			_reserveARendre = false;
			AtlasPages.RendreReserve();
		}

		private void ProcessFile()
		{
			ulong frame = Engine.GetProcessFrames();
			ulong tc = Time.GetTicksUsec();
			CommitRendered(frame);
			ulong tr = Time.GetTicksUsec();
			_commitUs = (long)(tr - tc);
			if (frame % ReleaseEveryFrames == 0)
			{
				ReleaseOffscreen();
				BudgetCuisson.Relancer();   // RELIQUATS ① : les replis faute de budget retentent
				_releaseUs = (long)(Time.GetTicksUsec() - tr);
			}
			if (_eligibles.Count == 0) { EndBurst(frame); return; }

			// Deux passes : d'abord ce qui est À L'ÉCRAN, puis la marge.
			_pick.Clear();
			_pickSegs = 0;
			PickInto(onScreenOnly: true);
			if (_pick.Count < BudgetPlantes && _pickSegs < BudgetSegments)
				PickInto(onScreenOnly: false);
			if (_pick.Count == 0) { EndBurst(frame); return; }
			if (_burstCount == 0)
			{
				_burstStartFrame = frame;
				_burstStartUsec = Time.GetTicksUsec();
			}
			ulong t0 = Time.GetTicksUsec();
			foreach (var p in _pick)
			{
				// PERF VUE ④ : budget de TEMPS en plus du budget de plantes/segments.
				// Mesuré au banc E (turbo, VM) : 6 cuissons coûtaient jusqu'à 30 ms dans
				// une même image (préparation de l'atlas, pinceaux). Au-delà du budget,
				// les plantes restantes gardent leur ancienne image et passent à l'image
				// suivante (toujours au moins une par image : jamais de famine).
				if (p != _pick[0] && (long)(Time.GetTicksUsec() - t0) >= (ModeChargement ? BudgetUsChargement : BudgetUs)) break;
				_dirty.Remove(p);
				_eligibles.Remove(p);
				ulong tb = Time.GetTicksUsec();
				if (p.Baker.Begin(WorldView.ZoomDensite))   // cuite à la DENSITÉ, agrandie par la caméra (D145 ①)
				{
					_inFlight.Add((p, frame));
					_burstCount++;
				}
				else p.QueueRedraw();   // trop grand / vide → dessin direct
				long us = (long)(Time.GetTicksUsec() - tb);
				_beginNb++;
				if (us > _beginUsMax) { _beginUsMax = us; _beginMaxSegs = p.BakeCost; }
			}
		}

		private void PickInto(bool onScreenOnly)
		{
			foreach (var p in _eligibles)
			{
				if (_pick.Count >= BudgetPlantes || _pickSegs >= BudgetSegments) return;
				// IsVisibleInTree reste testé : le masque de couches (Maj+F4) cache le
				// parent « Objects » sans toucher au Visible propre de la plante.
				if (!GodotObject.IsInstanceValid(p) || !p.IsVisibleInTree() || p.EnAttente
					|| p.Baker.InFlight || _pick.Contains(p)) continue;
				if (onScreenOnly && !OnScreen(p)) continue;
				// Une plante qui ferait déborder le budget attend la frame suivante
				// (sauf si c'est la première : jamais de famine pour un gros arbre).
				if (_pick.Count > 0 && _pickSegs + p.BakeCost > BudgetSegments) continue;
				_pick.Add(p);
				_pickSegs += p.BakeCost;
			}
		}

		// Le collet est-il dans le cadre du SubViewport monde ? (px internes).
		private static bool OnScreen(PlantRenderer p) =>
			p.GetViewportRect().HasPoint(p.GetGlobalTransformWithCanvas().Origin);

		// Une cuisson demandée à la frame f est rendue en fin de frame f : on ne
		// l'affiche qu'à partir de f+1 (jamais une texture pas encore peinte).
		private void CommitRendered(ulong frame)
		{
			for (int i = _inFlight.Count - 1; i >= 0; i--)
			{
				var (p, f) = _inFlight[i];
				if (f >= frame) continue;
				_inFlight.RemoveAt(i);
				if (!GodotObject.IsInstanceValid(p)) continue;
				p.Baker.Commit();
				p.QueueRedraw();
			}
		}

		// Plante sortie de la marge (culling) : on rend sa mémoire vidéo, elle
		// redevient sale (et dessinée en direct si jamais elle est vue avant cuisson).
		private static void ReleaseOffscreen()
		{
			foreach (var p in _all)
			{
				if (!p.HasBakedImage || p.IsVisibleInTree() || p.Baker.InFlight) continue;
				p.Baker.Release();
				_dirty.Add(p);
				p.QueueRedraw();
			}
		}

		private void EndBurst(ulong frame)
		{
			if (_burstCount == 0 || _inFlight.Count > 0) return;
			double ms = (Time.GetTicksUsec() - _burstStartUsec) / 1000.0;
			GD.Print($"[Cuisson] file vidée : {_burstCount} plantes en "
				+ $"{frame - _burstStartFrame} frames ({ms:F0} ms) · cache "
				+ $"{PlantBaker.TotalBytes / 1048576.0:F1} Mo / {PlantBaker.TotalImages} pages ({AtlasPages.Vidanges} vidanges) · "
				+ $"{BudgetCuisson.Ligne()} · "
				+ $"pinceau {(_drawCount == 0 ? 0 : _drawMsSum / _drawCount):F2} ms/plante "
				+ $"(max {_drawMsMax:F2} ms, {_drawMaxSegs} segments) · "
				+ $"{_dirty.Count} sales hors champ.");
			_burstCount = 0;
			_drawMsSum = _drawMsMax = 0;
			_drawCount = _drawMaxSegs = 0;
		}
	}
}
