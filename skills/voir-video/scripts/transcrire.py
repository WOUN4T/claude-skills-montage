#!/usr/bin/env python3
"""Transcription locale gratuite (faster-whisper, CPU). Mots horodates.
Usage: uv run --with faster-whisper --with numpy transcrire.py media.(mp4|mp3|wav) sortie_dir [--model small] [--lang fr]
Sorties: transcript.json (segments + mots), transcript.txt ([mm:ss] texte)."""
import argparse, json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
p = argparse.ArgumentParser(); p.add_argument("media"); p.add_argument("out")
p.add_argument("--model", default="small"); p.add_argument("--lang", default=None)
a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
# Decodage par ffmpeg -> numpy (evite le decodeur av, casse ici)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.media, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
if audio.size == 0: sys.exit("pas d'audio")
m = WhisperModel(a.model, device="cpu", compute_type="int8")
segs, info = m.transcribe(audio, language=a.lang, word_timestamps=True, vad_filter=True)
out, lines = [], []
for s in segs:
    out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]})
    lines.append(f"[{int(s.start//60):02d}:{s.start%60:05.2f}] {s.text.strip()}")
json.dump({"lang": info.language, "duration": round(info.duration, 2), "segments": out},
          open(f"{a.out}/transcript.json", "w"), ensure_ascii=False, indent=1)
open(f"{a.out}/transcript.txt", "w").write("\n".join(lines) + "\n")
print(f"OK {len(out)} segments, langue {info.language} -> {a.out}/transcript.txt")
