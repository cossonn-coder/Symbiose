// SYMBIOSE — CoupeTrou.cs (LIRE SOUS TERRE ④, EX-43)
// Ce que le pont dit d'un TROU (`coupe`, pont 0.6.64, format en tête de
// `tools/simserver/trou_pont.py`), relu en types C# : trois étages de terre, leur eau, les racines
// qui y passent, et les réseaux de champignons du haut. Aucune règle ici : on range, c'est tout.
//
// 📖 Pédagogie — le pont donne la place d'une plante DANS SA tuile, qui peut être la voisine.
// `Vers` est donc calculé ici, avec l'origine des deux tuiles : du centre du trou au pied de la
// plante, en cm du monde. C'est lui qui dit de quel côté ses racines arrivent.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	/// <summary>Les racines d'une plante à un étage. `Cle` = identité stable de la plante.</summary>
	public readonly record struct RacinesVues(string Cle, Vector2 Vers, bool Ligneux, float Densite);

	/// <summary>Un étage : nature de la terre, part de la réserve d'eau, gorgé ou non.</summary>
	public sealed record EtageVu(string Terre, float Eau, bool Gorge, List<RacinesVues> Racines);

	public sealed class CoupeTrou
	{
		public string Tuile { get; private init; }
		public int R { get; private init; }
		public int C { get; private init; }
		/// <summary>De haut en bas : 0-20, 20-60, 60-200 cm.</summary>
		public EtageVu[] Etages { get; private init; }
		/// <summary>Réseaux BLANCS : le plus dense des trois, comme `reseau_coupe` de la bêche.</summary>
		public float FilsBlancs { get; private init; }
		/// <summary>Cordons noirs du parasite.</summary>
		public float Parasite { get; private init; }
		/// <summary>Centre de la parcelle, cm du monde.</summary>
		public Vector2 Centre { get; private init; }

		public static CoupeTrou Lire(GDict d, Dictionary<string, Vector2> origines)
		{
			string tuile = d["tile"].AsString();
			int r = d["r"].AsInt32(), c = d["c"].AsInt32();
			Vector2 centre = origines[tuile] + new Vector2(c + 0.5f, r + 0.5f) * WorldView.PlotCm;
			var etages = new List<EtageVu>();
			foreach (var ev in d["etages"].AsGodotArray())
			{
				var e = ev.AsGodotDictionary();
				var racines = new List<RacinesVues>();
				foreach (var pv in e["racines"].AsGodotArray())
				{
					var p = pv.AsGodotDictionary();
					string chez = p["tile"].AsString();
					var pied = new Vector2(p["x_cm"].AsSingle(), p["y_cm"].AsSingle());
					racines.Add(new RacinesVues($"{chez}|{p["species"].AsString()}|{pied.X}|{pied.Y}",
						origines[chez] + pied - centre, p["ligneux"].AsBool(), p["densite"].AsSingle()));
				}
				etages.Add(new EtageVu(e["terre"].AsString(), e["eau"].AsSingle(), e["gorge"].AsBool(), racines));
			}
			var res = d["reseaux"].AsGodotDictionary();
			return new CoupeTrou
			{
				Tuile = tuile, R = r, C = c, Centre = centre, Etages = etages.ToArray(),
				FilsBlancs = Mathf.Max(res["racines"].AsSingle(), Mathf.Max(res["bois"].AsSingle(), res["humus"].AsSingle())),
				Parasite = res["parasite"].AsSingle(),
			};
		}
	}
}
