// SYMBIOSE — MenageParties.cs (sprint OUTILS, LES LIMITES ④, D206 e)
// Les parties gardées par Maj+C (core/FichiersPartie.cs) s'empilent : ici on les pèse, et on
// retire les plus vieilles QUAND LE JOUEUR LE DEMANDE. Rien ne s'efface tout seul.
//
// Une partie = ses deux fichiers de même nom, `.txt` et `.json`, gardés ou retirés ensemble. Tout
// fichier qui n'a pas exactement ce nom-là est ignoré : il n'est pas à nous.
//
// 📖 Le nom porte la date, année d'abord : l'ordre alphabétique est l'ordre du temps. Pas besoin
// de la date du disque, qu'une copie ou une synchronisation change.

using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;

namespace Symbiose
{
	public static class MenageParties
	{
		/// <summary>Au-delà, le rapport le dit et propose le ménage.</summary>
		public const double LimiteMo = 200.0;

		private const double Mega = 1024.0 * 1024.0;
		private static readonly Regex NomPartie =
			new(@"^partie_\d{4}-\d{2}-\d{2}_\d{2}h\d{2}m\d{2}\.(txt|json)$", RegexOptions.CultureInvariant);

		/// <summary>Poids et nombre des parties gardées dans <paramref name="dossier"/>.</summary>
		public static (double Mo, int Nombre) Peser(string dossier)
		{
			var parties = Lister(dossier);
			return (parties.Sum(Poids) / Mega, parties.Count);
		}

		/// <summary>Retire les plus vieilles jusqu'à <see cref="LimiteMo"/> → combien sont parties,
		/// et ce qui reste. La dernière partie reste toujours. Un fichier que le disque refuse
		/// d'effacer lève son exception : à l'appelant de la dire.</summary>
		public static (int Retirees, double ResteMo) Retirer(string dossier)
		{
			var parties = Lister(dossier);
			double octets = parties.Sum(Poids);
			int n = 0;
			while (n < parties.Count - 1 && octets > LimiteMo * Mega)
			{
				octets -= Poids(parties[n]);
				foreach (var f in parties[n]) f.Delete();
				n++;
			}
			return (n, octets / Mega);
		}

		// De la plus vieille à la plus récente, chacune avec ses fichiers (un seul si l'autre manque).
		private static List<FileInfo[]> Lister(string dossier) =>
			!Directory.Exists(dossier) ? new()
			: new DirectoryInfo(dossier).GetFiles("partie_*")
				.Where(f => NomPartie.IsMatch(f.Name))
				.GroupBy(f => Path.GetFileNameWithoutExtension(f.Name))
				.OrderBy(g => g.Key, System.StringComparer.Ordinal)
				.Select(g => g.ToArray()).ToList();

		private static long Poids(FileInfo[] partie) => partie.Sum(f => f.Length);
	}
}
