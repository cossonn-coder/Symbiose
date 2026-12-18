// SYMBIOSE — WorldView.Boite.cs (partial de WorldView, sprint OUTILS INCARNÉS ⑦, D13/D17)
// LA BOÎTE AUX LETTRES et son CHEMIN (conception §5) :
//  • la boîte est posée au point MONDE du pont (`world.boite_aux_lettres`, init), en
//    lisière devant la maison ; son drapeau et ses colis suivent `player.boite` ;
//  • un clic sur la boîte PREND les colis (`prendre_colis` : l'outil passe en main) et
//    OUVRE le Courrier (ouvrir le Courrier lit les lettres : le drapeau retombe au
//    snapshot suivant — règle du moteur) ;
//  • le chemin de terre est peint dans la lisière (DecorLayer.Chemin.cs), dans l'axe de
//    la polyligne du pont.
// Lecture TOLÉRANTE : `boite_aux_lettres` / `boite` absents ou nuls (smoke, bancs, vieux
// pont) → ni boîte ni chemin.
//
// 📖 Pédagogie Godot : comme la girouette, l'ÉTAT (drapeau, colis) vit ici dans des champs
// et le NŒUD est recréé à chaque construction de la maison (rotation D35) — il naît dans
// le bon état.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const float BoitePickCm = 45f, BoiteHautClicCm = 60f;   // zone de clic (poteau + boîte)
		private BoiteAuxLettresNode _boite;
		private bool _boiteDrapeau;
		private int _boiteColis;

		// Lecture du bloc `world.boite_aux_lettres` (null si absent).
		private static GDict GeometrieBoite(GDict world) =>
			world != null && world.ContainsKey("boite_aux_lettres")
			&& world["boite_aux_lettres"].VariantType == Variant.Type.Dictionary
				? world["boite_aux_lettres"].AsGodotDictionary() : null;

		private static int CoteIndex(string cote) => cote switch
		{
			"nord" => 0, "est" => 1, "sud" => 2, "ouest" => 3, _ => -1,
		};

		/// <summary>MonterMonde, avant le Build du décor : le chemin traverse la lisière.</summary>
		private void PoserCheminDansLaLisiere(GDict world)
		{
			var g = GeometrieBoite(world);
			if (g == null || _decorLayer == null) return;
			int cote = CoteIndex(g["cote"].AsString());
			var fin = g["chemin"].AsGodotArray()[^1].AsGodotArray();   // point au bord du monde
			float u = cote == 0 || cote == 2 ? (float)fin[0].AsDouble() : (float)fin[1].AsDouble();
			_decorLayer.PoserChemin(cote, u);
		}

		/// <summary>BuildHouse (construction et rotation) : la boîte, dans son état courant.</summary>
		private void BuildBoiteAuxLettres(GDict world)
		{
			var g = GeometrieBoite(world);
			if (g == null) return;
			var p = new Vector2((float)g["x_cm"].AsDouble(), (float)g["y_cm"].AsDouble());
			int cote = CoteIndex(g["cote"].AsString());
			float leve = FindPlot(p, out string t, out int r, out int c) ? ReliefRiseAtPlot(t, r, c) : 0f;
			_boite = new BoiteAuxLettresNode
			{
				Name = "BoiteAuxLettres", MondeCm = p,
				Position = WorldToScreen(p.X, p.Y) - new Vector2(0f, leve),
				ZIndex = ZObjet(p.X, p.Y),
				AxeColis = cote == 0 || cote == 2 ? Vector2.Right : Vector2.Down,
			};
			_boite.PoserEtat(_boiteDrapeau, _boiteColis);
			_objects.AddChild(_boite);
			var (hx, hy, bas, haut) = _boite.BoiteOmbre();   // OMBRES MURS ③ (D156) : ombres reçues
			OmbresRecues.Poser(_boite, _plantNodes.Values, p, hx, hy, bas, haut);
		}

		/// <summary>`player.boite` = {drapeau, colis} (None hors mondes de jeu).</summary>
		private void AppliquerBoite(GDict pl)
		{
			if (!pl.ContainsKey("boite") || pl["boite"].VariantType != Variant.Type.Dictionary) return;
			var b = pl["boite"].AsGodotDictionary();
			_boiteDrapeau = b["drapeau"].AsBool();
			_boiteColis = b["colis"].AsGodotArray().Count;
			if (IsInstanceValid(_boite)) _boite.PoserEtat(_boiteDrapeau, _boiteColis);
		}

		/// <summary>Clic gauche sur la boîte, MAINS LIBRES (RELIQUATS INVENTAIRE ① R2 : geste armé →
		/// le clic va au geste) : prendre les colis puis ouvrir le Courrier.</summary>
		private bool ClicSurBoite(Vector2 canvas)
		{
			if (_gesteIndex >= 0 || BoiteSous(canvas) is not ObjetVise) return false;
			if (_boiteColis > 0) CommandeOutil(() => _bridge.PrendreColis(), "prendre le colis");
			OuvrirConsultation("Courrier");
			return true;
		}
	
		/// <summary>La boîte sous la souris (deux disques : le pied et le haut) → sa zone de clic,
		/// que le survol surligne (ObjetsCliquables) ; null sinon.</summary>
		private ObjetVise? BoiteSous(Vector2 canvas)
		{
			if (!IsInstanceValid(_boite) || _boite.GetParent() != _objects) return null;
			Vector2 haut = _boite.Position - new Vector2(0f, BoiteHautClicCm * PxPerCmZ);
			float r = Mathf.Max(OutilPickMinPx * 1.5f, BoitePickCm * PxPerCmX);
			if (canvas.DistanceTo(haut) > r && canvas.DistanceTo(_boite.Position) > r) return null;
			return new ObjetVise("boite", (haut + _boite.Position) / 2f, DemiLosange(2f * r, 2f * r + haut.DistanceTo(_boite.Position)));
		}
	}
}
