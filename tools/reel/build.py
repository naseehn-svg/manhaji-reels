"""Build narration track + beat timings for a reel.

Usage: SSL_CERT_FILE=... python3 build.py reel01.json build/reel01
Writes <out>/timings.json and <out>/audio.wav
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000


def load(path):
    """Decode to mono float32, trimming leading/trailing silence."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-af",
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
         "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def tone(freqs, dur, decay, vol=0.25):
    t = np.arange(int(SR * dur)) / SR
    y = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate(freqs))
    return (y * np.exp(-t * decay) * vol).astype(np.float32)


def seq(notes, step, dur, decay, vol=0.22):
    out = np.zeros(int(SR * (step * len(notes) + dur)), dtype=np.float32)
    for i, f in enumerate(notes):
        s = tone([f, f * 2, f * 3], dur, decay, vol)
        a = int(SR * step * i)
        out[a:a + len(s)] += s
    return out


def sfx(name):
    if name == "ding":
        return seq([880, 1318.5], 0.09, 0.7, 6)
    if name == "tick":
        return tone([1400], 0.06, 60, 0.18)
    if name == "buzz":
        t = np.arange(int(SR * 0.45)) / SR
        return (np.sign(np.sin(2 * np.pi * 110 * t)) * 0.12 * np.exp(-t * 3)).astype(np.float32)
    if name == "alert":
        return seq([660, 550, 660, 550], 0.12, 0.14, 12, 0.2)
    if name == "tada":
        return seq([523.25, 659.25, 783.99, 1046.5], 0.11, 0.9, 4)
    raise ValueError(name)


def main(script, out):
    cfg = json.load(open(script, encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "tts.py"), script, os.path.join(out, "vo")], check=True)

    t, timings, clips, events = 0.6, {}, [], []
    for s in cfg["scenes"]:
        if s.get("vo"):
            clip = load(os.path.join(out, "vo", s["id"] + ".mp3"))
            dur = len(clip) / SR + s.get("gap", cfg.get("gap", 0.3))
            clips.append((t, clip))
        else:
            dur = float(s["timer"])
            events += [(t + k, "tick") for k in range(int(dur))]
        if s.get("sfx"):
            events.append((t + s.get("sfxAt", 0.0), s["sfx"]))
        timings[s["id"]] = {"s": round(t, 3), "e": round(t + dur, 3)}
        t += dur
    total = t
    buf = np.zeros(int(SR * total) + SR, dtype=np.float32)
    for at, clip in clips:
        a = int(at * SR)
        buf[a:a + len(clip)] += clip * 0.95
    for at, name in events:
        s = sfx(name)
        a = int(at * SR)
        buf[a:a + len(s)] += s
    buf = np.clip(buf[:int(SR * total)], -1, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    os.path.join(out, "audio.wav")], input=buf.tobytes(), check=True)
    timings["_total"] = round(total, 3)
    json.dump(timings, open(os.path.join(out, "timings.json"), "w"), indent=1)
    print("total %.1fs" % total)


main(sys.argv[1], sys.argv[2])
