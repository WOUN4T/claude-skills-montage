"""Transcription mot a mot rapide : 4 parties coupees aux silences, en parallele. python transcrire.py voix.mp3 words.json [langue]"""
import json, sys, subprocess, numpy as np
from multiprocessing import get_context
SR = 16000
def job(a):
    x, off, lg = a
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1); s, _ = m.transcribe(x, language=lg, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    return [dict(w=w.word, s=round(w.start + off, 2), e=round(w.end + off, 2)) for g in s for w in g.words]
if __name__ == "__main__":
    lg = sys.argv[3] if len(sys.argv) > 3 else "fr"
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).copy()
    c = [0]; h = int(.3 * SR); en = np.convolve(x ** 2, np.ones(h) / h, "same")
    for k in (1, 2, 3): m = len(x) * k // 4; a = m - 8 * SR; c.append(a + int(en[a:m + 8 * SR].argmin()))
    c.append(len(x))
    with get_context("spawn").Pool(4) as p: R = p.map(job, [(x[a:b], a / SR, lg) for a, b in zip(c, c[1:])])
    W = [w for r in R for w in r]; json.dump(W, open(sys.argv[2], "w"), ensure_ascii=False); l = []
    for i, w in enumerate(W):
        l.append(w)
        if w["w"].strip()[-1:] in ".!?,:;" or i + 1 == len(W) or W[i + 1]["s"] - w["e"] > .45 or len(l) >= 16: print(f'{l[0]["s"]:.1f}', "".join(q["w"] for q in l).strip()); l = []
