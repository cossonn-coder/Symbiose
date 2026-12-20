// SYMBIOSE — AppentisPanel.cs (sprint OUTILS INCARNÉS ⑦, conception §4.4, D10/D11)
// ⚠ NON BRANCHÉ depuis INTÉRIEUR APPENTIS ④ (D166, I2) : l'onglet « Appentis » ouvre la PIÈCE
// vue de face (world/PieceInterieure.cs + world/PlacesAppentis.cs). Gardé (on ne jette pas de
// code) : lecture du bloc `player.appentis` en liste, utile pour comparer au débogage.
// L'APPENTIS : le stock de ce que le jardin a donné et que l'Atelier consommera — les
// FAGOTS gardés aux gestes qui coupent (espèce, grosseur, droit ou tordu, vert ou sec),
// le BOIS MÊLÉ glané au sol, l'OSIER (de quoi tresser), les FEUILLES (stock de paillis
// existant), les paniers déjà tressés. Tout EN MOTS, phrases fabriquées par le pont
// (`player.appentis`, `tools/simserver/appentis_pont.py`) : pas un chiffre (philo #5).
// Lecture seule ; les fruits et légumes viendront avec D137.
//
// 📖 Pédagogie Godot : l'onglet est bâti une fois à l'ouverture du conteneur ; on le relit
// à chaque affichage (`VisibilityChanged`) — un fagot gardé ou un manche construit depuis
// l'onglet Atelier se voit dès qu'on revient ici.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class AppentisPanel : VoicePanel
	{
		/// <summary>Bloc joueur affiché (fourni par WorldView : `_lastSnap.player`).</summary>
		public System.Func<GDict> Joueur;

		public override void _Ready()
		{
			VisibilityChanged += () => { if (IsVisibleInTree() && Contenu != null) Afficher(); };
		}

		protected override void Remplir() => Afficher();

		private void Afficher()
		{
			foreach (Node n in Contenu.GetChildren()) n.QueueFree();
			var pl = Joueur?.Invoke();
			if (pl == null || !pl.ContainsKey("appentis") || pl["appentis"].VariantType != Variant.Type.Dictionary)
			{
				Ligne("(pas d'appentis dans ce jardin)");
				return;
			}
			var ap = pl["appentis"].AsGodotDictionary();
			Titre("Fagots");
			var fagots = ap["fagots"].AsGodotArray();
			if (fagots.Count == 0) Ligne("aucun fagot — garde le bois quand tu tailles, recèpes ou abats");
			foreach (var fv in fagots)
			{
				var f = fv.AsGodotDictionary();
				Ligne($"• {f["texte"].AsString()} — {f["quantite"].AsString()}");
			}
			Titre("Bois mort");
			Ligne(Texte(ap, "bois_mele") ?? "rien de glané");
			Titre("Osier");
			Ligne(ap["osier"].AsBool() ? "de quoi tresser un panier" : "pas assez de brins fins de saule");
			Titre("Feuilles");
			Ligne(Texte(ap, "feuilles") ?? "aucune");
			int paniers = ap["paniers"].AsInt32();
			if (paniers > 0) Ligne(paniers == 1 ? "un panier d'osier, prêt pour glaner" : "des paniers d'osier, prêts pour glaner");
		}

		private static string Texte(GDict d, string k) =>
			d.ContainsKey(k) && d[k].VariantType == Variant.Type.String ? d[k].AsString() : null;

		private void Titre(string t)
		{
			var l = new Label { Text = t };
			l.AddThemeFontSizeOverride("font_size", 22);
			Contenu.AddChild(l);
		}

		private void Ligne(string t) => Contenu.AddChild(new Label
		{
			Text = t, AutowrapMode = TextServer.AutowrapMode.WordSmart, CustomMinimumSize = new Vector2(660, 0),
		});
	}
}
