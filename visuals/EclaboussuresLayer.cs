// SYMBIOSE — EclaboussuresLayer.cs (sprint GESTES LISIBLES ③, conception §3.2)
// Les ÉCLABOUSSURES de pluie au sol : quand la météo du snapshot est une averse
// (Pluie prolongée / Orage), des gouttes rebondissent sur les tuiles du jardin, en
// nombre ∝ la charge de l'épisode (MeteoPlantes.Pluie, tirée de `weather.intensity`).
// Hors pluie : rien n'est dessiné et la couche dort (aucune image redessinée).
//
// 📖 Pédagogie — un effet TRANSITOIRE de vue, pas un état : il ne lit qu'un fait du
// snapshot (il pleut, plus ou moins fort) et le rejoue en petites animations. Chaque
// « emplacement » i tire une goutte par cycle de `Periode` s ; son point de chute
// est un hash de (i, n° de cycle) → déterministe, aucune Random. Nombre BORNÉ
// (`MaxGouttes`) et un seul lot (un envoi GPU) par image, quelle que soit l'averse.
// Les gouttes ne tombent que dans le cadre visible et sur une tuile (pas sur la
// maison ni les chemins hors jardin) : `ScreenToWorld` ramène le point au sol.
//
// SOL & MÉTÉO EN SPLATS ⑥ : la goutte est la COURONNE CUITE (tools/splat/recettes/
// meteo.js, 4 temps : impact, couronne qui monte, gouttelettes, onde), posée par
// PiecesSol à sa taille réelle au palier, PLAFONNÉE à ×8 (décision E2) : à ×16-×32 la
// pièce ×8 garde son grain (1 texel = 1 px interne) ; sous ×2 (plancher : 3 texels) la
// pièce ×2 sert. Interrupteur Maj+F11 ou pièce
// absente → les trois temps en points d'avant.

using System;
using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class EclaboussuresLayer : Node2D
	{
		private const int MaxGouttes = 90;      // à charge pleine (Orage fort)
		private const float Periode = 0.5f;     // s : vie d'une éclaboussure
		private const float MinZoom = 1f;       // sous ×1 : trop petit pour se lire

		private readonly List<(string Id, Rect2 Monde)> _tuiles = new();
		private Func<string, int, int, float> _relief;
		private readonly LotTriangles _lot = new();
		private float _t;
		private bool _actif;
		private const string Couronne = "meteo_couronne";
		private static readonly string[] Recettes = { Couronne };
		private PiecesSol.Jeu _jeu;   // jeu de l'image ; null = ancien dessin
		private int _pal;

		/// <summary>Tuiles du jardin (rectangles MONDE en cm) + recalage relief.</summary>
		public void Init(IEnumerable<(string Id, Rect2 Monde)> tuiles, Func<string, int, int, float> relief)
		{
			_tuiles.Clear();
			_tuiles.AddRange(tuiles);
			_relief = relief;
		}

		public override void _Process(double delta)
		{
			bool actif = MeteoPlantes.Pluie > 0f && WorldView.CurrentZoom >= MinZoom;
			if (actif) _t += (float)delta;
			if (actif || _actif) QueueRedraw();   // une dernière image pour s'effacer
			_actif = actif;
		}

		public override void _Draw()
		{
			_lot.Vider();
			_jeu = _actif ? JeuCouronne() : null;
			Material = _jeu != null ? PiecesSol.Materiau : null;
			if (_actif) Peindre();
			_lot.Dessiner(this, _jeu?.Tex);
		}

		private void Peindre()
		{
			int n = Mathf.RoundToInt(MaxGouttes * MeteoPlantes.Pluie);
			Rect2 vis = MargeVue.Visible;
			for (int i = 0; i < n; i++)
			{
				// Déphasage propre à l'emplacement : les gouttes ne battent pas ensemble.
				uint hi = (uint)i * 2654435761u;
				float phase = (hi >> 8 & 0xffff) / 65536f * Periode;
				int cycle = (int)((_t + phase) / Periode);
				float u = (_t + phase) / Periode - cycle;
				uint h = hi ^ (uint)cycle * 40503u;
				h ^= h >> 15; h *= 2246822519u; h ^= h >> 13;
				Vector2 p = vis.Position + vis.Size * new Vector2((h & 0xffff) / 65536f, (h >> 16) / 65536f);
				if (!AuSol(p, out float rise)) continue;
				Goutte(p - new Vector2(0f, rise), u);
			}
		}

		// Le point canvas tombe-t-il sur une tuile ? (et de combien le sol y est haussé)
		private bool AuSol(Vector2 canvas, out float rise)
		{
			Vector2 w = WorldView.ScreenToWorld(canvas);
			foreach (var (id, m) in _tuiles)
			{
				if (!m.HasPoint(w)) continue;
				int r = (int)((w.Y - m.Position.Y) / WorldView.PlotCm);
				int c = (int)((w.X - m.Position.X) / WorldView.PlotCm);
				rise = _relief?.Invoke(id, r, c) ?? 0f;
				return true;
			}
			rise = 0f;
			return false;
		}

		// ⑥ : jeu de la couronne au palier min(zoom, 8), pas sous son plancher (null = ancien dessin).
		private PiecesSol.Jeu JeuCouronne()
		{
			PiecesSol.Tic();
			// STYLISATION ② : la DENSITÉ (échelle), plus le palier affiché — JeuDe ne convertit plus.
			float p = Mathf.Clamp(WorldView.ZoomDensite, PiecesSol.PalierLisible(Couronne), WorldView.DensiteMax);
			if (float.IsInfinity(p)) return null;
			var jeu = PiecesSol.JeuDe("eclaboussures", Recettes, p);
			if (jeu == null || !jeu.A(Couronne)) return null;
			_pal = PaletteIndexee.Palette(Palette16.Eclaboussure);
			return jeu;
		}

		// Trois temps : la goutte touche (un point), la couronne gicle (deux grains qui
		// montent), l'onde s'étale (deux grains écartés, pâlissants). ⑥ : quatre poses cuites.
		private void Goutte(Vector2 p, float u)
		{
			if (_jeu != null)
			{
				int pose = u < 0.2f ? 0 : u < 0.45f ? 1 : u < 0.7f ? 2 : 3;
				float a = u < 0.7f ? 0.9f : 0.9f * (1f - u) / 0.3f;
				PiecesSol.Poser(_lot, _jeu, new PiecesSol.Cle(Couronne, 100, 0, 0, pose), p,
					PiecesSol.Code(_pal, a), WorldView.ZoomDensite);
				return;
			}
			Color col = Palette16.Eclaboussure;
			if (u < 0.3f)
			{
				col.A = 0.9f;
				TracesSolMotifs.Px(_lot, p, col);
			}
			else if (u < 0.65f)
			{
				col.A = 0.85f;
				TracesSolMotifs.Px(_lot, p + new Vector2(-1f, -1f), col);
				TracesSolMotifs.Px(_lot, p + new Vector2(1f, -1f), col);
				TracesSolMotifs.Px(_lot, p + new Vector2(0f, -2f), col);
			}
			else
			{
				col.A = 0.6f * (1f - u) / 0.35f;
				TracesSolMotifs.Px(_lot, p + new Vector2(-2f, 0f), col);
				TracesSolMotifs.Px(_lot, p + new Vector2(2f, 0f), col);
			}
		}
	}
}
