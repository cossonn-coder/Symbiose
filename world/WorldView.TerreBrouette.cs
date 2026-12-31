// SYMBIOSE — WorldView.TerreBrouette.cs (partial de WorldView, PETITS CORRECTIFS ④ d)
// LA TERRE DANS LA BROUETTE : le même geste à deux clics que le tas (WorldView.Pelletee.cs), avec une
// source et une arrivée de plus. `creuser` armé :
//  • une pelletée en main, clic sur la brouette → elle y tombe ;
//  • bêche vide, clic sur une brouette qui a de la terre → une pelletée en main, à verser sur
//    n'importe quelle tuile. Brouette vide : le clic creuse derrière elle, comme avant.
// Au jardin on clique la brouette dessinée ; quand elle suit, sa case de l'inventaire fait pareil.
//
// Ce qu'elle porte : `terre` de l'objet au pont, {sortes: {sable: cm, …}, pelletees, libre, mots},
// absente sans terre. Le moteur juge la place, la distance et les brancards ; la vue transmet.
//
// 📖 Pédagogie — le clic passe par ClicSurOutil, donc AVANT la maison et les plantes : la brouette
// garée devant un mur reste prenable. Le survol (ObjetSous) pose la même question, `BrouetteDeTerre`.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		/// <summary>Le mélange : cm par sorte de sol, places libres de la caisse, et les mots du moteur.</summary>
		private sealed record TerreLue(GDict Sortes, int Libre, string Mots);

		private const float CaissePleineCm = 150f;   // dix pelletées de 15 cm
		private bool _grabbedTerre;                  // la terre tenue vient de la brouette
		private bool _brouetteVisee;                 // bêche armée, un clic ici irait à la brouette

		private static TerreLue LireTerre(GDict outil)
		{
			if (!outil.ContainsKey("terre")) return null;
			var t = outil["terre"].AsGodotDictionary();
			return new TerreLue(t["sortes"].AsGodotDictionary(), t["libre"].AsInt32(), t["mots"].AsString());
		}

		private TerreLue TerreBrouette => _outils.TryGetValue(Brouette, out var b) ? b.Terre : null;

		/// <summary>Le mélange pour le dessin : sa couleur, la moyenne des sols qui le font, et la part de
		/// caisse qu'il emplit, de 0 à 1.</summary>
		private static (Color, float) AspectTerre(TerreLue terre)
		{
			if (terre == null) return (Colors.White, 0f);
			float total = 0f;
			Vector3 somme = Vector3.Zero;
			foreach (var (sorte, v) in terre.Sortes)
			{
				Color c = CouleurSol(sorte.AsString());
				float cm = v.AsSingle();
				somme += new Vector3(c.R, c.G, c.B) * cm;
				total += cm;
			}
			somme /= total;
			return (new Color(somme.X, somme.Y, somme.Z), Mathf.Min(1f, total / CaissePleineCm));
		}

		private bool BecheArmee => _gesteIndex >= 0 && Gestes[_gesteIndex].Verb == "creuser";

		/// <summary>Bêche armée : la brouette prendrait-elle un clic, pour donner ou recevoir de la terre ?</summary>
		private bool BrouetteOffreTerre => BecheArmee && (_grabbedTas != null || _grabbedTerre || TerreBrouette != null);

		/// <summary>La brouette dessinée sous `canvas`, si elle prend ce clic ; null sinon.</summary>
		private OutilNode BrouetteDeTerre(Vector2 canvas) =>
			BrouetteOffreTerre && OutilJardinSous(canvas) is { Outil: Brouette } n ? n : null;

		/// <summary>Clic sur la brouette (au jardin) ou sur sa case, bêche armée. Faux : rien à y faire.</summary>
		private bool ClicTerreBrouette()
		{
			if (!BrouetteOffreTerre) return false;
			if (_grabbedTas is var (tuile, r, c))
			{
				_grabbedTas = null;   // saisie consommée
				EnvoyerGeste("porter_terre", new GDict { ["tile"] = tuile, ["r"] = r, ["c"] = c }, new GDict { ["vers"] = Brouette }, null);
			}
			else if (_grabbedTerre) RefusDeuxTemps("verser : elle vient de la brouette, choisissez une parcelle");
			else
			{
				_grabbedTerre = true;
				SaisieDeuxTemps($"pelletée prise dans la brouette ({TerreBrouette.Mots}), cliquez où la verser");
			}
			return true;
		}

		/// <summary>2e clic, la terre venant de la brouette : n'importe quelle parcelle du jardin.</summary>
		private bool ResoudreVerserBrouette(Vector2 sol, GDict prms, out GDict target)
		{
			target = null;
			if (!FindPlot(sol, out string tuile, out int r, out int c))
			{ RefusDeuxTemps("verser : aucune parcelle ici (chemin/maison)"); return false; }
			target = new GDict { ["tile"] = tuile, ["r"] = r, ["c"] = c };
			prms["depuis"] = Brouette;
			_grabbedTerre = false;   // saisie consommée
			return true;
		}
	}
}
