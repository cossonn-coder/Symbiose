// SYMBIOSE — WorldView.Brouette.cs (partial de WorldView, sprint BROUETTE ②, D153 §5)
// LA BROUETTE AU JARDIN et ce qu'elle pousse. Le moteur (sim/brouette.py) dit où elle est ; la vue la montre :
//  • lieu `suit` : elle est au point du dernier geste. La vue la GARE à côté (à droite à l'écran, sinon à gauche,
//    sinon devant), pour ne couvrir ni la plante travaillée ni un bâtiment ; aucun geste encore fait → rien au sol,
//    seule sa case au bout de l'inventaire dit qu'elle est là ;
//  • clic dessus, mains libres : au jardin → elle suit ; elle suit → on la laisse où on la voit ;
//  • chargée (outils sur soi) → la caisse se remplit ; le broyeur y trône ;
//  • la terre qu'elle porte se voit toujours, laissée ou non (WorldView.TerreBrouette.cs).
//
// LE BROYEUR (`places` ≥ 2 = une machine qui se pousse) : sans brouette qui serve, ou bras pleins, on ne le prend pas ;
// on travaille À CÔTÉ de lui. Armer « broyer » ne demande donc rien au moteur dans ce cas : il dirait « trop lourd »
// alors que le geste peut réussir. C'est au clic qu'il juge la distance (`refus: "outil_trop_lourd"`).
//
// 📖 Pédagogie : le décalage est choisi à l'ÉCRAN (px canvas) puis ramené au MONDE : quelle que soit la vue tournée
// (D35), la brouette reste sur le côté de la plante, jamais devant. Poser l'objet envoie ce point-là : rien ne saute.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const string Brouette = "brouette";
		private const float GareCm = 115f, DemiBrouetteCm = 68f, MargeGareCm = 15f;

		private bool _brouetteAuSol;   // elle suit ET un geste lui a donné un point

		private bool BrouetteSuit => _outils.TryGetValue(Brouette, out var b) && b.Lieu == "suit";

		/// <summary>Elle suit, brancards entiers (moteur : `brouette.sert`).</summary>
		private bool BrouetteSert => BrouetteSuit && System.Array.IndexOf(_outils[Brouette].Etat, "manche_casse") < 0;

		/// <summary>L'outil a-t-il un nœud au sol du jardin ?</summary>
		private bool AuSol(OutilLu o) => o.Lieu == "jardin" || (o.Id == Brouette && o.Lieu == "suit" && _brouetteAuSol);

		/// <summary>AppliquerOutils : remplace le point du dernier geste par la place où on la gare.</summary>
		private void GarerBrouette()
		{
			_brouetteAuSol = BrouetteSuit && _outils[Brouette].MondeCm != Vector2.Zero;   // null au pont → zéro
			if (!_brouetteAuSol) return;
			var b = _outils[Brouette];
			Vector2 c = WorldToScreen(b.MondeCm.X, b.MondeCm.Y);
			float dx = GareCm * PxPerCmX;
			foreach (var d in new[] { new Vector2(dx, 0f), new Vector2(-dx, 0f), new Vector2(0f, dx * 0.6f), new Vector2(0f, -dx * 0.6f) })
			{
				Vector2 p = ScreenToWorld(c + d);
				if (!PlaceLibre(p)) continue;
				_outils[Brouette] = b with { MondeCm = p };
				return;
			}
		}

		// Tout son long tient-il dans le monde, hors de la maison et de l'Atelier ? (Dessinée ∥ à l'axe « \ » de l'écran.)
		private bool PlaceLibre(Vector2 p)
		{
			Vector2 c = WorldToScreen(p.X, p.Y), demi = new(DemiBrouetteCm * PxPerCmX, DemiBrouetteCm * PxPerCmY);
			foreach (var q in new[] { p, ScreenToWorld(c - demi), ScreenToWorld(c + demi) })
			{
				if (q.X < 0f || q.Y < 0f || q.X > WorldCm || q.Y > WorldCm) return false;
				if (Dedans(_world, "house", "footprint_cm", q) || Dedans(JoueurAffiche(), "atelier", "rect", q)) return false;
			}
			return true;
		}

		// q dans le rectangle `bloc.cle` du snapshot (marge comprise) ; clé absente → faux.
		private static bool Dedans(GDict d, string bloc, string cle, Vector2 q)
		{
			if (d == null || !d.ContainsKey(bloc) || d[bloc].VariantType != Variant.Type.Dictionary) return false;
			var g = d[bloc].AsGodotDictionary();
			if (!g.ContainsKey(cle)) return false;
			float[] r;
			if (g[cle].VariantType == Variant.Type.Array) r = g[cle].AsFloat32Array();
			else
			{
				var c = g[cle].AsGodotDictionary();   // l'Atelier dit ses bords par nom
				r = System.Array.ConvertAll(new[] { "x0_cm", "y0_cm", "x1_cm", "y1_cm" }, k => (float)c[k].AsDouble());
			}
			return q.X > r[0] - MargeGareCm && q.Y > r[1] - MargeGareCm && q.X < r[2] + MargeGareCm && q.Y < r[3] + MargeGareCm;
		}

		/// <summary>Ce qu'on voit dans la caisse : null (vide, ou elle ne suit pas), « outils », « broyeur ».</summary>
		private string ChargeBrouette()
		{
			if (!BrouetteSuit) return null;
			var portes = OutilsPortes();
			return portes.Count == 0 ? null : portes.Exists(o => o.Places > 1) ? "broyeur" : "outils";
		}

		/// <summary>Clic sur la brouette qui SUIT : on la laisse là où on la voit. Faux si elle ne suit pas (on la prend).</summary>
		private bool LaisserBrouette()
		{
			if (!BrouetteSuit) return false;
			Vector2 p = _outils[Brouette].MondeCm;
			if (CommandeOutil(() => _bridge.PoserOutil(Brouette, p.X, p.Y), "laisser la brouette")) _retombeSiRefus = Brouette;
			return true;
		}

		/// <summary>`verbe` demande-t-il une machine qu'on ne peut pas emmener maintenant ? Alors on va travailler près d'elle.</summary>
		private bool SertSurPlace(string verbe)
		{
			if (!_gestesOutil.TryGetValue(verbe, out string id) || !_outils.TryGetValue(id, out var o) || o.Places < 2) return false;
			if (o.Lieu is "main" or "porte" or "boite") return false;
			int pris = 0;
			foreach (var p in OutilsPortes()) pris += p.Places;
			return !BrouetteSert || pris + o.Places > _capaciteOutils || TerreBrouette?.Libre < o.Places;
		}

		private string MotSurPlace(string id) => $"{NomObjet(id)} : trop lourd à porter, travaille près de lui"
			+ (BrouetteSert ? ", ou fais de la place dans la brouette" : ", ou emmène-le dans une brouette");

		/// <summary>Réponse `refus: "outil_trop_lourd"` : la phrase du bandeau ; null pour toute autre réponse.</summary>
		private static string MotRefusLourd(GDict res) =>
			res.ContainsKey("refus") && res["refus"].VariantType == Variant.Type.String && res["refus"].AsString() == "outil_trop_lourd"
				? $"trop loin du {NomObjet(res["outil_requis"].AsString())}, et il est trop lourd à porter : il faudrait une brouette pour l'amener"
				: null;
	}
}
