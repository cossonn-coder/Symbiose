// SYMBIOSE — BrossageGeste.cs (sprint MINI-JEUX DE L'ATELIER ④, D185 §5)
// DÉROUILLER, la mesure sans dessin ni souris : on lui donne, image par image, où est la brosse (pixels d'art) et si
// l'on appuie ; elle use la rouille sous elle.
//   • la brosse MORD si son allure est dans la fenêtre : trop lente elle caresse, trop vive elle saute ;
//   • elle mord d'autant mieux que le TRAIT est long : l'usure monte de 0 à plein sur `TraitPlein` pixels depuis le
//     dernier demi-tour. Frotter sur place, à petits coups, n'use donc presque rien ;
//   • la séance finit quand le métal est net, ou quand la brosse a fait `Course` fois le chemin utile.
//
//   q = part effacée (95 % suffisent) × régularité (part du chemin faite à la bonne allure, 80 % suffisent)
//
// Le chemin ne compte que pour la part de la brosse qui touche du métal : brosser l'établi ne sert ni ne dessert.
// La TOLÉRANCE de la main élargit la fenêtre d'allure et raccourcit le trait utile, jamais q. Constantes : placeholders F5.
//
// 📖 Pédagogie : entre deux images la souris SAUTE ; on refait le trajet par pas de 2 px, comme un traceur qui
// interpole entre deux consignes. Sinon une main vive laisserait des îlots de rouille entre deux empreintes.

using System;

namespace Symbiose
{
	internal sealed class BrossageGeste
	{
		public const int Rayon = 9;
		private const double Passages = 4.0, TraitPlein = 26.0, VitesseMid = 240.0, FacteurVitesse = 2.0;
		private const double TauS = 0.06, RegulariteSuffit = 0.8, NetSuffit = 0.95, Course = 3.0, PasPx = 2.0;

		/// <summary>Épaisseur de rouille de chaque pixel, 0 = métal net.</summary>
		public readonly double[] Rouille;
		private readonly bool[] _metal;
		private readonly int _l, _h, _disque;
		private readonly double _depart, _vMin, _vMax, _traitPlein, _course;
		private double _reste, _x, _y, _ancreX, _ancreY, _parcours, _bon;

		public double Vitesse { get; private set; }
		/// <summary>La brosse est tenue contre l'établi.</summary>
		public bool Contact { get; private set; }
		/// <summary>Elle vient d'enlever de la rouille.</summary>
		public bool Mord { get; private set; }
		/// <summary>Elle va trop vite et saute.</summary>
		public bool Derape => Contact && Vitesse > _vMax;
		/// <summary>Part de la séance déjà faite, 0 à 1.</summary>
		public double Usure => Math.Min(1.0, _parcours / _course);
		/// <summary>Part de la rouille enlevée, 0 à 1.</summary>
		public double Efface => _depart <= 0.0 ? 1.0 : 1.0 - _reste / _depart;
		public double Regularite => _parcours <= 0.0 ? 0.0 : Math.Min(1.0, _bon / _parcours / RegulariteSuffit);
		public double Q => Math.Min(1.0, Efface / NetSuffit) * Regularite;

		public BrossageGeste(double[] rouille, bool[] metal, int largeur, double tolerance)
		{
			Rouille = rouille;
			_metal = metal; _l = largeur; _h = metal.Length / largeur;
			foreach (double r in rouille) _depart += r;
			_reste = _depart;
			int aire = 0;
			foreach (bool m in metal) if (m) aire++;
			double f = Math.Pow(FacteurVitesse, tolerance);
			_vMin = VitesseMid / f; _vMax = VitesseMid * f;
			_traitPlein = TraitPlein / tolerance;
			_course = Course * aire * Passages / (2 * Rayon);
			for (int dy = -Rayon; dy <= Rayon; dy++) for (int dx = -Rayon; dx <= Rayon; dx++) if (dx * dx + dy * dy <= Rayon * Rayon) _disque++;
		}

		/// <summary>Un pas de `dt` secondes, brosse centrée en (x, y). Vrai = la séance est finie.</summary>
		public bool Avancer(double dt, double x, double y, bool appui)
		{
			if (dt <= 0.0) return false;
			if (!appui || !Contact)
			{
				Contact = appui; Mord = false; Vitesse = 0.0;
				_x = _ancreX = x; _y = _ancreY = y;
				return false;
			}
			double ux = x - _x, uy = y - _y, d = Math.Sqrt(ux * ux + uy * uy), v = d / dt;
			Vitesse = Vitesse <= 0.0 ? v : Vitesse + (v - Vitesse) * (1.0 - Math.Exp(-dt / TauS));
			bool allure = Vitesse >= _vMin && Vitesse <= _vMax;
			if (d <= 0.0) { Mord &= allure; return false; }   // entre deux événements souris : l'éclat ne clignote pas
			Mord = false;
			if (ux * (_x - _ancreX) + uy * (_y - _ancreY) < 0.0) { _ancreX = _x; _ancreY = _y; }   // demi-tour : un trait neuf
			int n = (int)Math.Ceiling(d / PasPx);
			for (int i = 1; i <= n; i++)
			{
				double px = _x + ux * i / n, py = _y + uy * i / n;
				double trait = Math.Sqrt((px - _ancreX) * (px - _ancreX) + (py - _ancreY) * (py - _ancreY));
				double use = allure ? d / n * Math.Min(1.0, trait / _traitPlein) / (Passages * Math.PI / 2.0 * Rayon) : 0.0;
				double chemin = d / n * Frotter((int)px, (int)py, use);
				_parcours += chemin;
				if (allure) _bon += chemin;
			}
			_x = x; _y = y;
			if (Efface < NetSuffit) return _parcours >= _course;
			Array.Clear(Rouille);   // les dernières miettes tombent : on ne s'arrête pas devant une tache
			return true;
		}

		// Use la rouille sous la brosse ; rend la part de la brosse qui touche du métal.
		private double Frotter(int cx, int cy, double use)
		{
			int touche = 0;
			for (int y = Math.Max(0, cy - Rayon); y <= Math.Min(_h - 1, cy + Rayon); y++)
				for (int x = Math.Max(0, cx - Rayon); x <= Math.Min(_l - 1, cx + Rayon); x++)
				{
					int i = y * _l + x;
					if (!_metal[i] || (x - cx) * (x - cx) + (y - cy) * (y - cy) > Rayon * Rayon) continue;
					touche++;
					double enleve = Math.Min(Rouille[i], use);
					if (enleve <= 0.0) continue;
					Rouille[i] -= enleve; _reste -= enleve;
					Mord = true;
				}
			return (double)touche / _disque;
		}
	}
}
