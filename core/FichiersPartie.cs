// SYMBIOSE — FichiersPartie.cs (sprint RAPPORTS COURTS ③)
// Range une partie sur le disque et compose ce que Maj+C met au presse-papier : les deux pages,
// chacune suivie du chemin de son fichier. Deux fichiers de même nom, dans le même dossier :
//   partie_2026-12-30_11h05m12.txt    la chronique entière, à lire
//   partie_2026-12-30_11h05m12.json   les données, pour data/code/tools/comparer_parties.py
//
// Rien ne se perd en silence : un fichier qui n'a pas pu s'écrire se dit dans le texte copié, et
// si c'est la chronique, elle y revient tout entière, comme avant ce sprint.
//
// 📖 Aucun appel à Godot ici : tout tourne sur un thread du pool, l'image n'attend pas le disque.

using System.IO;

namespace Symbiose
{
	public static class FichiersPartie
	{
		/// <summary>Écrit les deux fichiers dans <paramref name="dossier"/> (créé au besoin) →
		/// le texte à copier, et si tout est écrit.</summary>
		public static (string Texte, bool ToutEcrit) Ranger(PartieLue p, string version, string dossier)
		{
			// Pas de « : » dans l'heure : Windows l'interdit dans un nom de fichier.
			string nom = $"partie_{System.DateTime.Now:yyyy-MM-dd_HH'h'mm'm'ss}";
			// GetFullPath rend un chemin absolu, avec les « \ » de Windows sous Windows.
			string txt = Path.GetFullPath(Path.Combine(dossier, nom + ".txt"));
			string json = Path.ChangeExtension(txt, ".json");
			string detail = "--- chronique des espèces ---\n" + p.Detail;

			string echecTxt = Ecrire(txt, $"[partie] {version}\n{detail}\n");
			string echecJson = Ecrire(json, p.Brut);
			// Chaque chemin seul sur sa ligne : un triple clic le prend sans rien d'autre.
			string texte = p.Resume + "\n"
				+ (echecTxt == null ? $"Chronique entière :\n{txt}"
					: $"Chronique entière : fichier NON écrit ({echecTxt}), elle est copiée en bas.")
				+ $"\n\n{p.SousSol}\n"
				+ (echecJson == null ? $"Données de la partie, à comparer :\n{json}"
					: $"Données de la partie : fichier NON écrit ({echecJson}).")
				+ LigneGardees(dossier)
				+ (echecTxt == null ? "" : $"\n\n{detail}");
			return (texte, echecTxt == null && echecJson == null);
		}

		// Ce que pèsent les parties gardées, dit seulement quand il y en a trop (D206 e).
		private static string LigneGardees(string dossier)
		{
			var (mo, nombre) = MenageParties.Peser(dossier);
			return mo <= MenageParties.LimiteMo ? ""
				: $"\nParties gardées : {mo:F0} Mo, {nombre} parties. Maj+C une seconde fois, dans les dix "
					+ $"secondes, retire les plus vieilles jusqu'à {MenageParties.LimiteMo:F0} Mo.";
		}

		/// <summary>null si le fichier est écrit, sinon la raison. UTF-8 sans BOM (défaut .NET) :
		/// Python refuserait le BOM en tête du JSON.</summary>
		private static string Ecrire(string chemin, string contenu)
		{
			try
			{
				Directory.CreateDirectory(Path.GetDirectoryName(chemin));
				File.WriteAllText(chemin, contenu);
				return null;
			}
			catch (System.Exception e) when (e is IOException or System.UnauthorizedAccessException)
			{
				return e.Message;
			}
		}
	}
}
