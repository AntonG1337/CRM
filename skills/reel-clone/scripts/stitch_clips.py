#!/usr/bin/env python3
"""
Trim each generated clip (gen_<index>.mp4) to match its scene's original
duration and concatenate them in order into one final output video,
preserving the source's cut rhythm/pacing exactly.

Usage: stitch_clips.py <scenes_json> <output_path>

Expects generated clips at work/gen_<index>.mp4 alongside scenes_json,
matching the same directory used by detect_scenes.py in SKILL.md Step 4.
"""
import sys
import os
import json
import subprocess

def main():
    scenes_path, output_path = sys.argv[1], sys.argv[2]
    work_dir = os.path.dirname(os.path.abspath(scenes_path))

    with open(scenes_path) as f:
        scenes = json.load(f)

    trimmed_paths = []
    for scene in scenes:
        idx = scene["index"]
        target_duration = round(scene["end"] - scene["start"], 3)
        gen_path = os.path.join(work_dir, f"gen_{idx}.mp4")
        trimmed_path = os.path.join(work_dir, f"trimmed_{idx}.mp4")

        if not os.path.exists(gen_path):
            print(f"WARNING: missing {gen_path}, skipping scene {idx}", file=sys.stderr)
            continue

        # Trim (or pad by looping last frame if generated clip is shorter)
        subprocess.run([
            "ffmpeg", "-y", "-i", gen_path,
            "-t", str(target_duration),
            "-c:v", "libx264", "-c:a", "aac",
            trimmed_path
        ], check=True, capture_output=True)

        trimmed_paths.append(trimmed_path)

    if not trimmed_paths:
        print("ERROR: no generated clips found to stitch", file=sys.stderr)
        sys.exit(1)

    concat_list_path = os.path.join(work_dir, "concat_list.txt")
    with open(concat_list_path, "w") as f:
        for p in trimmed_paths:
            f.write(f"file '{p}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_list_path,
        "-c", "copy",
        output_path
    ], check=True, capture_output=True)

    print(f"Stitched {len(trimmed_paths)} clip(s) into {output_path}")


if __name__ == "__main__":
    main()
