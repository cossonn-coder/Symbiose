"""
SYMBIOSE — fields/noise.py
Bruit spatial déterministe + oscillation climatique (fondation pure).

Aucun import interne au projet, aucun RNG live (règle de design #3) → tout le
moteur peut s'appuyer dessus sans cycle.
"""

from __future__ import annotations
import math

# Amplitude de l'oscillation climatique de fond (utilisée par climate_stress).
CLIMATE_AMPLITUDE = 0.080


def _hash_noise(seed: int, week: int, r: int, c: int) -> float:
    """
    Bruit spatial déterministe — aucun RNG pendant le tick.
    Combine seed global, semaine et coordonnées → float [0, 1].
    Utilise un hash entier rapide (PCG-inspired).
    """
    h = seed ^ (week * 0x9e3779b9) ^ (r * 0x6c62272e) ^ (c * 0x517cc1b7)
    h = ((h >> 16) ^ h) * 0x45d9f3b
    h = ((h >> 16) ^ h) * 0x45d9f3b
    h = (h >> 16) ^ h
    return (h & 0x7FFFFFFF) / 0x7FFFFFFF


def form_seed_at(seed: int, x_cm: float, y_cm: float, week: int) -> int:
    """Identité morphologique déterministe, ENTIÈRE et NON NULLE (0 = 'non posé').
    Sert de graine au patron de branches ; héritée telle quelle par les clones."""
    u = _hash_noise(seed, week, int(x_cm), int(y_cm))
    return int(u * 1_000_003) + 1


def stable_str_hash(text: str) -> int:
    """Hash entier DÉTERMINISTE d'une chaîne (≠ `hash()` natif, randomisé par
    PYTHONHASHSEED d'un run à l'autre). Sert à dériver un canal de bruit propre à
    chaque tuile depuis son `tile_id` (D56) → chaque tuile a son motif spatial, le
    même à seed global fixe (philo #3). FNV-1a 32 bits, aucun RNG."""
    h = 0x811c9dc5
    for ch in text:
        h = ((h ^ ord(ch)) * 0x01000193) & 0xFFFFFFFF
    return h


def hash_gauss(seed: int, week: int, r: int, c: int, k: int = 0) -> float:
    """
    Échantillon N(0,1) déterministe — Box-Muller sur deux tirages _hash_noise
    décorrélés. Aucun RNG live (règle de design #3). `k` décale le flux pour
    obtenir plusieurs tirages indépendants au même (semaine, position).
    """
    # Les deux tirages sont `_hash_noise(seed, week * 2 + k, r, c)` et le suivant, écrits en
    # ligne : la place et la graine y entrent une seule fois.
    lieu = seed ^ (r * 0x6c62272e) ^ (c * 0x517cc1b7)
    canal = week * 2 + k
    h = lieu ^ (canal * 0x9e3779b9)
    h = ((h >> 16) ^ h) * 0x45d9f3b
    h = ((h >> 16) ^ h) * 0x45d9f3b
    u1 = max(1e-9, (((h >> 16) ^ h) & 0x7FFFFFFF) / 0x7FFFFFFF)
    h = lieu ^ ((canal + 1) * 0x9e3779b9)
    h = ((h >> 16) ^ h) * 0x45d9f3b
    h = ((h >> 16) ^ h) * 0x45d9f3b
    u2 = (((h >> 16) ^ h) & 0x7FFFFFFF) / 0x7FFFFFFF
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


def climate_stress(year_fraction: float, phase: float = 0.0) -> float:
    """
    Oscillation climatique lente — sin(2π * fraction_annuelle + phase).
    Retourne une valeur dans [-CLIMATE_AMPLITUDE, +CLIMATE_AMPLITUDE].
    Le joueur ne voit rien explicitement, mais le jardin change d'humeur.
    """
    return math.sin(year_fraction * 2 * math.pi + phase) * CLIMATE_AMPLITUDE
