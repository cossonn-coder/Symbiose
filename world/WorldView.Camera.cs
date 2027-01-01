// SYMBIOSE — WorldView.Camera.cs (partial de WorldView, SS⑥ refactor global)
// La caméra JOUABLE (D35, tranche 4) : pan aux flèches, zoom molette par
// paliers entiers, rotation de la vue par quarts de tour. La rotation passe
// par RebuildWorld (tout ce qui a été posé via WorldToScreen a une Position
// figée → on reconstruit sol + maison + plantes sous la nouvelle orientation).

using Godot;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		// Palier de zoom courant (t6·B2) — lu par MacroLife pour son LOD
		// (les bestioles n'apparaissent qu'en zoomant). Mis à jour par
		// FrameCamera et StepZoom, les deux seuls écrivains du zoom.
		public static float CurrentZoom { get; private set; } = 0.5f;

		// PASSE PIXEL-ART ① (D145, P1) : DEUX zooms distincts, un seul point de vérité.
		//  • zoom d'INFORMATION = CurrentZoom (le palier affiché) : il décide QUOI dessiner
		//    (seuils ×16 symptômes, ×32 intime, LOD) — comparaisons `CurrentZoom >= …`.
		//  • zoom de DENSITÉ = Densite(zoom) : il décide à quelle résolution on cuit et quelle
		//    planche on lit (taille d'un « pixel interne », palier des pièces splat).
		//  • AGRANDISSEMENT = zoom / densité : la caméra s'en charge seule — une image cuite à
		//    la densité et posée en coordonnées canvas est grossie par la Camera2D, en filtre
		//    Nearest (défaut projet) : gros pixels francs.
		// STYLISATION ② (D145 suite, conception §3.1) : pixel de dessin de 4 px ÉCRAN dès ×2
		// (le SubViewport double déjà : 1 px interne = 2 px écran) → la densité était la MOITIÉ
		// du palier de ×2 à ×8, plafonnée à ×4 au-delà (×2 en densité 1 : révisé ci-dessous).
		// RETOURS F5 SPLATS ② (D146, R2) : ×2 lit la DENSITÉ 2 (sa planche ×2, déjà sur disque,
		// lue jusque-là par ×4) au lieu de la densité 1 agrandie (la « myopie » du F5) : pixel de
		// 2 px écran comme ×1. La densité suit le palier jusqu'à ×2, sa moitié au-delà :
		//   palier  ×0,5  ×1  ×2  ×4  ×8  ×16  ×32 (×64 banc)
		//   densité  0,5   1   2   2   4   8    8    8      (DensiteMax = 8, depuis le ⑤)
		//   agrand.   1    1   1   2   2   2    4    8
		//   px écran  2    2   2   4   4   4    8   16      (= agrand. × 2 du SubViewport)
		//   (avant le ⑤ : DensiteMax = 4 → ×16/×32 agrandis ×4/×8 de la densité 4.)
		// RETOURS F5 SPLATS ⑤ (R3, porte du ① OUVERTE) : toutes les familles lues par la densité
		// (pièces de plantes, écorces, limbes, faune, carpophores, sol, structures, maison, tapis,
		// météo) ont leur planche ×8 cuite (tools/splat/lib/iso.js : le ×8 est le compagnon du ×4).
		// Seule exception : l'atlas haut de la lisière (`lisiere_*_hauts`), non cuit — DecorLayer
		// garde son repli prévu (atlas ×4 agrandi), cf. 00_etat.md ⑤. Sites : journal du ②.
		// ⚠️ Densite n'est PAS idempotente (Densite(4) = 2) : on l'applique à un PALIER
		// affiché, jamais à une densité. Pour borner une densité : Min(z, DensiteMax).
		// 📖 Pédagogie (embarqué) : c'est un écran 16 bits piloté en « pixel doubling » — la
		// mémoire image reste à la résolution native, le contrôleur d'affichage duplique.
		public const float DensiteMax = 8f;
		/// <summary>Zoom de densité d'un PALIER affiché (table ci-dessus).</summary>
		public static float Densite(float z) => z <= 2f ? z : Mathf.Min(z / 2f, DensiteMax);
		/// <summary>Facteur entier d'agrandissement Nearest d'un palier (table ci-dessus).</summary>
		public static int Agrandissement(float z) => Mathf.Max(1, Mathf.RoundToInt(z / Densite(z)));
		/// <summary>Zoom de densité du palier courant (échelle de cuisson et de lecture).</summary>
		public static float ZoomDensite => Densite(CurrentZoom);

		// Paliers de zoom (molette). Les paliers < 4 sont PROVISOIRES (vue
		// d'ensemble sur placeholders vectoriels, aucun artefact possible) ;
		// la règle projet « ×4-×32, jamais de fraction » redeviendra stricte
		// quand les sprites pixel art remplaceront les Polygon2D (D34).
		// ×64 seulement au banc (SYMBIOSE_X64=1, WorldView.BancX64.cs, SOL & MÉTÉO ⑧).
		private static readonly float[] ZoomSteps = PaliersZoom();
		private int _zoomIndex;
		private Camera2D _camera;

		// -------------------------------------------------------------------
		// CAMÉRA — jouable depuis la tranche 4 (D35) : pan flèches, zoom
		// molette par paliers, rotation par quarts de tour (re-projection).
		// -------------------------------------------------------------------

		private void FrameCamera()
		{
			// Recherche via _worldVp (le SubViewport) plutôt qu'un chemin absolu
			// depuis le root : robuste si la scène bouge. La caméra est l'enfant
			// direct "Camera" du SubViewport (cf. WorldView.tscn).
			_camera = _worldVp.GetNodeOrNull<Camera2D>("Camera");
			if (_camera == null) return;
			// Palier initial = le plus proche du CameraZoom exporté (0.5 cadre
			// le monde entier) — _zoomIndex et Zoom ne divergent jamais.
			_zoomIndex = 0;
			for (int i = 1; i < ZoomSteps.Length; i++)
				if (Mathf.Abs(ZoomSteps[i] - CameraZoom)
					< Mathf.Abs(ZoomSteps[_zoomIndex] - CameraZoom))
					_zoomIndex = i;
			// Centre du monde (1000,1000) cm → écran ; remonté d'un demi-toit pour
			// que la maison ne tasse pas le cadrage (échelle INTERNE du SubViewport,
			// moitié du plein écran d'avant → ~50 px au lieu de ~100).
			_camera.Position = WorldToScreen(WorldCm / 2f, WorldCm / 2f)
				- new Vector2(0f, 50f);
			_camera.Zoom = ZoomCamera(ZoomSteps[_zoomIndex]);
			CurrentZoom = ZoomSteps[_zoomIndex];
			_camera.MakeCurrent();
			CullPlants();   // T4 : la marge commune naît avec la caméra (couches au sol)
		}

		private void UpdateCameraPan(float delta)
		{
			if (_camera == null) return;
			// Polling (Input.IsKeyPressed) et non événement : un MAINTIEN de
			// touche est un état continu, échantillonné chaque frame — comme
			// lire un GPIO dans la boucle plutôt que compter les IRQ de front.
			var dir = Vector2.Zero;
			if (Input.IsKeyPressed(Key.Left))  dir.X -= 1f;
			if (Input.IsKeyPressed(Key.Right)) dir.X += 1f;
			if (Input.IsKeyPressed(Key.Up))    dir.Y -= 1f;
			if (Input.IsKeyPressed(Key.Down))  dir.Y += 1f;
			if (dir == Vector2.Zero) return;
			// PanSpeedPx est en px ÉCRAN/s ; la Position caméra vit en canvas
			// → diviser par le zoom donne un ressenti identique à tout palier.
			DeplacerCamera(_camera.Position + dir.Normalized() * (PanSpeedPx / _camera.Zoom.X) * delta);
		}

		// Le chemin UNIQUE d'un pan (flèches du joueur, banc de pan CUISSON CADRÉE ①) : régulateur
		// à plein régime, position bornée au monde, culling (MargeVue.Mettre + file de cuisson).
		private void DeplacerCamera(Vector2 position)
		{
			NoterCameraBouge();   // plein régime ~1 s (WorldView.Regulateur.cs)
			_camera.Position = ClampToWorld(position);
			// Culling préventif (tronçon ②) : la caméra a réellement bougé (early-out
			// plus haut si aucune flèche) → réévaluer quelles plantes cadre le viewport.
			CullPlants();
		}

		// Borne la caméra à la boîte englobante du monde projeté + marge 10 %
		// (kickoff A·1 : on ne se perd pas dans le gris). Les 4 coins du carré
		// 0..2000 cm projettent x ∈ [−halfW, halfW], y ∈ [0, h] — IDENTIQUE à
		// toute orientation : le quart de tour remappe le carré sur lui-même.
		private static Vector2 ClampToWorld(Vector2 pos)
		{
			float halfW = WorldCm * PxPerCmX;        // 780 px internes
			float h     = WorldCm * PxPerCmY * 2f;   // 780 px internes
			float margin = 0.1f * h;
			pos.X = Mathf.Clamp(pos.X, -halfW - margin, halfW + margin);
			pos.Y = Mathf.Clamp(pos.Y, -margin, h + margin);
			return pos;
		}

		private void StepZoom(int dir)
		{
			if (_camera == null) return;
			int idx = Mathf.Clamp(_zoomIndex + dir, 0, ZoomSteps.Length - 1);
			if (idx == _zoomIndex) return;   // déjà au palier extrême
			NoterCameraBouge();   // plein régime ~1 s (WorldView.Regulateur.cs)
			float oldZ = ZoomSteps[_zoomIndex];
			float newZ = ZoomSteps[idx];
			_zoomIndex = idx;
			// Zoom centré souris (kickoff A·2) : le point canvas sous le
			// curseur doit y RESTER. WorldMouseCanvas rend la souris en canvas du
			// SubViewport (fenêtre → px internes → caméra défaite) ; il suffit de
			// glisser la caméra vers/depuis ce point au ratio des zooms :
			// m = cam + d/oldZ = cam' + d/newZ  ⇒  cam' = m + (cam−m)·oldZ/newZ.
			Vector2 mouse = WorldMouseCanvas();
			_camera.Position = ClampToWorld(
				mouse + (_camera.Position - mouse) * (oldZ / newZ));
			_camera.Zoom = ZoomCamera(newZ);
			CurrentZoom = newZ;
			// LOD plantes (sprint PERF, tronçon ①) : franchir un palier peut changer
			// la REPRÉSENTATION de chaque plante (silhouette ⟷ segments). Comme
			// PlantRenderer._Draw ne tourne que sur QueueRedraw, on force un redraw de
			// toutes les plantes au changement de palier — sans quoi une plante dessinée
			// en segments RESTERAIT en segments après un dézoom. ~500 QueueRedraw,
			// ponctuel (un cran de molette), invisible.
			RedrawAllPlants(changementPalier: true);   // LEVIERS ③
			// Culling préventif (tronçon ②) : le zoom change l'étendue visible → une
			// plante peut sortir/entrer du cadre. Réévalué au même cran de molette.
			CullPlants();
			NoterChangementPalier(oldZ, newZ);   // outil à-coup de zoom (ZoomJournal.cs)
			GD.Print($"[WorldView] zoom ×{newZ}.");
		}

		// Culling préventif des plantes (sprint PERF rendu plantes, tronçon ②).
		// Une plante dont l'emprise projetée est ENTIÈREMENT hors viewport ne doit
		// rien coûter : Visible=false la sort du dessin ET du YSort du SubViewport.
		// C'est une CEINTURE — Godot 4 cull déjà les canvas items hors-écran ; le
		// vrai levier perf du tronçon est le LOD organes. Réévalué au move/zoom
		// caméra et après chaque snapshot (des plantes naissent hors champ), jamais
		// chaque frame. ~500 nœuds, balayage linéaire trivial (mesurer avant
		// d'optimiser : pas de quadtree). Ne touche PAS au picking : FindSegmentGlobal
		// itère _plantNodes indépendamment de Visible, et une plante hors-écran n'est
		// de toute façon pas sous le curseur.
		// D106 T4 : marge PROPORTIONNELLE au cadre avec hystérésis (world/MargeVue.cs,
		// +25 % pour entrer, +50 % pour sortir), testée sur l'EMPRISE projetée de la
		// plante (plus son centre : l'ancienne marge fixe de 400 cm était énorme à
		// ×32). Visible = « dans la marge » : c'est aussi le drapeau que lisent la
		// file de cuisson et la semaine paresseuse (WorldView.Attente.cs).
		private void CullPlants()
		{
			if (_camera == null) return;
			MargeVue.Mettre(VisibleCanvasRect());
			bool entrees = false;
			foreach (var node in _plantNodes.Values)
			{
				if (!IsInstanceValid(node)) continue;
				bool avant = node.Visible;
				bool dedans = MargeVue.Garde(avant, node.EmpriseCanvas);
				if (dedans == avant) continue;
				node.Visible = dedans;
				BakeQueue.VisibiliteChangee(node);
				PlantShadow.MarquerSale();   // l'ombre suit la marge (lot, PERF VUE ③)
				if (dedans) entrees |= EntreeDansMarge(node);
			}
			if (entrees) TrierFileEntree();
		}

		// Rectangle du viewport interne en coordonnées CANVAS (l'espace où vivent
		// les Position des _plantNodes). Centre = position caméra ; demi-taille =
		// (taille du SubViewport / 2) / zoom (diviser les px internes par le zoom
		// donne l'étendue canvas cadrée). Miroir de la transform inversée que
		// WorldMouseCanvas applique à la souris, ici pour le rectangle plein.
		private Rect2 VisibleCanvasRect()
		{
			Vector2 half = ((Vector2)_worldVp.Size / 2f) / _camera.Zoom;
			return new Rect2(_camera.Position - half, half * 2f);
		}

		private void RotateView(int dir)
		{
			if (_lastSnap == null) return;   // monde pas encore construit
			_orientation = (_orientation + dir + 4) % 4;
			NoterCameraBouge();   // plein régime ~1 s (WorldView.Regulateur.cs)
			GD.Print($"[WorldView] rotation vue → orientation {_orientation} "
					 + $"({_orientation * 90}° anti-horaire).");
			RebuildWorld();
		}

		// Reconstruit sol + maison + plantes avec l'orientation courante : tout
		// ce qui a été posé via WorldToScreen a une Position FIGÉE, la
		// re-projection passe donc par une reconstruction (kickoff, pédagogie 2).
		// 1188 polygones + ~170 plantes = instantané, pas d'optimisation.
		// SANS fondu : même semaine vue d'un autre coin, pas des naissances.
		// La caméra ne bouge pas (défaut sobre) : la boîte du monde projeté est
		// la même à toute orientation — suivre le MÊME point monde pendant la
		// rotation (ScreenToWorld existe depuis le volet B) reste une finition
		// pour le sprint UI si le besoin se confirme à l'usage.
		private void RebuildWorld()
		{
			_ground.QueueFree();
			_objects.QueueFree();   // emporte maison, plantes, structures et fondus
			_noeudsAvantRotation = new(_plantNodes);   // leurs fruits cueillis (FruitsSuivis.cs)
			_plantNodes.Clear();
			_structs.Clear();       // nœuds libérés avec _objects → ApplyStructures recrée
			_supportNodes.Clear();  // idem → ApplySupports recrée (supports de grimpe ⑥)
			_containers.Clear();    // idem → ApplyContainers recrée (conteneurs ⑥a)
			ViderAttente();         // semaine paresseuse (T4) : nœuds libérés, snapshot complet ci-dessous

			// Le décor SURVIT à RebuildWorld (enfant direct du SubViewport, non
			// libéré) mais il est INERTE : on le re-Build pour re-projeter au nouvel
			// orient (positions en cm monde → WorldToScreen suit la rotation D35).
			_decorLayer?.Build(Seed);

			BuildGround(_world);
			_objects = new Node2D { Name = "Objects", ZIndex = 10, YSortEnabled = true };
			AddWorld(_objects);
			_objects.AddChild(new PlantShadow(_plantNodes.Values));   // ombres en lot (PERF VUE ③)
			BuildHouse(_world);
			ApplySnapshot(_lastSnap, fade: false);
			_noeudsAvantRotation = null;
			// La heatmap se re-projette au _Draw : un redraw suffit (t6·C).
			_fieldOverlay?.QueueRedraw();
			AppliquerMasqueCouches();   // Ground/Objects recréés → re-masquer (Couches.cs)
		}
	}
}
