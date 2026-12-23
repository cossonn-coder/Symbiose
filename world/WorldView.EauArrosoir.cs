// SYMBIOSE — WorldView.EauArrosoir.cs (partial de WorldView, sprint EAU DE L'ARROSOIR ②, D153 §6)
// OÙ L'ON REMPLIT L'ARROSOIR, et ce qu'on lit de son eau. Le moteur (sim/eau_arrosoir.py) juge tout ; la vue
// montre le puits, dit la source cliquée et peint le niveau :
//  • PUITS (`world.puits`, init) : un nœud au centre de la margelle, reconstruit avec la maison (rotation D35) ;
//    un clic sur lui → `remplir puits` ;
//  • RIVIÈRE de lisière : un clic sur l'EAU DESSINÉE (DecorLayer.EauRiviereA, la même géométrie que le ruban)
//    → `remplir riviere` ;
//  • NIVEAU (`player.outils[*].eau`) : un mot de plus dans l'état de l'outil ; case, curseur et cache d'icônes
//    suivent (IconesOutils.Eau.cs). Arroser à vide : le refus du moteur joue le « non » ordinaire.
//
// QUI PREND LE CLIC : les sources répondent mains libres ou « arroser » armé. Un AUTRE geste armé garde son clic
// (endiguer et dériver visent la rivière, on bêche au ras de la margelle) : remplir coûte de la Vigueur, il ne
// doit jamais partir par accident. Le survol interroge les mêmes tests (WorldView.ObjetsCliquables.cs).
// La rivière demande l'arrosoir sur soi (sinon elle reste un décor) ; le puits répond toujours, le moteur dit
// ce qui manque. Lecture TOLÉRANTE : clés absentes (smoke, bancs, vieux pont) → ni puits, ni niveau.
//
// 📖 Pédagogie : la zone de clic du puits n'est pas son rectangle englobant. Entre les montants on voit les
// plantes de derrière, et on doit pouvoir les arroser : la zone est la margelle, plus la colonne du seau.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const string Arrosoir = "arrosoir";
		private const float DemiSeauCm = 20f;       // colonne du seau et du tambour (zone de clic)

		private PuitsNode _puits;
		private bool _remplissage;                  // la commande partie est un `remplir` (réponse en vol)

		/// <summary>BuildHouse (construction et rotation) : le puits à sa place MONDE.</summary>
		private void BuildPuits(GDict world)
		{
			_puits = null;
			if (!world.ContainsKey("puits") || world["puits"].VariantType != Variant.Type.Dictionary) return;
			var g = world["puits"].AsGodotDictionary();
			float x = (float)g["x_cm"].AsDouble(), y = (float)g["y_cm"].AsDouble();
			_puits = new PuitsNode { Name = "Puits", Position = WorldToScreen(x, y), ZIndex = ZObjet(x, y) };
			_objects.AddChild(_puits);
		}

		/// <summary>AppliquerOutils : `eau` d'un outil → mot d'état de son icône ; null s'il n'en contient pas.</summary>
		private static string MotEau(GDict outil) =>
			!outil.ContainsKey("eau") || outil["eau"].VariantType != Variant.Type.String ? null : outil["eau"].AsString() switch
			{
				"vide" => "eau_vide", "bas" => "eau_bas", "à moitié" => "eau_moitie", "plein" => "eau_plein", _ => null,
			};

		// Mains libres, ou le geste que l'eau sert (cf. en-tête).
		private bool SourceEcoute => _gesteIndex < 0 || Gestes[_gesteIndex].Verb == "arroser";

		/// <summary>Le puits sous la souris (margelle ou seau) → sa zone, que le survol surligne ; null sinon, ou si la
		/// maison ou l'Atelier passe devant lui à cet endroit.</summary>
		private ObjetVise? PuitsSous(Vector2 canvas)
		{
			if (!SourceEcoute || !IsInstanceValid(_puits) || _puits.GetParent() != _objects) return null;
			Vector2 d = canvas - _puits.Position;
			float rx = PuitsNode.RayonCm * Mathf.Sqrt2 * PxPerCmX, ry = PuitsNode.RayonCm * Mathf.Sqrt2 * PxPerCmY;
			bool margelle = Mathf.Abs(d.X) <= rx && d.Y <= ry && d.Y >= -PuitsNode.MargelleCm * PxPerCmZ - ry;
			bool seau = Mathf.Abs(d.X) <= DemiSeauCm * PxPerCmX && d.Y <= 0f && d.Y >= -PuitsNode.HautCm * PxPerCmZ;
			if (!margelle && !seau) return null;
			if (_puits.ZIndex == ZDerriereMaison && ClicSurMaison(canvas)) return null;
			if (AtelierSous(canvas) != null && _atelierNode.Position.Y > _puits.Position.Y) return null;
			return new ObjetVise("puits", _puits.Position, 2f * PuitsNode.RayonCm * PxPerCmX + SurligneMargePx);
		}

		/// <summary>L'eau de la rivière sous la souris, l'arrosoir sur soi → le demi-mètre d'eau visé ; null sinon.</summary>
		private ObjetVise? RiviereSous(Vector2 canvas)
		{
			if (!SourceEcoute || _decorLayer == null || !_outils.TryGetValue(Arrosoir, out var a) || a.Lieu is not ("main" or "porte")) return null;
			Vector2 w = ScreenToWorld(canvas);
			if (!_decorLayer.EauRiviereA(w) || ClicSurMaison(canvas)) return null;
			Vector2 c = ((w / PlotCm).Floor() + new Vector2(0.5f, 0.5f)) * PlotCm;
			return new ObjetVise("riviere", WorldToScreen(c.X, c.Y), PlotCm * PxPerCmX);
		}

		/// <summary>Clic gauche sur le puits ou sur l'eau de la rivière : remplir l'arrosoir.</summary>
		private bool ClicSurPuits(Vector2 canvas) => PuitsSous(canvas) != null && Remplir(() => _bridge.Remplir("puits"), "puits");
		private bool ClicSurRiviere(Vector2 canvas) => RiviereSous(canvas) != null && Remplir(() => _bridge.Remplir("riviere"), "riviere");

		// Mains libres : l'arrosoir passe en main (moteur), son geste s'arme à la réponse (ApresPriseOutil).
		private bool Remplir(System.Func<GDict> appel, string source)
		{
			if (!CommandeOutil(appel, $"remplir ({source})")) return true;   // créneau pris : dit au bandeau
			_remplissage = true;
			if (_gesteIndex < 0) _armerApresPrise = Arrosoir;
			return true;
		}
	}
}
