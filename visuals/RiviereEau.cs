// SYMBIOSE — RiviereEau.cs (sprint RIVIÈRE & CHEMIN EN SPLATS ③)
// Nœud ENFANT de DecorLayer : la rivière de lisière (lit + eau) en UN DrawMesh, au shader
// `eau_riviere.gdshader`. La géométrie (ruban du lit, sommets codés) est construite par
// DecorLayer.Riviere.cs avec les mailles du décor (une par palier) ; ce nœud ne fait
// qu'AFFICHER la maille publiée et tenir ses uniforms à jour :
//   · palier de densité, soleil, orientation D35 (même grille et même modelé que le tapis) ;
//   · matériaux de tapis résidents (TapisMateriaux.Courant : sable_gravier, terre_fine),
//     palettes « gravier_riviere » et « vase » de la LUT (RampesDa, une source chromatique) ;
//   · signaux de l'eau, MÊMES sources que la mare : vent (WindWave, direction aval écran
//     de PuddleLayer), pluie (MeteoPlantes.Pluie) ;
//   · glace de bord : `froid` dérivé de `weather.t_air` AU SNAPSHOT (SetAir), jamais par image.
//
// 📖 Pédagogie — pourquoi un nœud et pas le lot du décor : un CanvasItem n'a qu'UN
// matériau. Le décor peint ses pièces au shader indexé ; l'eau a besoin du sien. Un
// enfant dessiné juste après le parent = une couche intercalée : au-dessus du tapis de
// prairie (les touffes ne mangent pas l'eau), sous les berges (nœud « Rives », dessiné
// après celui-ci). Chaque écriture d'uniform n'a lieu qu'au CHANGEMENT de sa valeur :
// le courant, les rides et les ronds vivent dans le shader (TIME), 0 redessin par image.
// Déterministe, purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class RiviereEau : Node2D
	{
		private const string ShaderPath = "res://visuals/eau_riviere.gdshader";
		// Glace de bord (R3) : rien au-dessus de SeuilGlaceC, bande maximale à FroidMaxC
		// (placeholders F5 ; le moteur gèle la mare dès 0 °C, la rivière qui coule tient mieux).
		private const float SeuilGlaceC = -2f, FroidMaxC = -12f;

		private ShaderMaterial _mat;
		private ArrayMesh _mesh;
		private float _uZoom = -1f, _uVent = -1f, _uPluie = -1f, _uFroid = -1f;
		private Vector2 _uDir, _uSoleil = new(float.NaN, 0f);
		private int _uOrient = -1, _uVersion = -1, _uGen = -1;

		public override void _Ready()
		{
			_mat = new ShaderMaterial { Shader = GD.Load<Shader>(ShaderPath) };
			_mat.SetShaderParameter("eau", PuddleLayer.Rampe("eau_mare"));
			_mat.SetShaderParameter("glace", PuddleLayer.Rampe("glace"));
			_mat.SetShaderParameter("lut", PaletteIndexee.Lut);
			Material = _mat;
		}

		/// <summary>Maille de la rivière du palier affiché (null = pas de rivière en splats).</summary>
		public void Afficher(ArrayMesh mesh)
		{
			if (mesh == _mesh) return;
			_mesh = mesh;
			QueueRedraw();
		}

		/// <summary>Bloc `weather` du snapshot : `t_air` → part de glace de bord (0..1).</summary>
		public void SetAir(Godot.Collections.Dictionary weather)
		{
			float f = 0f;
			if (weather != null && weather.ContainsKey("t_air"))
				f = Mathf.Clamp((SeuilGlaceC - (float)weather["t_air"].AsDouble()) / (SeuilGlaceC - FroidMaxC), 0f, 1f);
			if (f == _uFroid || _mat == null) return;
			_uFroid = f;
			_mat.SetShaderParameter("froid", f);
		}

		public override void _Draw()
		{
			if (_mesh != null) DrawMesh(_mesh, null);
		}

		public override void _Process(double delta)
		{
			if (_mesh == null || !IsVisibleInTree()) return;
			float z = WorldView.ZoomDensite;
			if (z != _uZoom) { _uZoom = z; _mat.SetShaderParameter("zoom", z); }
			Vector2 sol = PaletteIndexee.Soleil;
			if (!float.IsNaN(sol.X) && !sol.IsEqualApprox(_uSoleil)) { _uSoleil = sol; _mat.SetShaderParameter("soleil", sol); }
			if (_uOrient != WorldView.OrientationVue)
			{
				_uOrient = WorldView.OrientationVue;
				_mat.SetShaderParameter("orientation", _uOrient);
			}
			if (_uGen != PaletteIndexee.Generation)   // LUT vidée : les n° de palette ont changé
			{
				_uGen = PaletteIndexee.Generation;
				_mat.SetShaderParameter("pal_gravier", PaletteIndexee.PaletteNommee("gravier_riviere"));
				_mat.SetShaderParameter("pal_vase", PaletteIndexee.PaletteNommee("vase"));
			}
			PoserMateriaux();
			float vent = WindWave.Active ? WindWave.Force : 0f;
			if (vent != _uVent) { _uVent = vent; _mat.SetShaderParameter("vent_force", vent); }
			if (vent > 0f)
			{
				Vector2 d = PuddleLayer.AvalEcran();
				if (d != _uDir) { _uDir = d; _mat.SetShaderParameter("vent_dir", d); }
			}
			float pluie = MeteoPlantes.Pluie;
			if (pluie != _uPluie) { _uPluie = pluie; _mat.SetShaderParameter("pluie", pluie); }
		}

		// Jeu de matériaux du palier (TapisSol le pompe) : posé à chaque permutation.
		private void PoserMateriaux()
		{
			var j = TapisMateriaux.Courant;
			int v = j == null ? -1 : TapisMateriaux.Version;
			if (v == _uVersion) return;
			_uVersion = v;
			_mat.SetShaderParameter("mat_ok", j != null);
			if (j == null) return;
			_mat.SetShaderParameter("z_mat", j.Z);
			_mat.SetShaderParameter("cellule", j.Cellule);
			_mat.SetShaderParameter("origine_px", j.Origine);
			_mat.SetShaderParameter("variantes", j.Variantes);
			_mat.SetShaderParameter("mat_gravier", j.Tex["sable_gravier"]);
			_mat.SetShaderParameter("mat_vase", j.Tex["terre_fine"]);
		}
	}
}
