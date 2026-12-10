// SYMBIOSE — WindWave.cs (sprint JARDIN VIVANT T3 — vent en onde)
// L'ONDE DE VENT : un front traverse le jardin dans le sens du vent et APPUIE
// sur les plantes, qui se couchent puis se relèvent l'une après l'autre. Sans
// vent, rien ne bouge (l'animation est un SIGNAL d'état, conception §2.1).
//
// 📖 Pédagogie (analogie embarqué) : chaque plante a 8 images pré-cuites
// (PlantBaker) = 8 degrés de flexion. Animer = choisir, à chaque frame, QUEL
// index d'image afficher — une table de correspondance, pas un recalcul du
// dessin. Ce nœud calcule cet index pour les plantes visibles : quelques
// opérations flottantes + un sinus par plante, aucune allocation.
//
// Formule (doc de conception §4, kickoff T3 §3-§5) :
//   cycle  = f·(t − retard) − (position · direction_aval) / λ      [en cycles]
//   flexion = clamp(raideur × F × (fond + enveloppe(cycle) × risée)
//                   + balancement, 0, 1)        avec F = force × abri local
//   pose   = round(flexion × 7), plafonnée à la pose maximale cuite de la plante.
// Le front d'onde = enveloppe ASYMÉTRIQUE (montée rapide = la poussée, descente
// lente = la plante se relève, puis repos jusqu'au front suivant).
//
// Source des données : bloc `weather.wind` du snapshot (protocole 0.5.44, masse
// d'air PURE de sim/wind.py) + clé `abri` par plante (fields/abri.py). Zéro
// logique écologique ici — la vue peint ce que le moteur décide. Déterministe :
// le temps est l'accumulateur des delta de frame (fixes en Movie Maker).

using Godot;
using System.Diagnostics;

namespace Symbiose
{
	public partial class WindWave : Node
	{
		// --- Calibrage (à confirmer au F5 de Nico : « une main qui appuie ? ») ---
		// Sous ce seuil de force la masse d'air est CALME : 1 seule pose cuite,
		// aucune animation (images identiques frame à frame).
		public const float CalmForce = 0.05f;
		// Longueur d'onde (cm) et fréquence (Hz) des fronts à force nulle ; les
		// deux croissent avec la force (× (0,5 + force)) : une rafale de tempête
		// arrive plus vite et plus large. Force 0,7 → λ 6 m, 0,24 Hz ≈ 1,4 m/s.
		private const float LambdaCm = 500f;
		private const float FreqHz = 0.2f;
		// Enveloppe : montée sur les 12 % premiers du cycle, retour jusqu'à 65 %,
		// puis repos (la plante est revenue à son « fond » avant le front suivant).
		private const float RiseFrac = 0.12f;
		private const float DecayEnd = 0.65f;
		// Poids du front par rapport au fond.
		private const float EnvGain = 0.8f;
		// Fond ∝ force (sous vent soutenu les plantes RESTENT penchées), plafonné.
		private const float FondCoef = 0.6f;
		private const float FondCap = 1.2f;
		// Balancement propre (désynchronise sans casser le front) : amplitude en
		// unités de flexion par unité de force, pulsation de base (rad/s).
		private const float SwayAmp = 0.08f;
		private const float SwayOmega = 2.6f;
		// Re-cuisson des poses quand la direction aval dérive de plus de ce seuil.
		private const float ReBakeAngleRad = 0.26f;   // ≈ 15°
		// FENÊTRE MÉTÉO ② (a) : la force AFFICHÉE rejoint la force du snapshot par une
		// approche exponentielle de constante τ (95 % en 3τ ≈ 3 s) au lieu de sauter au
		// changement de semaine. Calibrage F5 (« le vent se lève, il ne claque pas »).
		private const float LissageTauSec = 1f;
		// Centre du jardin (monde 20×20 m) : point où le lissage ne déplace PAS la phase
		// de l'onde (cf. ProcessVent, intégration de la phase).
		private const float CentreCm = 1000f;

		// --- État global (dernier snapshot) ---
		/// <summary>Force AFFICHÉE (lissée) : celle que lisent l'onde, le décor, les flaques.</summary>
		public static float Force { get; private set; }
		// Force CIBLE (snapshot ou banc) vers laquelle Force glisse ; les invalidations
		// d'atlas portent sur elle (le vent qui VA souffler) pour que l'atlas soit prêt
		// avant que la force lissée n'arrive (② b : pas de plante figée).
		private static float _cible;
		private static bool _lisser;
		/// <summary>Direction AVAL (vers où va le vent), vecteur unitaire monde
		/// (x_cm, y_cm) — celle de la masse d'air courante.</summary>
		public static Vector2 Downwind { get; private set; } = new(0f, 1f);
		/// <summary>Direction aval figée dans les images cuites (re-cuisson au-delà
		/// de ReBakeAngleRad). La flexion des pinceaux la lit.</summary>
		public static Vector2 BakedDir { get; private set; } = new(0f, 1f);
		public static bool Active => Force >= CalmForce;
		/// <summary>Force qui DIMENSIONNE les atlas : la plus forte de l'affichée et de la
		/// cible (montée : prêt d'avance ; descente : les poses restent jusqu'au calme).</summary>
		private static float ForceCuisson => Mathf.Max(Force, _cible);
		/// <summary>Atlas à plusieurs poses (vent affiché OU à venir) : lu par la cuisson.</summary>
		public static bool ActiveCuisson => ForceCuisson >= CalmForce;
		private static bool _cuissonActive;

		private static readonly float[] _gusts = { 1f, 1f, 1f, 1f };
		private static float _gustMean = 1f;
		private static double _t;   // temps animé (s), accumulateur déterministe
		// Phase de l'onde (cycles), INTÉGRÉE frame à frame (② a). 📖 Avant : f·échelle·t,
		// juste tant que la force est constante ; mais si la force GLISSE, d(f·échelle·t)/dt
		// gagne un terme f·t·d(échelle)/dt qui grandit avec t (après 15 min de jeu, des
		// dizaines de cycles par seconde : l'onde s'emballerait pendant chaque rampe).
		// Intégrer dΦ = f·échelle·dt garde la vitesse naturelle ; le terme CentreCm·dK
		// compense la dérive du terme spatial (s/λ·échelle) au centre du jardin.
		private static double _phase, _kPrec = double.NaN;

		// ⑥ (décor animé au vent) : le shader du décor rejoue PoseFor côté GPU — il lit
		// ici les MÊMES constantes, le même temps, la même phase et les mêmes risées.
		public static double Temps => _t;
		/// <summary>Phase de l'onde ramenée dans [0, 4) (garde l'indice de risée n mod 4 ;
		/// précision float du shader).</summary>
		public static float Phase => (float)(((_phase % 4.0) + 4.0) % 4.0);
		public static float Risee(int i) => _gusts[i & 3] / _gustMean;
		public const float OndeLambdaCm = LambdaCm;
		/// <summary>FENÊTRE MÉTÉO ⑥ : risée du front qui passe au point MONDE (wx, wy) — même indice
		/// que PoseFor (sans retard ni enveloppe) ; lue par la girouette et l'anémomètre.</summary>
		public static float RiseeEn(float wx, float wy)
		{
			double s = (wx * Downwind.X + wy * Downwind.Y) / (LambdaCm * (0.5f + Force));
			long n = (long)System.Math.Floor(_phase - s);
			return _gusts[(int)((n % 4 + 4) % 4)] / _gustMean;
		}

		// Forçage du banc de capture (--capture-vent) : NaN = inactif.
		private static float _overForce = float.NaN, _overDir = float.NaN;
		private static float _lastForce, _lastDir;

		// Mesure du coût par frame (gravée dans 00_etat.md).
		private double _msSum, _msMax, _logT;
		private int _frames, _plantsLast;
		private bool _wasActive;

		/// <summary>Bloc `weather.wind` du snapshot. `dirFrom` = D'OÙ vient le
		/// vent (rad, convention sim/wind.py). Lecture tolérante (gusts absent).</summary>
		public static void SetWind(float force, float dirFrom, Godot.Collections.Array gusts)
		{
			_lastForce = force;
			_lastDir = dirFrom;
			if (gusts != null && gusts.Count == _gusts.Length)
			{
				float sum = 0f;
				for (int i = 0; i < _gusts.Length; i++) sum += _gusts[i] = (float)gusts[i].AsDouble();
				_gustMean = Mathf.Max(0.1f, sum / _gusts.Length);
			}
			_lisser = true;   // le vent du jeu glisse (② a)
			Apply();
		}

		/// <summary>Banc de capture : impose force (et direction si non NaN). Par défaut
		/// SANS lissage (captures figées, défilé F12) ; `lisser` = comme le vent du jeu
		/// (banc du vent, FENÊTRE MÉTÉO ②).</summary>
		public static void SetCaptureOverride(float force, float dirFrom, bool lisser = false)
		{
			_overForce = force;
			_overDir = dirFrom;
			_lisser = lisser;
			Apply();
		}

		private static void Apply()
		{
			_cible = float.IsNaN(_overForce) ? _lastForce : _overForce;
			if (!_lisser) Force = _cible;
			float d = float.IsNaN(_overDir) ? _lastDir : _overDir;
			// Le vent VIENT de d → il VA vers (sin d, cos d) en (x, y) monde : même
			// convention que le sillage d'abri de fields/abri.py (gx, gy).
			Downwind = new Vector2(Mathf.Sin(d), Mathf.Cos(d));
			bool drift = Mathf.Abs(BakedDir.AngleTo(Downwind)) > ReBakeAngleRad;
			if (drift) BakedDir = Downwind;
			// D109 (c) : le vent FORCIT (force CIBLE ou plus forte risée) → des poses plus
			// couchées deviennent atteignables, absentes des atlas déjà cuits. Sur la
			// cible (② b) : la file recuit PENDANT que la force lissée monte.
			float risee = RiseeMax();
			bool forcit = _cible > _forcePrec || risee > _riseePrec;
			_forcePrec = _cible;
			_riseePrec = risee;
			Salir(drift || forcit);
		}

		// Le nombre de poses cuites (1 au calme, jusqu'à 8 au vent) ou leur direction
		// change → toutes les plantes sont salies ; la FILE (T2) les recuit quelques-unes
		// par frame, l'écran d'abord. Bascule calme↔vent lue sur ActiveCuisson : la
		// descente lissée garde ses poses jusqu'à ce que la force affichée soit calme.
		private static void Salir(bool change)
		{
			bool act = ActiveCuisson;
			if (act != _cuissonActive || (act && change))
				foreach (var p in BakeQueue.All) p.Invalidate();
			_cuissonActive = act;
		}

		// --- D109 (c), PERF VUE ④ : ne cuire que les poses ATTEIGNABLES ---------
		// Mesuré (banc E turbo, force 0,33) : 8,0 poses cuites par plante alors que
		// le vent n'en couche presque aucune au-delà de la 3ᵉ-4ᵉ ; la cuisson était
		// le premier poste CPU (13 ms/image, contre 3,8 au calme). Borne SUPÉRIEURE
		// exacte de PoseFor : enveloppe ≤ 1, risée ≤ sa valeur max, |sin| ≤ 1, et la
		// neige ne fait que raidir (SnowStiffness ≤ 1) → aucune pose demandée par
		// l'onde ne manque jamais à l'atlas (même image qu'avant).
		private static float _forcePrec, _riseePrec;

		private static float RiseeMax()
		{
			float m = 0f;
			foreach (float g in _gusts) m = Mathf.Max(m, g);
			return m / _gustMean;
		}

		/// <summary>Pose la plus couchée que l'onde peut demander à une plante
		/// d'abri `abri` et de raideur `raideur` sous le vent courant.</summary>
		public static int PoseMaxAtteignable(float abri, float raideur)
		{
			float f = ForceCuisson * abri;   // ② b : la force qui VA souffler aussi
			float flex = raideur * f * (FondCoef * Mathf.Min(f, FondCap) + EnvGain * RiseeMax())
						 + SwayAmp * raideur * f;
			return Mathf.Clamp(Mathf.RoundToInt(Mathf.Min(flex + 1e-3f, 1f) * 7f), 0, 7);
		}

		// Banc PERF VUE ① : chronométré (PerfPostes), corps inchangé.
		public override void _Process(double delta)
		{
			long t0 = PerfPostes.Debut();
			ProcessVent(delta);
			PerfPostes.Fin(PerfPostes.Poste.Vent, t0);
		}

		private void ProcessVent(double delta)
		{
			_t += delta;
			Lisser(delta);
			if (!Active)
			{
				// Retour au calme : une seule passe pour redresser tout le monde.
				if (_wasActive) foreach (var p in BakeQueue.All) p.ApplyWindPose(0);
				_wasActive = false;
				return;
			}
			_wasActive = true;
			long t0 = Stopwatch.GetTimestamp();
			int n = 0;
			foreach (var p in BakeQueue.All)
			{
				if (!p.IsVisibleInTree()) continue;   // marge du culling = « près de l'écran »
				p.UpdateWind();
				n++;
			}
			Measure(Stopwatch.GetElapsedTime(t0).TotalMilliseconds, n, delta);
		}

		// ② a : la force affichée glisse vers la cible, puis la phase avance (intégrée).
		private static void Lisser(double delta)
		{
			if (Force != _cible)
			{
				Force += (_cible - Force) * (1f - Mathf.Exp(-(float)delta / LissageTauSec));
				if (Mathf.Abs(_cible - Force) < 1e-3f) Force = _cible;
				Salir(false);   // descente arrivée au calme → atlas à 1 pose
			}
			float scale = 0.5f + Force;
			double k = 1.0 / (LambdaCm * scale);
			double s0 = CentreCm * (Downwind.X + Downwind.Y);
			_phase += FreqHz * scale * delta + (double.IsNaN(_kPrec) ? 0.0 : s0 * (k - _kPrec));
			_kPrec = k;
		}

		/// <summary>Pose (0..maxPose) d'une plante à l'instant courant. `wx/wy` =
		/// position MONDE (cm), `abri` = facteur local, `raideur` ∈ ]0,1] (port),
		/// `lag` = retard (s) des grands ports, `swayPhase` = hash de son identité.</summary>
		public static int PoseFor(float wx, float wy, float abri, float raideur,
								  float lag, float swayPhase, int maxPose)
		{
			if (maxPose <= 0) return 0;
			float f = Force * abri;
			float scale = 0.5f + Force;
			double s = (wx * Downwind.X + wy * Downwind.Y) / (LambdaCm * scale);
			double cyc = _phase - FreqHz * scale * lag - s;
			double n = System.Math.Floor(cyc);
			float u = (float)(cyc - n);
			float risee = _gusts[(int)(((long)n % 4 + 4) % 4)] / _gustMean;
			float fond = FondCoef * Mathf.Min(f, FondCap);
			float sway = SwayAmp * raideur * f
						 * (float)System.Math.Sin(SwayOmega * (0.8 + 0.4 * swayPhase) * _t
												  + swayPhase * Mathf.Tau);
			float flex = Mathf.Clamp(raideur * f * (fond + EnvGain * Envelope(u) * risee) + sway,
									 0f, 1f);
			return Mathf.Min(Mathf.RoundToInt(flex * 7f), maxPose);
		}

		// Front asymétrique : montée en smoothstep (la poussée), retour quadratique
		// (la plante se relève), repos ensuite.
		private static float Envelope(float u)
		{
			if (u < RiseFrac) { float x = u / RiseFrac; return x * x * (3f - 2f * x); }
			if (u < DecayEnd) { float x = (DecayEnd - u) / (DecayEnd - RiseFrac); return x * x; }
			return 0f;
		}

		// Coût CPU de la boucle d'onde, moyenné sur ~5 s de jeu (log).
		private void Measure(double ms, int n, double delta)
		{
			_msSum += ms;
			if (ms > _msMax) _msMax = ms;
			_frames++;
			_plantsLast = n;
			_logT += delta;
			if (_logT < 5.0) return;
			GD.Print($"[Vent] onde : force {Force:F2}, {_plantsLast} plantes près de l'écran, "
				+ $"{_msSum / _frames:F3} ms/frame moy. (max {_msMax:F3}) sur {_frames} frames.");
			_msSum = _msMax = _logT = 0;
			_frames = 0;
		}
	}
}
