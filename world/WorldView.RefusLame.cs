// SYMBIOSE — WorldView.RefusLame.cs (partial de WorldView, sprint LAMES BORNÉES ③, D165)
// LE REFUS DE BORNE : la lame tenue ne tranche pas une branche trop grosse pour elle
// (sécateur ≤ 2 cm, coupe-branches ≤ 4,5 cm ; la scie n'a pas de plafond). Le moteur refuse
// SANS dépense et le dit par un CODE (`result.refus == "borne"`, pont 0.6.39) + la cible
// (`result.segment`) ; la vue n'a pas à lire le message. Elle fait clignoter UNE fois en rouge :
//   • le CURSEUR (l'outil tenu, ou l'icône du geste) ;
//   • la case du geste dans la PALETTE ;
//   • la BRANCHE visée (PlantRenderer.ClignoterRefus).
// Le message court du moteur (« trop gros pour le sécateur ») passe au HUD comme tout refus.
// Aucun chiffre, aucune barre (philo #5) : le joueur apprend la borne par le geste, et va
// chercher l'outil plus fort. Ce rouge REMPLACE la secousse du « non » (un seul signe).
//
// 📖 Pédagogie Godot/C# : le curseur est une image de l'OS (Input.SetCustomMouseCursor). Pour le
// rougir, on lit ses pixels (`Texture2D.GetImage`, copie CPU), on les teinte, on en refait une
// texture, puis un minuteur de l'arbre de scène (`CreateTimer`) remet l'image de repos.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const float RefusLameDureeS = 0.35f;

		/// <summary>Vrai si la réponse est un refus de BORNE (pont 0.6.39).</summary>
		private static bool EstRefusDeBorne(GDict res) =>
			res.ContainsKey("refus") && res["refus"].VariantType == Variant.Type.String
			&& res["refus"].AsString() == "borne";

		/// <summary>Réponse `refus: "borne"` : curseur, case du geste et branche clignotent en rouge.</summary>
		private void ClignoterRefusBorne(GDict res, PlantRenderer cible)
		{
			_verdictGeste = AnimationGeste.Sorte.Refus;   // le testeur lit un refus (comme la secousse)
			ClignoterCurseurRouge();
			// La case qui montre le geste : sa case de palette, ou le bouton du tiroir qui le PORTE
			// quand le geste n'a pas de case (TiroirBouton).
			string verbe = _curseurVerbe;
			int cases = 0;
			if (_slotIcons != null)
				foreach (var icon in _slotIcons)
					if (icon != null && IsInstanceValid(icon) && icon.Verb == verbe) { RougirCase(icon); cases++; }
			if (cases == 0 && _tiroirBouton != null && IsInstanceValid(_tiroirBouton) && _tiroirBouton.VerbePorte == verbe)
			{ RougirCase(_tiroirBouton); cases++; }
			// Le JSON n'a qu'un type de nombre : l'indice arrive en Int ou en Float selon le décodeur.
			var vs = res.ContainsKey("segment") ? res["segment"] : default;
			int seg = vs.VariantType is Variant.Type.Int or Variant.Type.Float ? (int)vs.AsDouble() : -1;
			if (cible != null && IsInstanceValid(cible)) cible.ClignoterRefus(seg);
			GD.Print($"[WorldView] refus de borne : {verbe}, {cases} case(s) de palette, segment {seg}, "
				+ $"cible {(cible != null && IsInstanceValid(cible) ? cible.Name : "(aucune)")}.");
		}

		private static void RougirCase(Control c)
		{
			c.Modulate = Palette16.Maitre[30];
			c.CreateTween().TweenProperty(c, "modulate", Colors.White, RefusLameDureeS);
		}

		// Le curseur (outil tenu, sinon icône du geste) remplacé par sa copie rougie, puis rendu.
		private void ClignoterCurseurRouge()
		{
			if (!_curseurIcone) return;
			ArreterAnimationCurseur();
			bool outil = _curseurOutilTex != null;
			Texture2D source = outil ? _curseurOutilTex : IconeGeste.Texture(_curseurVerbe, CurseurEchelle);
			if (source == null) return;
			var rouge = Rougir(source);
			Input.SetCustomMouseCursor(rouge, FormeGeste, outil ? _curseurOutilHotspot : _curseurIconeHotspot);
			ImageTexture outilSauve = _curseurOutilTex;
			if (outil) _curseurOutilTex = rouge; else _curseurAnimTex = rouge;   // témoin de capture
			GetTree().CreateTimer(RefusLameDureeS).Timeout += () =>
			{
				if (_curseurOutilTex == rouge) _curseurOutilTex = outilSauve;
				if (_curseurAnimTex == rouge) _curseurAnimTex = null;
				if (_curseurIcone) PoserReposCurseur(IconeGeste.Texture(_curseurVerbe, CurseurEchelle));
			};
		}

		// Copie teintée vers l'accent rouge de la palette : la lumière du pixel est gardée (le dessin
		// reste lisible), sa couleur devient rouge ; la transparence est intacte.
		private static ImageTexture Rougir(Texture2D source)
		{
			Image img = source.GetImage();
			img.Decompress();
			Color r = Palette16.Maitre[30];
			for (int y = 0; y < img.GetHeight(); y++)
				for (int x = 0; x < img.GetWidth(); x++)
				{
					Color c = img.GetPixel(x, y);
					if (c.A <= 0f) continue;
					float l = 0.35f + 0.65f * c.Luminance;
					img.SetPixel(x, y, new Color(r.R * l, r.G * l, r.B * l, c.A));
				}
			return ImageTexture.CreateFromImage(img);
		}
	}
}
