"""Bruitages + nappe musicale synthetises (numpy) et mix final avec la voix.
Usage: python audio.py voix.mp3 video.mp4 out.mp4"""
import sys, os, subprocess, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SR = 44100
rng = np.random.default_rng(0)
def env(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); from scipy.signal import lfilter; return lfilter([1 - a], [1, -a], x)
def highpass(x, cut): return x - lowpass(x, cut)
def bandpass(x, lo, hi): return lowpass(highpass(x, lo), hi)

def sfx_bank():
    b = {}
    n = int(.7 * SR); t = np.arange(n) / SR; nz = rng.normal(0, 1, n)
    sweep = np.sin(np.pi * t / .7) ** 2; b["whoosh"] = bandpass(nz, 300, 3000) * sweep * .5
    n = int(1.4 * SR); t = np.arange(n) / SR
    b["impact"] = (np.sin(2 * np.pi * (55 * t - 12 * t * t)) * env(n, .003, .45) + lowpass(rng.normal(0, 1, n), 800) * env(n, .001, .08)) * .9
    n = int(.35 * SR); t = np.arange(n) / SR
    b["stamp"] = (np.sin(2 * np.pi * 90 * t) * env(n, .001, .06) + lowpass(rng.normal(0, 1, n), 2500) * env(n, .001, .04)) * .9
    n = int(.12 * SR); b["pin"] = highpass(rng.normal(0, 1, n), 2000) * env(n, .0005, .012) * .6
    n = int(.08 * SR); click = bandpass(rng.normal(0, 1, n), 1500, 6000) * env(n, .0005, .01)
    ty = np.zeros(int(1.6 * SR))
    for k in range(14):
        p = int((k * .1 + rng.random() * .03) * SR); ty[p:p + len(click)] += click * (.5 + .4 * rng.random())
    b["type"] = ty * .55
    sh = np.zeros(int(.25 * SR)); sh[:len(click)] += click; sh[int(.09 * SR):int(.09 * SR) + len(click)] += click * .8; b["shutter"] = sh * .7
    n = int(.4 * SR); g = np.round(rng.normal(0, 1, n) * 3) / 3 * (np.arange(n) % 2205 < 1400); b["glitch"] = bandpass(g, 200, 5000) * .35
    n = int(.15 * SR); t = np.arange(n) / SR; b["pop"] = np.sin(2 * np.pi * (500 + 900 * t) * t) * env(n, .002, .04) * .35
    n = int(.9 * SR); t = np.arange(n) / SR
    b["news"] = (np.sin(2 * np.pi * 880 * t) * (t < .18) + np.sin(2 * np.pi * 660 * t) * (t > .2)) * env(n, .005, .35) * .25
    return b

def music(dur):
    """nappe sombre (re mineur) : pads + basse + pulsation discrete"""
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    chords = [[38, 50, 53, 57], [34, 46, 50, 53], [31, 43, 46, 50], [33, 45, 49, 52]]  # Dm Bb Gm A (midi)
    L = 8.0
    for ci in range(int(dur / L) + 1):
        a, bnd = int(ci * L * SR), min(n, int((ci + 1) * L * SR + SR))
        if a >= n: break
        tt = t[a:bnd] - ci * L; e = np.minimum(1, tt / 1.5) * np.minimum(1, np.maximum(0, (L + 1 - tt)) / 1.5)
        for m in chords[ci % 4]:
            f = 440 * 2 ** ((m - 69) / 12)
            for det in (-.15, .15):
                out[a:bnd] += .05 * e * (2 * ((tt * f * (1 + det / 100)) % 1) - 1)
        fb = 440 * 2 ** ((chords[ci % 4][0] - 12 - 69) / 12); out[a:bnd] += .12 * e * np.sin(2 * np.pi * fb * tt)
    out = lowpass(lowpass(out, 900), 1400)
    pulse = np.zeros(n); bt = 60 / 76; n1 = int(.25 * SR); tk = np.sin(2 * np.pi * 50 * np.arange(n1) / SR) * env(n1, .002, .08)
    for k in range(int(dur / bt)):
        p = int(k * bt * SR)
        if p + n1 < n: pulse[p:p + n1] += tk * (1 if k % 2 == 0 else .55)
    out += .35 * pulse
    out += .02 * lowpass(rng.normal(0, 1, n), 400)
    return out / np.max(np.abs(out)) * .5

def cues():
    j = json.load(open(sys.argv[4])); c = []
    for i, (t, th) in enumerate(j["cuts"]):
        pass  # pas de swoosh
    for t, k in j["keys"]:
        c.append((t, {"big": "impact", "count": "impact", "trio": "pop", "tag": "pop", "sub": "pop"}[k], .35 if k in ("big", "count") else .2))
    return c

if __name__ == "__main__":
    voice, video, out = sys.argv[1:4]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice], capture_output=True, text=True).stdout)
    n = int(dur * SR); fx = np.zeros(n); bank = sfx_bank()
    for t0, name, g in cues():
        s = bank[name]; p = int(max(0, t0) * SR); e = min(n, p + len(s)); fx[p:e] += s[:e - p] * g
    import wave
    def wav(path, x):
        x = np.clip(x, -1, 1); w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    wav("render_tmp/fx.wav", fx * .5); wav("render_tmp/music.wav", music(dur))
    # mix : voix -14 LUFS, musique duckee sous la voix (sidechain), bruitages
    MV = os.environ.get("MUSIC_VOL", "0.10")
    fc = ("[0:a]aformat=sample_rates=44100:channel_layouts=mono,asplit=2[v][vsc];"
          f"[1:a]volume={MV}[m];[m][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
          "[2:a]volume=0.6[fx];[v][md][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", "render_tmp/music.wav", "-i", "render_tmp/fx.wav", "-filter_complex", fc,
                    "-map", "[a]", "-ar", "48000", "-ac", "2", "render_tmp/mix_pass1.wav"], check=True)
    # 2e passe pour -14 exact
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "render_tmp/mix_pass1.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", "render_tmp/mix_pass1.wav", "-af", ln + ",aresample=48000", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("ok", out)
