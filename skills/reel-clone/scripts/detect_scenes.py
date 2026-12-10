#!/usr/bin/env python3
"""
Detect scene/cut boundaries in a video and write them as a clean,
non-overlapping, gap-free list of scenes covering the full video.

Usage: detect_scenes.py <input_video> <output_json>

Requires: scenedetect (pip install scenedetect[opencv] --break-system-packages)
Falls back to treating the whole video as one scene if scenedetect
isn't available or finds no cuts - a single continuous clip (e.g. a
4-second flex clip) is a valid, expected result, not a failure.
"""
import sys
import json
import subprocess

MIN_SCENE_SECONDS = 0.5  # scenes shorter than this get merged into the previous one


def get_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True
    )
    return float(out.stdout.strip())


def detect_with_scenedetect(path):
    from scenedetect import open_video, SceneManager
    from scenedetect.detectors import ContentDetector

    video = open_video(path)
    scene_manager = SceneManager()
    scene_manager.add_detector(ContentDetector(threshold=27.0))
    scene_manager.detect_scenes(video)
    scene_list = scene_manager.get_scene_list()
    return [(s.get_seconds(), e.get_seconds()) for s, e in scene_list]


def clean_scenes(raw_scenes, total_duration):
    """Force sequential, non-overlapping, gap-free boundaries and merge
    any scene under MIN_SCENE_SECONDS into the previous one."""
    if not raw_scenes:
        return [(0.0, total_duration)]

    # Force sequential: each scene starts exactly where the previous ended
    fixed = []
    prev_end = 0.0
    for start, end in raw_scenes:
        start = max(start, prev_end)
        if end <= start:
            continue  # degenerate, skip
        fixed.append([start, end])
        prev_end = end

    if not fixed:
        return [(0.0, total_duration)]

    fixed[-1][1] = total_duration  # ensure full coverage to the end

    # Merge too-short scenes into the previous one
    merged = [fixed[0]]
    for start, end in fixed[1:]:
        if end - start < MIN_SCENE_SECONDS and merged:
            merged[-1][1] = end
        else:
            merged.append([start, end])

    return [(s, e) for s, e in merged]


def main():
    input_path, output_path = sys.argv[1], sys.argv[2]
    duration = get_duration(input_path)

    try:
        raw = detect_with_scenedetect(input_path)
    except Exception as e:
        print(f"scenedetect unavailable or failed ({e}); treating as one scene", file=sys.stderr)
        raw = []

    scenes = clean_scenes(raw, duration)

    result = [
        {"index": i, "start": round(s, 3), "end": round(e, 3)}
        for i, (s, e) in enumerate(scenes)
    ]

    with open(output_path, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {len(result)} scene(s) to {output_path}")


if __name__ == "__main__":
    main()
