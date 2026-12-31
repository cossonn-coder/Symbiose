// SYMBIOSE — WorldView.PhotoEcran.cs (partial de WorldView, demande de Nico du 2026-12-31)
// Touche S : la photo de l'écran, telle qu'elle est (HUD compris : il dit le commit, la saison).
// Elle est rangée dans `captures_jeu/`, à la racine du projet, puis envoyée sur la branche git
// `captures` : le jeu tourne sur le Windows de Nico, Claude travaille sur la VM, et git est le
// seul chemin entre les deux.
//
// 📖 Pédagogie — envoyer sans rien déranger. Un `git commit` ordinaire prendrait la branche en
// cours et l'index (la liste des fichiers prêts à partir) de Nico. Ici on fabrique le commit à la
// main, avec un index JETABLE (GIT_INDEX_FILE) : ni ses fichiers, ni `main`, ni son index ne
// bougent. La branche `captures` est remplacée à chaque envoi par tout le contenu du dossier.
// Un échec (pas de réseau, git absent) ne coûte rien : la photo reste dans le dossier.
//
// EFFACER UNE FOIS LUES (Nico, 2026-12-31) : Claude supprime la branche quand il a lu
// (`tools/lire_photos.sh`). Une photo partie est rangée dans `envoyees/` ; à la photo suivante, si
// la branche n'existe plus, tout ce qui est dans `envoyees/` a été lu et s'efface.

using System;
using System.Diagnostics;
using System.IO;
using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private const string DossierPhotos = "captures_jeu", BranchePhotos = "captures", Envoyees = "envoyees";
		private const int DelaiGitMs = 60_000;

		private bool _photoEnVol;

		private async void PhotographierEcran()
		{
			if (_photoEnVol) return;
			_photoEnVol = true;
			// Lire l'image ici (fil principal) ; compresser, écrire et envoyer sur un autre fil.
			Image img = GetViewport().GetTexture().GetImage();
			bool dev = OS.HasFeature("editor");   // jeu empaqueté : ni projet, ni git
			string racine = ProjectSettings.GlobalizePath(dev ? "res://" : "user://");
			string nom = $"photo_{DateTime.Now:yyyy-MM-dd_HH-mm-ss}.png";
			DireAction("photo de l'écran en cours");
			string message;
			try
			{
				message = await Task.Run(() =>
				{
					string dossier = Path.Combine(racine, DossierPhotos);
					Directory.CreateDirectory(dossier);
					File.WriteAllText(Path.Combine(dossier, ".gdignore"), "");   // l'éditeur ne l'importe pas
					Error err = img.SavePng(Path.Combine(dossier, nom));
					if (err != Error.Ok) return $"photo NON enregistrée ({err})";
					if (!dev) return $"photo enregistrée : {dossier}";
					try { EnvoyerPhotos(racine); }
					catch (Exception e)
					{
						GD.PrintErr($"[Photo] envoi raté : {e.Message}");
						return $"photo enregistrée ({DossierPhotos}/{nom}), MAIS pas envoyée : voir la console";
					}
					return $"photo enregistrée et envoyée à Claude ({nom})";
				});
			}
			catch (Exception e) { message = $"photo NON enregistrée : {e.Message}"; }
			_photoEnVol = false;
			GD.Print($"[Photo] {message}");
			if (IsInstanceValid(this)) DireAction(message);   // sinon : retour au menu pendant l'envoi
		}

		private static void EnvoyerPhotos(string racine)
		{
			string dossier = Path.Combine(racine, DossierPhotos), parties = Path.Combine(dossier, Envoyees);
			Directory.CreateDirectory(parties);
			string index = Path.Combine(Path.GetTempPath(), $"symbiose_photos_{Guid.NewGuid():N}");
			try
			{
				if (Git(racine, index, "ls-remote", "origin", $"refs/heads/{BranchePhotos}") == "")
					foreach (string lue in Directory.GetFiles(parties, "photo_*.png")) File.Delete(lue);
				Git(racine, index, "add", "-f", "--", DossierPhotos);
				string arbre = Git(racine, index, "write-tree");
				string commit = Git(racine, index, "-c", "user.name=Symbiose", "-c", "user.email=jeu@localhost",
					"commit-tree", arbre, "-m", "Photos de l'écran du jeu (touche S)");
				Git(racine, index, "push", "--quiet", "--force", "origin", $"{commit}:refs/heads/{BranchePhotos}");
				foreach (string photo in Directory.GetFiles(dossier, "photo_*.png"))
					File.Move(photo, Path.Combine(parties, Path.GetFileName(photo)));
			}
			finally { File.Delete(index); }
		}

		private static string Git(string racine, string index, params string[] args)
		{
			var info = new ProcessStartInfo("git")
			{
				WorkingDirectory = racine, UseShellExecute = false, CreateNoWindow = true,
				RedirectStandardOutput = true, RedirectStandardError = true,
			};
			foreach (string a in args) info.ArgumentList.Add(a);
			info.Environment["GIT_INDEX_FILE"] = index;
			info.Environment["GIT_TERMINAL_PROMPT"] = "0";   // jamais de mot de passe demandé dans le vide
			using var p = Process.Start(info);
			var sortie = p.StandardOutput.ReadToEndAsync();
			var erreur = p.StandardError.ReadToEndAsync();
			if (!p.WaitForExit(DelaiGitMs)) { p.Kill(true); throw new TimeoutException("git ne répond pas"); }
			if (p.ExitCode != 0) throw new InvalidOperationException(erreur.Result.Trim());
			return sortie.Result.Trim();
		}
	}
}
