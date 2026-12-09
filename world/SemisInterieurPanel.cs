// SYMBIOSE — SemisInterieurPanel.cs (retours F5 splats ⑥, D148)
// Spécialisation de VoicePanel : l'onglet « SEMIS INTÉRIEUR » de la maison normande
// (2ᵉ fonction du hub, D54 h). Les godets posés DANS la maison (`interieur` au pont)
// ne sont plus dessinés sur la façade (Nico : « trop moche ») : on les montre ICI, une
// ligne par godet — portrait de l'espèce jeune, nom, stade, état du plant en indice
// visuel (pastille, pas de chiffre, philo #5) — avec le geste qui en part :
//   · REPIQUER (plant vivant) : remplit le 1er temps du geste à deux temps (« motte en
//     main ») et ferme le panneau ; le joueur clique ensuite le plot (WorldView.DeuxTemps) ;
//   · SEMER (godet vide) : la graine choisie dans la banque y est semée (`planter_conteneur`)
//     — le clic sur un godet de façade, qui faisait ça, a disparu avec le dessin.
//
// « Prêt à repiquer » = le pont dit le plant VIVANT (le moteur n'en repique pas d'autre).
// QUAND le sortir (nuits douces, gelées tardives) n'est PAS dit : ça s'apprend par le froid
// (philo #6, banc depart_jardin) — l'onglet ne donne aucune règle de calendrier.
//
// 📖 Pédagogie Godot/C# : ce contenu ne lit PAS le pont lui-même ; la vue (WorldView,
// qui tient le dernier snapshot) lui passe la liste des godets et deux rappels
// (`Action<int>` = pointeur de fonction typé, comme un callback en C embarqué). Le
// panneau met en page et relaie le choix : il ne décide rien (« Godot bête »).

using Godot;
using System;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class SemisInterieurPanel : VoicePanel
	{
		/// <summary>Un godet de la maison : index snapshot (= `target.container`), plant
		/// (nom français + classe + stade ; Nom null = godet vide), vivant ou non.</summary>
		public readonly record struct Godet(int Index, string Nom, string Classe, string Stade, bool Vivant);

		private IReadOnlyList<Godet> _godets = Array.Empty<Godet>();
		private Action<int> _repiquer, _semer;
		private string _graine;   // graine choisie dans la banque (null = banque vide)

		// Pastilles d'état (couleurs du jeu, Palette16) : plant vivant / flétri / godet vide.
		private static readonly Color PastilleVivant = Palette16.BoisApex;
		private static readonly Color PastilleMort = Palette16.BoisMort;
		private static readonly Color PastilleVide = Palette16.SolNuTerre;

		/// <summary>À appeler AVANT `Construire` : godets à montrer, gestes, graine courante.</summary>
		public void Poser(IReadOnlyList<Godet> godets, Action<int> repiquer, Action<int> semer, string graine)
		{
			_godets = godets;
			_repiquer = repiquer;
			_semer = semer;
			_graine = graine;
		}

		protected override void Remplir()
		{
			if (_godets.Count == 0)
			{
				Contenu.AddChild(new Label { Text = "(aucun godet dans la maison)" });
				return;
			}
			foreach (var g in _godets) Contenu.AddChild(Ligne(g));
		}

		// Une ligne : portrait (si l'espèce en a un) | nom, stade, état | geste.
		private Control Ligne(Godet g)
		{
			var ligne = new HBoxContainer();
			ligne.AddThemeConstantOverride("separation", 16);
			if (g.Nom != null && Portraits.Jeune(g.Classe) is Control portrait)
				ligne.AddChild(portrait);

			var texte = new VBoxContainer { SizeFlagsHorizontal = SizeFlags.ExpandFill };
			var titre = new Label { Text = g.Nom ?? "Godet" };
			titre.AddThemeFontSizeOverride("font_size", 22);
			texte.AddChild(titre);
			if (g.Nom != null) texte.AddChild(new Label { Text = $"stade : {g.Stade}" });
			texte.AddChild(Etat(g));

			// Le geste qui part du godet (un seul par état ; un plant flétri n'en a pas).
			if (g.Nom != null && g.Vivant)
				texte.AddChild(Bouton("Repiquer…  (puis cliquez le plot)", () => _repiquer?.Invoke(g.Index)));
			else if (g.Nom == null && _graine != null)
				texte.AddChild(Bouton($"Semer : {_graine}", () => _semer?.Invoke(g.Index)));
			ligne.AddChild(texte);
			return ligne;
		}

		// Indice d'état : une pastille de couleur + un mot (jamais de chiffre).
		private static Control Etat(Godet g)
		{
			var (couleur, mot) = g.Nom == null ? (PastilleVide, "godet vide")
				: g.Vivant ? (PastilleVivant, "prêt à repiquer")
				: (PastilleMort, "plant flétri");
			var boite = new HBoxContainer();
			boite.AddChild(new ColorRect
			{
				Color = couleur,
				CustomMinimumSize = new Vector2(12, 12),
				SizeFlagsVertical = SizeFlags.ShrinkCenter,
			});
			boite.AddChild(new Label { Text = mot });
			return boite;
		}

		private static Button Bouton(string texte, Action action)
		{
			var b = new Button { Text = texte, SizeFlagsHorizontal = SizeFlags.ShrinkBegin };
			b.Pressed += action;
			return b;
		}
	}
}
