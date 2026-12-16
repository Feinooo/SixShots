# Rapport Audio — 10 Skins Épiques v2 (60 fichiers WAV)

> Synthèse physique & modale 100 % NumPy (zéro sample externe), générée par `audio/epic_v2/epic_v2_sons.py`.
> Format : **44,1 kHz / 16-bit PCM mono** · Crête cible **-1,0 dBFS** · Passe-bas doux **~9,2 kHz** · Zéro clic début/fin.

## Bilan Contrôle Qualité : **60 / 60 fichiers conformes**

### Synthèse par rôle

| Rôle | Nb | Durées | Crête | RMS min..max | RMS 150 ms min..max | >9,5 kHz max | Écrêt. | Clics bord |
|---|---:|---|---:|---:|---:|---:|---:|---|
| **Sortie** | 10 | 0.80–0.96 s | -1.0 dBFS | -13.3 à -12.2 dBFS | -14.6 à -11.1 dBFS | 0.01 % | 0 | 0 (OK) |
| **Inspect** | 10 | 4.05–4.45 s | -1.0 dBFS | -15.2 à -13.2 dBFS | -80.8 à -20.5 dBFS | 0.01 % | 0 | 0 (OK) |
| **Recharge** | 10 | 2.15 s | -1.0 dBFS | -17.6 à -13.7 dBFS | -18.1 à -14.0 dBFS | 0.00 % | 0 | 0 (OK) |
| **TirMeca** | 10 | 0.40 s | -1.0 dBFS | -14.5 à -12.0 dBFS | -10.6 à -8.8 dBFS | 0.01 % | 0 | 0 (OK) |
| **Kill** | 10 | 1.00 s | -1.0 dBFS | -13.4 à -11.0 dBFS | -7.3 à -6.0 dBFS | 0.00 % | 0 | 0 (OK) |
| **Finisher** | 10 | 2.55 s | -1.0 dBFS | -12.4 à -10.8 dBFS | -15.4 à -7.8 dBFS | 0.00 % | 0 | 0 (OK) |

### Tableau complet des 60 fichiers

| Fichier | Durée | Crête | RMS | RMS 150 ms | RMS actif | >9,5 kHz | Centre | Écrêt. | Bords | Contrôle | Statut |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `E_Astral_Sortie.wav` | 0.88 s | -1.0 | -12.2 | -11.6 | -12.0 | 0.00 % | 1675 Hz | 0 | OK | pic@0.31s | OK |
| `E_Astral_Inspect.wav` | 4.25 s | -1.0 | -13.2 | -31.5 | -12.9 | 0.00 % | 1415 Hz | 0 | OK | — | OK |
| `E_Astral_Recharge.wav` | 2.15 s | -1.0 | -15.3 | -14.3 | -15.1 | 0.00 % | 2007 Hz | 0 | OK | ferm@1.40s (-1.0) ; 6 cart>=-1.9 dBFS | OK |
| `E_Astral_TirMeca.wav` | 0.40 s | -1.0 | -12.0 | -9.1 | -12.0 | 0.00 % | 1341 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.1) | OK |
| `E_Astral_Kill.wav` | 1.00 s | -1.0 | -11.9 | -6.5 | -11.4 | 0.00 % | 940 Hz | 0 | OK | — | OK |
| `E_Astral_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -14.0 | -10.7 | 0.00 % | 942 Hz | 0 | OK | climax@0.80s (-1.0 dBFS) | OK |
| `E_Obsidian_Sortie.wav` | 0.94 s | -1.0 | -12.7 | -14.3 | -12.2 | 0.00 % | 948 Hz | 0 | OK | pic@0.50s | OK |
| `E_Obsidian_Inspect.wav` | 4.15 s | -1.0 | -13.2 | -63.1 | -12.6 | 0.00 % | 749 Hz | 0 | OK | — | OK |
| `E_Obsidian_Recharge.wav` | 2.15 s | -1.0 | -15.4 | -15.6 | -15.1 | 0.00 % | 1277 Hz | 0 | OK | ferm@1.40s (-1.0) ; 6 cart>=-2.7 dBFS | OK |
| `E_Obsidian_TirMeca.wav` | 0.40 s | -1.0 | -12.3 | -9.0 | -12.3 | 0.00 % | 1124 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.1) | OK |
| `E_Obsidian_Kill.wav` | 1.00 s | -1.0 | -12.0 | -6.7 | -11.6 | 0.00 % | 660 Hz | 0 | OK | — | OK |
| `E_Obsidian_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -10.1 | -10.6 | 0.00 % | 342 Hz | 0 | OK | climax@0.90s (-1.1 dBFS) | OK |
| `E_Seraph_Sortie.wav` | 0.86 s | -1.0 | -13.2 | -13.6 | -13.1 | 0.00 % | 1996 Hz | 0 | OK | pic@0.32s | OK |
| `E_Seraph_Inspect.wav` | 4.35 s | -1.0 | -13.2 | -43.2 | -12.8 | 0.01 % | 1631 Hz | 0 | OK | — | OK |
| `E_Seraph_Recharge.wav` | 2.15 s | -1.0 | -15.1 | -16.4 | -15.0 | 0.00 % | 2144 Hz | 0 | OK | ferm@1.40s (-1.0) ; 6 cart>=-2.6 dBFS | OK |
| `E_Seraph_TirMeca.wav` | 0.40 s | -1.0 | -12.0 | -9.1 | -12.0 | 0.01 % | 2036 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.8) | OK |
| `E_Seraph_Kill.wav` | 1.00 s | -1.0 | -11.0 | -6.0 | -10.5 | 0.00 % | 774 Hz | 0 | OK | — | OK |
| `E_Seraph_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -15.4 | -10.6 | 0.00 % | 1135 Hz | 0 | OK | climax@0.85s (-1.0 dBFS) | OK |
| `E_Specter_Sortie.wav` | 0.80 s | -1.0 | -12.2 | -11.1 | -11.6 | 0.00 % | 927 Hz | 0 | OK | pic@0.32s | OK |
| `E_Specter_Inspect.wav` | 4.05 s | -1.0 | -13.3 | -20.5 | -11.9 | 0.00 % | 927 Hz | 0 | OK | — | OK |
| `E_Specter_Recharge.wav` | 2.15 s | -1.0 | -14.8 | -16.1 | -14.0 | 0.00 % | 1234 Hz | 0 | OK | ferm@1.40s (-1.2) ; 6 cart>=-1.6 dBFS | OK |
| `E_Specter_TirMeca.wav` | 0.40 s | -1.0 | -12.2 | -8.8 | -11.6 | 0.00 % | 624 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.5) | OK |
| `E_Specter_Kill.wav` | 1.00 s | -1.0 | -11.0 | -6.0 | -10.0 | 0.00 % | 491 Hz | 0 | OK | — | OK |
| `E_Specter_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -9.3 | -9.9 | 0.00 % | 416 Hz | 0 | OK | climax@0.72s (-1.0 dBFS) | OK |
| `E_Plasma_Sortie.wav` | 0.90 s | -1.0 | -13.3 | -14.0 | -12.8 | 0.00 % | 910 Hz | 0 | OK | pic@0.26s | OK |
| `E_Plasma_Inspect.wav` | 4.25 s | -1.0 | -14.5 | -41.9 | -13.6 | 0.00 % | 830 Hz | 0 | OK | — | OK |
| `E_Plasma_Recharge.wav` | 2.15 s | -1.0 | -16.3 | -15.9 | -15.8 | 0.00 % | 1362 Hz | 0 | OK | ferm@1.40s (-1.5) ; 6 cart>=-2.7 dBFS | OK |
| `E_Plasma_TirMeca.wav` | 0.40 s | -1.0 | -12.4 | -8.9 | -11.2 | 0.00 % | 745 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.1) | OK |
| `E_Plasma_Kill.wav` | 1.00 s | -1.0 | -12.5 | -6.6 | -11.5 | 0.00 % | 665 Hz | 0 | OK | — | OK |
| `E_Plasma_Finisher.wav` | 2.55 s | -1.0 | -11.5 | -11.4 | -11.0 | 0.00 % | 609 Hz | 0 | OK | climax@0.80s (-1.0 dBFS) | OK |
| `E_Kitsune_Sortie.wav` | 0.88 s | -1.0 | -13.1 | -13.5 | -12.9 | 0.01 % | 2377 Hz | 0 | OK | pic@0.30s | OK |
| `E_Kitsune_Inspect.wav` | 4.45 s | -1.0 | -13.2 | -80.8 | -12.3 | 0.01 % | 2053 Hz | 0 | OK | — | OK |
| `E_Kitsune_Recharge.wav` | 2.15 s | -1.0 | -15.0 | -14.0 | -14.8 | 0.00 % | 2129 Hz | 0 | OK | ferm@1.40s (-1.3) ; 6 cart>=-1.8 dBFS | OK |
| `E_Kitsune_TirMeca.wav` | 0.40 s | -1.0 | -13.2 | -10.6 | -13.2 | 0.00 % | 2811 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.0) | OK |
| `E_Kitsune_Kill.wav` | 1.00 s | -1.0 | -12.3 | -7.3 | -10.7 | 0.00 % | 986 Hz | 0 | OK | — | OK |
| `E_Kitsune_Finisher.wav` | 2.55 s | -1.0 | -11.6 | -13.2 | -11.2 | 0.00 % | 1053 Hz | 0 | OK | climax@0.85s (-1.0 dBFS) | OK |
| `E_Kraken_Sortie.wav` | 0.92 s | -1.0 | -12.9 | -12.1 | -12.8 | 0.00 % | 1400 Hz | 0 | OK | pic@0.26s | OK |
| `E_Kraken_Inspect.wav` | 4.35 s | -1.0 | -13.6 | -76.4 | -13.1 | 0.00 % | 1162 Hz | 0 | OK | — | OK |
| `E_Kraken_Recharge.wav` | 2.15 s | -1.0 | -13.7 | -14.9 | -13.6 | 0.00 % | 1487 Hz | 0 | OK | ferm@1.40s (-1.0) ; 6 cart>=-1.7 dBFS | OK |
| `E_Kraken_TirMeca.wav` | 0.40 s | -1.0 | -13.4 | -10.1 | -13.4 | 0.00 % | 1174 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.3) | OK |
| `E_Kraken_Kill.wav` | 1.00 s | -1.0 | -11.1 | -6.4 | -10.8 | 0.00 % | 630 Hz | 0 | OK | — | OK |
| `E_Kraken_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -10.7 | -10.6 | 0.00 % | 667 Hz | 0 | OK | climax@0.92s (-1.0 dBFS) | OK |
| `E_Titan_Sortie.wav` | 0.96 s | -1.0 | -12.7 | -14.6 | -12.1 | 0.00 % | 671 Hz | 0 | OK | pic@0.59s | OK |
| `E_Titan_Inspect.wav` | 4.25 s | -1.0 | -15.2 | -62.8 | -14.0 | 0.00 % | 1278 Hz | 0 | OK | — | OK |
| `E_Titan_Recharge.wav` | 2.15 s | -1.0 | -17.6 | -18.1 | -17.2 | 0.00 % | 1081 Hz | 0 | OK | ferm@1.40s (-1.0) ; 6 cart>=-5.0 dBFS | OK |
| `E_Titan_TirMeca.wav` | 0.40 s | -1.0 | -14.5 | -10.5 | -13.9 | 0.00 % | 917 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-2.2) | OK |
| `E_Titan_Kill.wav` | 1.00 s | -1.0 | -13.4 | -7.0 | -11.1 | 0.00 % | 455 Hz | 0 | OK | — | OK |
| `E_Titan_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -14.2 | -10.7 | 0.00 % | 332 Hz | 0 | OK | climax@0.75s (-1.0 dBFS) | OK |
| `E_Nova_Sortie.wav` | 0.86 s | -1.0 | -12.4 | -13.9 | -12.4 | 0.00 % | 1385 Hz | 0 | OK | pic@0.43s | OK |
| `E_Nova_Inspect.wav` | 4.35 s | -1.0 | -13.2 | -72.3 | -12.4 | 0.00 % | 1333 Hz | 0 | OK | — | OK |
| `E_Nova_Recharge.wav` | 2.15 s | -1.0 | -14.3 | -15.3 | -14.2 | 0.00 % | 1791 Hz | 0 | OK | ferm@1.40s (-1.3) ; 6 cart>=-1.6 dBFS | OK |
| `E_Nova_TirMeca.wav` | 0.40 s | -1.0 | -12.0 | -9.0 | -12.0 | 0.00 % | 1222 Hz | 0 | OK | att@0.00s (-1.0) ; idx@0.075s (-1.0) | OK |
| `E_Nova_Kill.wav` | 1.00 s | -1.0 | -11.0 | -6.1 | -10.8 | 0.00 % | 756 Hz | 0 | OK | — | OK |
| `E_Nova_Finisher.wav` | 2.55 s | -1.0 | -10.8 | -7.8 | -10.6 | 0.00 % | 661 Hz | 0 | OK | climax@0.85s (-1.0 dBFS) ; vide 0.75-0.825s: -37.7 dBFS | OK |
| `E_Frostwyrm_Sortie.wav` | 0.90 s | -1.0 | -13.1 | -13.2 | -13.1 | 0.01 % | 2079 Hz | 0 | OK | pic@0.26s | OK |
| `E_Frostwyrm_Inspect.wav` | 4.25 s | -1.0 | -13.2 | -66.8 | -12.5 | 0.01 % | 2052 Hz | 0 | OK | — | OK |
| `E_Frostwyrm_Recharge.wav` | 2.15 s | -1.0 | -17.0 | -16.6 | -16.7 | 0.00 % | 2325 Hz | 0 | OK | ferm@1.40s (-1.0) ; 6 cart>=-3.9 dBFS | OK |
| `E_Frostwyrm_TirMeca.wav` | 0.40 s | -1.0 | -13.4 | -10.1 | -13.4 | 0.01 % | 2322 Hz | 0 | OK | att@0.00s (-1.1) ; idx@0.075s (-1.0) | OK |
| `E_Frostwyrm_Kill.wav` | 1.00 s | -1.0 | -12.4 | -7.2 | -11.7 | 0.00 % | 1490 Hz | 0 | OK | — | OK |
| `E_Frostwyrm_Finisher.wav` | 2.55 s | -1.0 | -12.4 | -13.7 | -12.2 | 0.00 % | 1467 Hz | 0 | OK | climax@0.92s (-1.0 dBFS) | OK |

## Détail par skin

### Astral
- **`E_Astral_Sortie.wav`** (0.88 s) : crête **-1.0 dBFS**, RMS **-12.2 dBFS**, RMS(150 ms) **-11.6 dBFS**, >9,5 kHz 0.00 %, centre 1675 Hz — pic@0.31s — **OK**
- **`E_Astral_Inspect.wav`** (4.25 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-31.5 dBFS**, >9,5 kHz 0.00 %, centre 1415 Hz — **OK**
- **`E_Astral_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-15.3 dBFS**, RMS(150 ms) **-14.3 dBFS**, >9,5 kHz 0.00 %, centre 2007 Hz — ferm@1.40s (-1.0) ; 6 cart>=-1.9 dBFS — **OK**
- **`E_Astral_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-12.0 dBFS**, RMS(150 ms) **-9.1 dBFS**, >9,5 kHz 0.00 %, centre 1341 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.1) — **OK**
- **`E_Astral_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-11.9 dBFS**, RMS(150 ms) **-6.5 dBFS**, >9,5 kHz 0.00 %, centre 940 Hz — **OK**
- **`E_Astral_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-14.0 dBFS**, >9,5 kHz 0.00 %, centre 942 Hz — climax@0.80s (-1.0 dBFS) — **OK**

### Obsidian
- **`E_Obsidian_Sortie.wav`** (0.94 s) : crête **-1.0 dBFS**, RMS **-12.7 dBFS**, RMS(150 ms) **-14.3 dBFS**, >9,5 kHz 0.00 %, centre 948 Hz — pic@0.50s — **OK**
- **`E_Obsidian_Inspect.wav`** (4.15 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-63.1 dBFS**, >9,5 kHz 0.00 %, centre 749 Hz — **OK**
- **`E_Obsidian_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-15.4 dBFS**, RMS(150 ms) **-15.6 dBFS**, >9,5 kHz 0.00 %, centre 1277 Hz — ferm@1.40s (-1.0) ; 6 cart>=-2.7 dBFS — **OK**
- **`E_Obsidian_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-12.3 dBFS**, RMS(150 ms) **-9.0 dBFS**, >9,5 kHz 0.00 %, centre 1124 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.1) — **OK**
- **`E_Obsidian_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-12.0 dBFS**, RMS(150 ms) **-6.7 dBFS**, >9,5 kHz 0.00 %, centre 660 Hz — **OK**
- **`E_Obsidian_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-10.1 dBFS**, >9,5 kHz 0.00 %, centre 342 Hz — climax@0.90s (-1.1 dBFS) — **OK**

### Seraph
- **`E_Seraph_Sortie.wav`** (0.86 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-13.6 dBFS**, >9,5 kHz 0.00 %, centre 1996 Hz — pic@0.32s — **OK**
- **`E_Seraph_Inspect.wav`** (4.35 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-43.2 dBFS**, >9,5 kHz 0.01 %, centre 1631 Hz — **OK**
- **`E_Seraph_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-15.1 dBFS**, RMS(150 ms) **-16.4 dBFS**, >9,5 kHz 0.00 %, centre 2144 Hz — ferm@1.40s (-1.0) ; 6 cart>=-2.6 dBFS — **OK**
- **`E_Seraph_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-12.0 dBFS**, RMS(150 ms) **-9.1 dBFS**, >9,5 kHz 0.01 %, centre 2036 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.8) — **OK**
- **`E_Seraph_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-11.0 dBFS**, RMS(150 ms) **-6.0 dBFS**, >9,5 kHz 0.00 %, centre 774 Hz — **OK**
- **`E_Seraph_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-15.4 dBFS**, >9,5 kHz 0.00 %, centre 1135 Hz — climax@0.85s (-1.0 dBFS) — **OK**

### Specter
- **`E_Specter_Sortie.wav`** (0.80 s) : crête **-1.0 dBFS**, RMS **-12.2 dBFS**, RMS(150 ms) **-11.1 dBFS**, >9,5 kHz 0.00 %, centre 927 Hz — pic@0.32s — **OK**
- **`E_Specter_Inspect.wav`** (4.05 s) : crête **-1.0 dBFS**, RMS **-13.3 dBFS**, RMS(150 ms) **-20.5 dBFS**, >9,5 kHz 0.00 %, centre 927 Hz — **OK**
- **`E_Specter_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-14.8 dBFS**, RMS(150 ms) **-16.1 dBFS**, >9,5 kHz 0.00 %, centre 1234 Hz — ferm@1.40s (-1.2) ; 6 cart>=-1.6 dBFS — **OK**
- **`E_Specter_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-12.2 dBFS**, RMS(150 ms) **-8.8 dBFS**, >9,5 kHz 0.00 %, centre 624 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.5) — **OK**
- **`E_Specter_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-11.0 dBFS**, RMS(150 ms) **-6.0 dBFS**, >9,5 kHz 0.00 %, centre 491 Hz — **OK**
- **`E_Specter_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-9.3 dBFS**, >9,5 kHz 0.00 %, centre 416 Hz — climax@0.72s (-1.0 dBFS) — **OK**

### Plasma
- **`E_Plasma_Sortie.wav`** (0.90 s) : crête **-1.0 dBFS**, RMS **-13.3 dBFS**, RMS(150 ms) **-14.0 dBFS**, >9,5 kHz 0.00 %, centre 910 Hz — pic@0.26s — **OK**
- **`E_Plasma_Inspect.wav`** (4.25 s) : crête **-1.0 dBFS**, RMS **-14.5 dBFS**, RMS(150 ms) **-41.9 dBFS**, >9,5 kHz 0.00 %, centre 830 Hz — **OK**
- **`E_Plasma_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-16.3 dBFS**, RMS(150 ms) **-15.9 dBFS**, >9,5 kHz 0.00 %, centre 1362 Hz — ferm@1.40s (-1.5) ; 6 cart>=-2.7 dBFS — **OK**
- **`E_Plasma_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-12.4 dBFS**, RMS(150 ms) **-8.9 dBFS**, >9,5 kHz 0.00 %, centre 745 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.1) — **OK**
- **`E_Plasma_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-12.5 dBFS**, RMS(150 ms) **-6.6 dBFS**, >9,5 kHz 0.00 %, centre 665 Hz — **OK**
- **`E_Plasma_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-11.5 dBFS**, RMS(150 ms) **-11.4 dBFS**, >9,5 kHz 0.00 %, centre 609 Hz — climax@0.80s (-1.0 dBFS) — **OK**

### Kitsune
- **`E_Kitsune_Sortie.wav`** (0.88 s) : crête **-1.0 dBFS**, RMS **-13.1 dBFS**, RMS(150 ms) **-13.5 dBFS**, >9,5 kHz 0.01 %, centre 2377 Hz — pic@0.30s — **OK**
- **`E_Kitsune_Inspect.wav`** (4.45 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-80.8 dBFS**, >9,5 kHz 0.01 %, centre 2053 Hz — **OK**
- **`E_Kitsune_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-15.0 dBFS**, RMS(150 ms) **-14.0 dBFS**, >9,5 kHz 0.00 %, centre 2129 Hz — ferm@1.40s (-1.3) ; 6 cart>=-1.8 dBFS — **OK**
- **`E_Kitsune_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-10.6 dBFS**, >9,5 kHz 0.00 %, centre 2811 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.0) — **OK**
- **`E_Kitsune_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-12.3 dBFS**, RMS(150 ms) **-7.3 dBFS**, >9,5 kHz 0.00 %, centre 986 Hz — **OK**
- **`E_Kitsune_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-11.6 dBFS**, RMS(150 ms) **-13.2 dBFS**, >9,5 kHz 0.00 %, centre 1053 Hz — climax@0.85s (-1.0 dBFS) — **OK**

### Kraken
- **`E_Kraken_Sortie.wav`** (0.92 s) : crête **-1.0 dBFS**, RMS **-12.9 dBFS**, RMS(150 ms) **-12.1 dBFS**, >9,5 kHz 0.00 %, centre 1400 Hz — pic@0.26s — **OK**
- **`E_Kraken_Inspect.wav`** (4.35 s) : crête **-1.0 dBFS**, RMS **-13.6 dBFS**, RMS(150 ms) **-76.4 dBFS**, >9,5 kHz 0.00 %, centre 1162 Hz — **OK**
- **`E_Kraken_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-13.7 dBFS**, RMS(150 ms) **-14.9 dBFS**, >9,5 kHz 0.00 %, centre 1487 Hz — ferm@1.40s (-1.0) ; 6 cart>=-1.7 dBFS — **OK**
- **`E_Kraken_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-13.4 dBFS**, RMS(150 ms) **-10.1 dBFS**, >9,5 kHz 0.00 %, centre 1174 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.3) — **OK**
- **`E_Kraken_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-11.1 dBFS**, RMS(150 ms) **-6.4 dBFS**, >9,5 kHz 0.00 %, centre 630 Hz — **OK**
- **`E_Kraken_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-10.7 dBFS**, >9,5 kHz 0.00 %, centre 667 Hz — climax@0.92s (-1.0 dBFS) — **OK**

### Titan
- **`E_Titan_Sortie.wav`** (0.96 s) : crête **-1.0 dBFS**, RMS **-12.7 dBFS**, RMS(150 ms) **-14.6 dBFS**, >9,5 kHz 0.00 %, centre 671 Hz — pic@0.59s — **OK**
- **`E_Titan_Inspect.wav`** (4.25 s) : crête **-1.0 dBFS**, RMS **-15.2 dBFS**, RMS(150 ms) **-62.8 dBFS**, >9,5 kHz 0.00 %, centre 1278 Hz — **OK**
- **`E_Titan_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-17.6 dBFS**, RMS(150 ms) **-18.1 dBFS**, >9,5 kHz 0.00 %, centre 1081 Hz — ferm@1.40s (-1.0) ; 6 cart>=-5.0 dBFS — **OK**
- **`E_Titan_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-14.5 dBFS**, RMS(150 ms) **-10.5 dBFS**, >9,5 kHz 0.00 %, centre 917 Hz — att@0.00s (-1.0) ; idx@0.075s (-2.2) — **OK**
- **`E_Titan_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-13.4 dBFS**, RMS(150 ms) **-7.0 dBFS**, >9,5 kHz 0.00 %, centre 455 Hz — **OK**
- **`E_Titan_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-14.2 dBFS**, >9,5 kHz 0.00 %, centre 332 Hz — climax@0.75s (-1.0 dBFS) — **OK**

### Nova
- **`E_Nova_Sortie.wav`** (0.86 s) : crête **-1.0 dBFS**, RMS **-12.4 dBFS**, RMS(150 ms) **-13.9 dBFS**, >9,5 kHz 0.00 %, centre 1385 Hz — pic@0.43s — **OK**
- **`E_Nova_Inspect.wav`** (4.35 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-72.3 dBFS**, >9,5 kHz 0.00 %, centre 1333 Hz — **OK**
- **`E_Nova_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-14.3 dBFS**, RMS(150 ms) **-15.3 dBFS**, >9,5 kHz 0.00 %, centre 1791 Hz — ferm@1.40s (-1.3) ; 6 cart>=-1.6 dBFS — **OK**
- **`E_Nova_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-12.0 dBFS**, RMS(150 ms) **-9.0 dBFS**, >9,5 kHz 0.00 %, centre 1222 Hz — att@0.00s (-1.0) ; idx@0.075s (-1.0) — **OK**
- **`E_Nova_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-11.0 dBFS**, RMS(150 ms) **-6.1 dBFS**, >9,5 kHz 0.00 %, centre 756 Hz — **OK**
- **`E_Nova_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-10.8 dBFS**, RMS(150 ms) **-7.8 dBFS**, >9,5 kHz 0.00 %, centre 661 Hz — climax@0.85s (-1.0 dBFS) ; vide 0.75-0.825s: -37.7 dBFS — **OK**

### Frostwyrm
- **`E_Frostwyrm_Sortie.wav`** (0.90 s) : crête **-1.0 dBFS**, RMS **-13.1 dBFS**, RMS(150 ms) **-13.2 dBFS**, >9,5 kHz 0.01 %, centre 2079 Hz — pic@0.26s — **OK**
- **`E_Frostwyrm_Inspect.wav`** (4.25 s) : crête **-1.0 dBFS**, RMS **-13.2 dBFS**, RMS(150 ms) **-66.8 dBFS**, >9,5 kHz 0.01 %, centre 2052 Hz — **OK**
- **`E_Frostwyrm_Recharge.wav`** (2.15 s) : crête **-1.0 dBFS**, RMS **-17.0 dBFS**, RMS(150 ms) **-16.6 dBFS**, >9,5 kHz 0.00 %, centre 2325 Hz — ferm@1.40s (-1.0) ; 6 cart>=-3.9 dBFS — **OK**
- **`E_Frostwyrm_TirMeca.wav`** (0.40 s) : crête **-1.0 dBFS**, RMS **-13.4 dBFS**, RMS(150 ms) **-10.1 dBFS**, >9,5 kHz 0.01 %, centre 2322 Hz — att@0.00s (-1.1) ; idx@0.075s (-1.0) — **OK**
- **`E_Frostwyrm_Kill.wav`** (1.00 s) : crête **-1.0 dBFS**, RMS **-12.4 dBFS**, RMS(150 ms) **-7.2 dBFS**, >9,5 kHz 0.00 %, centre 1490 Hz — **OK**
- **`E_Frostwyrm_Finisher.wav`** (2.55 s) : crête **-1.0 dBFS**, RMS **-12.4 dBFS**, RMS(150 ms) **-13.7 dBFS**, >9,5 kHz 0.00 %, centre 1467 Hz — climax@0.92s (-1.0 dBFS) — **OK**
