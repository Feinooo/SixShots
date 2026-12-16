# -*- coding: utf-8 -*-
"""
SIX SHOTS — Générateur des 50 sons de kill crescendo 1 -> 5 (10 skins Épiques v2).
Produit audio/epic_v2/E_<Skin>_Kill_{1..5}.wav en réutilisant les primitives acoustiques
et les gammes musicales propres à chaque skin de epic_v2_sons.py.

Progression garantie sur chaque skin :
  - Durée croissante   : 0.72 s -> 0.86 s -> 1.04 s -> 1.24 s -> 1.70 s
  - Énergie RMS        : -13.6  -> -12.6  -> -11.6  -> -10.7  -> -9.7 dBFS
  - Hauteur & densité  : 1 note -> 2 notes -> 3 notes -> 4 notes montantes -> apothéose 5 notes + accord complet
"""
import os
import sys
import json
import wave
import numpy as np

def ecrire_wav(chemin: str, sig: np.ndarray, sr: int = 44100):
    pcm = np.clip(np.round(sig * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(chemin, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

import epic_v2_sons as S  # noqa: E402

SKINS = [
    "Astral", "Obsidian", "Seraph", "Specter", "Plasma",
    "Kitsune", "Kraken", "Titan", "Nova", "Frostwyrm",
]

DUREES = {1: 0.72, 2: 0.86, 3: 1.04, 4: 1.24, 5: 1.70}
RMS_CIBLES = {1: -13.6, 2: -12.6, 3: -11.6, 4: -10.7, 5: -9.7}
# Facteurs de hauteur montants garantis (demi-tons chromatiques doux / quinte / octave)
PITCH_PALIERS = {1: 0.94, 2: 1.06, 3: 1.19, 4: 1.34, 5: 1.50}


def generer_kill_rang(skin: str, rang: int) -> np.ndarray:
    P = S.PROFILS[skin]
    notes = P["notes"]
    def N(idx: int) -> float:
        if idx < len(notes):
            return notes[idx]
        return notes[idx % len(notes)] * 2.0
    d = DUREES[rang]
    S.graine(P["seed"] + 900 + rang * 37)
    out = S.piste(d)

    if rang == 1:
        seq = [N(0)]
    elif rang == 2:
        seq = [N(0), N(2)]
    elif rang == 3:
        seq = [N(0), N(2), N(4)]
    elif rang == 4:
        seq = [N(1), N(3), N(4), N(6)]
    else:
        seq = [N(0), N(2), N(4), N(5), N(7)]

    p_scale = PITCH_PALIERS[rang]
    g_imp = 0.76 + 0.06 * rang
    pas = 0.052 if rang < 5 else 0.058

    if skin == "Astral":
        # Carillon horloger céleste montant + rouage d'astrolabe + accord stellaire au 5e
        S.poser(out, S.corps(150 + 18 * rang, 62 + 6 * rang, 0.06, 0.28 + 0.04 * rang), 0.000, g_imp)
        S.poser(out, S.meca_verrou_skin(skin, 0.58 + 0.05 * rang, 0.94 + 0.06 * rang, rang), 0.000)
        for k, f in enumerate(seq):
            dec = 0.20 + 0.045 * rang + (0.20 if (rang == 5 and k == 4) else 0.0)
            dur_n = min(d - k * pas - 0.03, 0.55 + 0.14 * rang)
            S.poser(out, S.cloche_douce(f, dur_n, dec, 0.54 + 0.07 * k, 2.0, 0.85 + 0.08 * rang), 0.006 + k * pas)
        if rang >= 2:
            S.poser(out, S.horlogerie_rouage(0.18 + 0.06 * rang, 0.028 - 0.002 * rang, 0.26 + 0.06 * rang, 0.98 + 0.08 * rang, 0.95), 0.025)
        if rang >= 3:
            S.poser(out, S.accord_prisme(seq[-3:], min(d - 0.12, 0.55 + 0.18 * rang), 0.03, 0.24 + 0.08 * rang, 0.30 + 0.09 * rang, 0.28 + 0.04 * rang), 0.08)
        if rang == 5:
            S.poser(out, S.boum_grave(0.95, 86, 36, 0.95, 0.28), 0.23)
            S.poser(out, S.accord_prisme([N(0) * 0.5, N(0), N(2), N(4), N(6), N(7)], 1.38, 0.015, 0.56, 0.92, 0.38), 0.235)

    elif skin == "Obsidian":
        # Coups d'enclume volcanique de plus en plus hauts et ardents + vapeur + explosion de forge au 5e
        S.poser(out, S.boum_grave(0.42 + 0.12 * rang, 82 + 8 * rang, 36, 0.72 + 0.07 * rang, 0.14 + 0.03 * rang), 0.000)
        for k in range(rang):
            tk = k * (0.062 if rang < 5 else 0.068)
            h_enc = 0.78 + 0.13 * k + 0.05 * rang
            S.poser(out, S.enclume_forge(min(d - tk - 0.03, 0.58 + 0.12 * rang), h_enc, 0.62 + 0.06 * k), tk)
            S.poser(out, S.cloche_douce(seq[k], min(d - tk - 0.03, 0.45 + 0.10 * rang), 0.16 + 0.04 * rang, 0.30 + 0.06 * k, 1.5, 0.95), tk + 0.004)
        S.poser(out, S.vapeur_jet(0.28 + 0.08 * rang, 0.42 + 0.07 * rang, 620 + 90 * rang, 4600 + 350 * rang, 0.005, 0.11 + 0.03 * rang), 0.015)
        if rang >= 2:
            S.poser(out, S.braise_crepite(d - 0.08, 0.40 + 0.09 * rang, 24.0 + 7.0 * rang, 0.50), 0.04)
        if rang == 5:
            S.poser(out, S.boum_grave(1.15, 76, 26, 1.05, 0.36), 0.27)
            S.poser(out, S.enclume_forge(1.18, 1.48, 0.96), 0.27)
            S.poser(out, S.accord_prisme([N(0) * 0.5, N(2), N(4), N(6)], 1.25, 0.015, 0.50, 0.62, 0.30), 0.275)

    elif skin == "Seraph":
        # Harpe dorée & carillon cathédrale : 1 -> 2 -> 3 -> 4 cordes montantes -> grand glissando & gong solaire au 5e
        S.poser(out, S.corps(148 + 16 * rang, 60 + 5 * rang, 0.065, 0.28 + 0.05 * rang), 0.000, g_imp)
        for k, f in enumerate(seq):
            tk = 0.008 + k * pas
            dur_n = min(d - tk - 0.03, 0.58 + 0.15 * rang)
            S.poser(out, S.note_harpe(f, dur_n, 0.22 + 0.045 * rang, 0.52 + 0.07 * k, 0.62 + 0.04 * rang), tk)
            S.poser(out, S.cloche_douce(f, dur_n, 0.18 + 0.04 * rang, 0.28 + 0.05 * k, 2.0, 0.72), tk)
        if rang >= 2:
            S.poser(out, S.plumes_froisse(0.24 + 0.08 * rang, 0.28 + 0.06 * rang, 5 + 2 * rang, True), 0.02)
        if rang >= 3:
            S.poser(out, S.accord_prisme(seq[-3:], min(d - 0.10, 0.60 + 0.18 * rang), 0.04, 0.26 + 0.08 * rang, 0.34 + 0.09 * rang, 0.26 + 0.04 * rang), 0.07)
        if rang == 5:
            S.poser(out, S.boum_grave(1.00, 82, 36, 0.92, 0.30), 0.24)
            S.poser(out, S.gong_sanctuaire(261.6, 1.38, 0.72, 0.78), 0.24)
            S.poser(out, S.accord_prisme([N(0), N(2), N(3), N(4), N(6)], 1.38, 0.015, 0.58, 0.90, 0.36), 0.245)

    elif skin == "Specter":
        # Sub-phase furtive + snicks titane + pings tritium en montée tonale claire 1 -> 5
        S.poser(out, S.boum_grave(0.40 + 0.11 * rang, 96 + 10 * rang, 38, 0.74 + 0.07 * rang, 0.14 + 0.03 * rang), 0.000)
        S.poser(out, S.meca_verrou_skin(skin, 0.78 + 0.05 * rang, 0.96 + 0.06 * rang, rang), 0.000)
        S.poser(out, S.phase_spectre(230 * p_scale, 48 + 4 * rang, 0.45 + 0.12 * rang, 0.64 + 0.06 * rang), 0.010)
        tritium_base = [880.0, 1046.5, 1174.7, 1396.9, 1760.0]
        for k in range(rang):
            tk = 0.018 + k * (0.055 if rang < 5 else 0.060)
            f = tritium_base[k]
            S.poser(out, S.meca_clic_skin(skin, 1.02 + 0.08 * k, 0.50 + 0.05 * k, k + 1), tk)
            S.poser(out, S.cloche_douce(f, min(d - tk - 0.03, 0.42 + 0.12 * rang), 0.16 + 0.035 * rang, 0.42 + 0.07 * k, 2.0, 0.42), tk + 0.005)
        if rang == 5:
            S.poser(out, S.boum_grave(1.10, 92, 26, 1.00, 0.34), 0.25)
            S.poser(out, S.phase_spectre(420, 42, 1.15, 0.85), 0.25)
            S.poser(out, S.accord_prisme([880.0, 1174.7, 1396.9, 1760.0], 1.32, 0.012, 0.52, 0.78, 0.30), 0.255)

    elif skin == "Plasma":
        # Relais de bobines en cascade montante + arcs électriques + décharge ionisée au 5e
        S.poser(out, S.boum_grave(0.38 + 0.10 * rang, 105 + 10 * rang, 42, 0.78 + 0.06 * rang, 0.12 + 0.03 * rang), 0.000)
        bob_freqs = [330.0, 440.0, 554.4, 659.3, 880.0]
        for k in range(rang):
            tk = k * (0.056 if rang < 5 else 0.060)
            S.poser(out, S.bobine_relais(bob_freqs[k], 0.18 + 0.03 * rang, 0.64 + 0.06 * k, 1.10 + 0.08 * k), tk)
            S.poser(out, S.cloche_douce(bob_freqs[k] * 2.0, min(d - tk - 0.03, 0.48 + 0.10 * rang), 0.18 + 0.035 * rang, 0.36 + 0.06 * k, 2.0, 0.68), tk + 0.008)
        S.poser(out, S.arc_plasma(0.28 + 0.10 * rang, 0.44 + 0.09 * rang, 180.0 + 25.0 * rang, 0.90 + 0.08 * rang), 0.005)
        if rang == 5:
            S.poser(out, S.boum_grave(1.05, 98, 30, 1.02, 0.32), 0.25)
            S.poser(out, S.arc_plasma(0.85, 0.92, 160.0, 1.35), 0.25)
            S.poser(out, S.accord_prisme([440.0, 659.3, 880.0, 1318.5, 1760.0], 1.34, 0.012, 0.54, 0.86, 0.36), 0.255)

    elif skin == "Kitsune":
        # Hyoshigi + suzu + arpège Hirajoshi koto montant 1 -> 5 + grand gong de sanctuaire au 5e
        S.poser(out, S.corps(155 + 15 * rang, 66 + 5 * rang, 0.06, 0.26 + 0.04 * rang), 0.000, g_imp)
        S.poser(out, S.hyoshigi_claque(0.82 + 0.06 * rang, 0.92 + 0.05 * rang), 0.000)
        if rang >= 2:
            S.poser(out, S.suzu_clochette(0.28 + 0.09 * rang, 0.34 + 0.10 * rang, 1 + rang, 0.94 + 0.05 * rang), 0.015)
        for k, f in enumerate(seq):
            tk = 0.012 + k * pas
            dur_n = min(d - tk - 0.03, 0.44 + 0.16 * rang)
            S.poser(out, S.note_harpe(f, dur_n, 0.18 + 0.045 * rang, 0.50 + 0.07 * k, 0.64 + 0.05 * rang), tk)
        if rang >= 3:
            S.poser(out, S.gong_sanctuaire(293.7 * (1.0 + 0.06 * (rang - 3)), min(d - 0.06, 0.72 + 0.20 * rang), 0.44 + 0.12 * rang, 0.66 + 0.06 * rang), 0.04)
        if rang == 4:
            S.poser(out, S.accord_prisme([N(1), N(2), N(4), N(6)], 0.96, 0.02, 0.36, 0.56, 0.28), 0.14)
        if rang == 5:
            S.poser(out, S.hyoshigi_claque(1.05, 1.12), 0.24)
            S.poser(out, S.boum_grave(1.05, 78, 32, 0.98, 0.32), 0.24)
            S.poser(out, S.gong_sanctuaire(293.7, 1.40, 0.95, 0.76), 0.245)
            S.poser(out, S.accord_prisme([N(0), N(1), N(2), N(4), N(6)], 1.32, 0.018, 0.52, 0.72, 0.30), 0.25)

    elif skin == "Kraken":
        # Cloche de plongée bronze + pings sonar montants 1 -> 5 + bouillonnement abyssal
        S.poser(out, S.boum_grave(0.45 + 0.12 * rang, 78 + 6 * rang, 34, 0.74 + 0.07 * rang, 0.16 + 0.03 * rang), 0.000)
        S.poser(out, S.gong_sanctuaire(170.0 + 18.0 * rang, min(d - 0.05, 0.58 + 0.15 * rang), 0.64 + 0.07 * rang, 0.54 + 0.06 * rang), 0.000)
        sonar_freqs = [554.4, 659.3, 740.0, 880.0, 1108.7]
        for k in range(rang):
            tk = 0.020 + k * (0.065 if rang < 5 else 0.068)
            S.poser(out, S.sonar_ping(sonar_freqs[k], min(d - tk - 0.03, 0.52 + 0.14 * rang), 0.54 + 0.08 * k), tk)
        S.poser(out, S.nuee(d - 0.06, 20 + 14 * rang, 0.16, 1.2, 5.4 + 0.6 * rang, 0.42 + 0.08 * rang, alpha=1.9, sigma=(0.15, 0.72)), 0.03)
        if rang == 5:
            S.poser(out, S.boum_grave(1.18, 68, 26, 1.02, 0.38), 0.26)
            S.poser(out, S.gong_sanctuaire(220.0, 1.38, 0.92, 0.72), 0.26)
            S.poser(out, S.accord_prisme([554.4, 740.0, 880.0, 1108.7], 1.32, 0.018, 0.52, 0.68, 0.28), 0.265)

    elif skin == "Titan":
        # THUNK hydraulique + balises ambre montantes en fanfare industrielle 1 -> 5 + purge massive au 5e
        S.poser(out, S.boum_grave(0.44 + 0.12 * rang, 84 + 8 * rang, 34, 0.76 + 0.07 * rang, 0.15 + 0.03 * rang), 0.000)
        S.poser(out, S.meca_verrou_skin(skin, 0.88 + 0.04 * rang, 0.88 + 0.05 * rang, rang), 0.000)
        bal_freqs = [523.3, 659.3, 784.0, 987.8, 1174.7]
        for k in range(rang):
            tk = 0.022 + k * (0.062 if rang < 5 else 0.065)
            S.poser(out, S.balise_ambre(bal_freqs[k], 0.26 + 0.04 * rang, 0.60 + 0.07 * k), tk)
            S.poser(out, S.cloche_douce(bal_freqs[k], min(d - tk - 0.03, 0.42 + 0.10 * rang), 0.16 + 0.03 * rang, 0.34 + 0.06 * k, 1.5, 0.65), tk + 0.01)
        S.poser(out, S.vapeur_jet(0.30 + 0.08 * rang, 0.48 + 0.07 * rang, 780, 5600, 0.006, 0.11 + 0.025 * rang), 0.02)
        if rang >= 2:
            S.poser(out, S.verin_pneumatique(0.24 + 0.04 * rang, 0.48 + 0.08 * rang, 1.15, True), 0.06)
        if rang == 5:
            S.poser(out, S.boum_grave(1.18, 74, 24, 1.05, 0.36), 0.26)
            S.poser(out, S.enclume_forge(1.15, 0.96, 0.86), 0.26)
            S.poser(out, S.accord_prisme([523.3, 659.3, 784.0, 1046.5, 1174.7], 1.32, 0.012, 0.50, 0.78, 0.30), 0.265)

    elif skin == "Nova":
        # Sub-bloom soyeux + prisme verre/platine Eb Maj9 montant 1 -> 5 -> supernova radieuse au 5e
        S.poser(out, S.boum_grave(0.36 + 0.12 * rang, 94 + 8 * rang, 40, 0.72 + 0.07 * rang, 0.11 + 0.03 * rang), 0.000)
        S.poser(out, S.meca_verrou_skin(skin, 0.56 + 0.05 * rang, 0.98 + 0.06 * rang, rang), 0.000)
        for k, f in enumerate(seq):
            tk = 0.008 + k * pas
            dur_n = min(d - tk - 0.03, 0.42 + 0.16 * rang)
            S.poser(out, S.cloche_douce(f, dur_n, 0.16 + 0.045 * rang, 0.46 + 0.07 * k, 2.0, 0.58 + 0.06 * rang), tk)
        if rang >= 2:
            S.poser(out, S.accord_prisme(seq[:min(len(seq), 3)], min(d - 0.06, 0.48 + 0.18 * rang), 0.02, 0.22 + 0.08 * rang, 0.36 + 0.10 * rang, 0.28 + 0.03 * rang), 0.025)
        if rang == 5:
            S.poser(out, S.boum_grave(1.15, 82, 28, 1.00, 0.34), 0.24)
            S.poser(out, S.accord_prisme([N(0) * 0.5, N(0), N(1), N(2), N(3), N(4), N(5)], 1.40, 0.012, 0.62, 0.95, 0.40), 0.245)

    elif skin == "Frostwyrm":
        # Craquement de glace + pluie d'éclats cristallins + carillon boréal montant 1 -> 5 -> éclatement glacier au 5e
        S.poser(out, S.boum_grave(0.40 + 0.11 * rang, 92 + 8 * rang, 38, 0.76 + 0.06 * rang, 0.13 + 0.03 * rang), 0.000)
        S.poser(out, S.glace_craque(0.84 + 0.06 * rang, 0.92 + 0.08 * rang), 0.000)
        S.poser(out, S.eclats_glace(min(d - 0.04, 0.55 + 0.16 * rang), 16 + 10 * rang, 0.58 + 0.09 * rang, 0.20 + 0.02 * rang), 0.012)
        for k, f in enumerate(seq):
            tk = 0.014 + k * pas
            dur_n = min(d - tk - 0.03, 0.52 + 0.14 * rang)
            S.poser(out, S.cloche_douce(f, dur_n, 0.20 + 0.04 * rang, 0.42 + 0.07 * k, 1.5, 0.66), tk)
        if rang == 5:
            S.poser(out, S.boum_grave(1.12, 82, 28, 1.00, 0.34), 0.25)
            S.poser(out, S.glace_craque(1.15, 1.32), 0.25)
            S.poser(out, S.eclats_glace(1.30, 62, 0.95, 0.24), 0.255)
            S.poser(out, S.accord_prisme([N(0), N(2), N(3), N(5), N(6)], 1.35, 0.015, 0.56, 0.86, 0.36), 0.26)

    return S.master_epic(
        out,
        crete=-1.0,
        rms_cible=RMS_CIBLES[rang],
        max_drive=7.0,
        satur=1.38 + 0.04 * rang,
        fade_in=0.0006,
        fade_out=0.065,
        piece=P["piece"],
        g_rev=P["seed"] + 950 + rang,
    )


def main():
    rapport = {}
    ok_all = True
    for skin in SKINS:
        rapport[skin] = []
        rms_prev = -99.0
        for rang in range(1, 6):
            sig = generer_kill_rang(skin, rang)
            nom = f"E_{skin}_Kill_{rang}.wav"
            chemin = os.path.join(DOSSIER, nom)
            ecrire_wav(chemin, sig, S.SR)
            crete = 20.0 * np.log10(np.max(np.abs(sig)) + 1e-12)
            rms = S.rms_db(sig)
            clip = int(np.sum(np.abs(sig) >= 0.9999))
            bord = float(max(abs(sig[0]), abs(sig[-1])))
            # Centroïde spectral
            spec = np.abs(np.fft.rfft(sig))
            freqs = np.fft.rfftfreq(len(sig), 1.0 / S.SR)
            e_tot = float(np.sum(spec ** 2) + 1e-12)
            cent = float(np.sum(freqs * (spec ** 2)) / e_tot)
            hf = float(np.sum((spec[freqs > 9500.0]) ** 2) / e_tot * 100.0)
            mono_ok = rms >= rms_prev - 0.15
            rms_prev = rms
            stat = (clip == 0 and bord < 0.005 and hf <= 0.05 and mono_ok)
            if not stat:
                ok_all = False
            rapport[skin].append({
                "fichier": nom, "rang": rang, "dur": round(len(sig) / S.SR, 2),
                "crete": round(crete, 2), "rms": round(rms, 2), "cent": round(cent, 1),
                "hf": round(hf, 3), "clip": clip, "ok": stat,
            })
        r_list = " | ".join(f"K{e['rang']}:{e['dur']}s/{e['rms']}dB/{int(e['cent'])}Hz" for e in rapport[skin])
        print(f"[{skin:9s}] {r_list}")
    print(f"\nQC GLOBAL 50 WAV CRESCENDO : {'50/50 PASS' if ok_all else 'CHECK FAILED'}")
    with open(os.path.join(DOSSIER, "kills_crescendo_qc.json"), "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2)


if __name__ == "__main__":
    main()
