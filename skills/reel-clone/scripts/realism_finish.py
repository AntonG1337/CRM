#!/usr/bin/env python3
"""Realism finishing pass for AI-generated vertical video.

Fixes the three things that make AI clips look fake/laggy on a phone:
  1. Uneven cadence: AI models render ~24fps and pad to 30/60 with held and
     interpolated frames -> visible stutter. We detect the native cadence per
     shot and keep only evenly-timed real frames at 24fps.
  2. Mushy detail: light temporal denoise + contrast-adaptive sharpen (no halos).
     No grain is added (grain + platform recompression = mud).
  3. Quiet/jumpy audio: compress + loudnorm to -14 LUFS (TikTok/Reels level).

Usage:
  python realism_finish.py input.mp4 output.mp4 [--fps 24] [--no-cadence]

Prints stall % before/after so you can verify the result.
"""
import argparse, json, subprocess, sys
import numpy as np

SMALL_W, SMALL_H = 96, 170


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate", "-of", "json", path])
    s = json.loads(out)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    has_audio = bool(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
        "stream=index", "-of", "csv=p=0", path]).strip())
    return s["width"], s["height"], float(n) / float(d), has_audio


def small_frames(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", path, "-vf",
        f"scale={SMALL_W}:{SMALL_H},format=gray", "-f", "rawvideo", "-"])
    return np.frombuffer(raw, np.uint8).reshape(-1, SMALL_H, SMALL_W).astype(np.float32)


def diffs_between(fr, idx):
    return np.array([np.abs(fr[b] - fr[a]).mean() for a, b in zip(idx[:-1], idx[1:])])


def stall_pct(d, eps=0.35):
    return 100.0 * (d < eps).mean() if len(d) else 0.0


def pick_frames(fr, fps_in, fps_out):
    """Per shot, choose the sampling phase giving the most even motion."""
    n = len(fr)
    d = np.r_[0, diffs_between(fr, list(range(n)))]
    med = np.median(d[d > 0.35]) if (d > 0.35).any() else 1.0
    cuts = [0] + [i for i in range(1, n) if d[i] > max(12.0, 6 * med)] + [n]
    keep = []
    step = fps_in / fps_out
    for a, b in zip(cuts[:-1], cuts[1:]):
        best = None
        for ph in np.arange(0, step, 1.0 if step >= 1 else step):
            idx = []
            t = a + ph
            while t < b - 1e-6:
                i = int(round(t))
                if a <= i < b and (not idx or i > idx[-1]):
                    idx.append(i)
                t += step
            if len(idx) < 2:
                cand = idx
                score = 0
            else:
                pd = diffs_between(fr, idx)
                stalls = (pd < 0.35).mean()
                cv = pd.std() / (pd.mean() + 1e-6)
                score = stalls * 10 + cv
                cand = idx
            if best is None or score < best[0]:
                best = (score, cand)
        keep += best[1]
    return keep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--no-cadence", action="store_true")
    ap.add_argument("--crf", default="16")
    a = ap.parse_args()

    w, h, fps_in, has_audio = probe(a.inp)
    fr = small_frames(a.inp)
    before = stall_pct(diffs_between(fr, list(range(len(fr)))))
    print(f"input: {w}x{h} @ {fps_in:.2f}fps, {len(fr)} frames, stalls {before:.1f}%")

    if a.no_cadence or fps_in <= a.fps + 0.5:
        keep = list(range(len(fr)))
        out_fps = fps_in
    else:
        keep = pick_frames(fr, fps_in, a.fps)
        out_fps = a.fps
    after = stall_pct(diffs_between(fr, keep))
    print(f"keeping {len(keep)} frames @ {out_fps:g}fps, stalls {after:.1f}%")

    # Even-size 1080x1920 output (crop-to-fill if aspect differs)
    vf = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
          "hqdn3d=1:1:2:2,cas=0.7,"
          "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{w}x{h}", "-r", f"{out_fps}", "-i", "-"]
    if has_audio:
        enc_cmd += ["-i", a.inp]
    enc_cmd += ["-map", "0:v"]
    if has_audio:
        enc_cmd += ["-map", "1:a", "-af",
                    "acompressor=threshold=-26dB:ratio=3:attack=15:release=250:makeup=3,"
                    "loudnorm=I=-14:LRA=9:TP=-1.5,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k"]
    enc_cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "slow", "-tune", "film",
                "-crf", a.crf, "-maxrate", "16M", "-bufsize", "32M",
                "-profile:v", "high", "-level", "4.2",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-movflags", "+faststart", "-shortest", a.out]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    fsize = w * h * 3
    keep_set = set(keep)
    i = 0
    while True:
        buf = dec.stdout.read(fsize)
        if len(buf) < fsize:
            break
        if i in keep_set:
            enc.stdin.write(buf)
        i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    if enc.returncode:
        sys.exit("encode failed")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
