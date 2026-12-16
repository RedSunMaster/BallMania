"""Writes the chosen music to ../Final: Stroll as the main track, Crunch as the intense one.
It copies the reviewed files at a set loudness, so the game gets exactly what was approved.
(Regenerating Crunch on its own gives the same notes with slightly different pad and shaker takes.)
Run: python make_final_music.py, then reimport S_Music_Main and S_Music_Intense in the editor."""
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent

for name, source, rms_db in (("S_Music_Main", "music_main_D_stroll", -20.0),  # as loud as the track it replaces
                             ("S_Music_Intense", "music_intense_A_crunch", -19.0)):
    with wave.open(str(HERE / f"{source}.wav")) as w:
        rate = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768
    x = x * (10 ** (rms_db / 20) / np.sqrt(np.mean(x ** 2)))
    assert np.abs(x).max() < 1, "would clip"
    with wave.open(str(HERE.parent / "Final" / f"{name}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.round(x * 32767).astype("<i2").tobytes())
    print(f"{name:16s} {len(x) / rate:6.2f}s  peak {np.abs(x).max():.2f}")
