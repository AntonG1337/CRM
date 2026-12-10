---
name: reel-clone
description: Clone the style of a TikTok/Reel/Pinterest video (background, zooms, cut rhythm, pacing) and re-shoot it with a chosen AI avatar in place of the original person. Use this whenever the user drops a video link or file and names an avatar — e.g. "clone this with Marcus" or "make a version of this with my avatar". Produces one finished, ready-to-post video per run. Always use this skill for that workflow instead of manually improvising scene detection or prompt-writing — it standardizes both so output stays consistent across avatars and accounts.
---

# Reel Clone

Turn one reference video into one finished avatar video, preserving the reference's cut rhythm, pacing, zooms, and backgrounds, and swapping in the user's avatar for the person/product.

## Inputs required from the user (ask only what's missing)

1. **Source** — a URL (TikTok/Instagram/Pinterest/YouTube Shorts) or a local video file.
2. **Avatar** — which avatar identity to use. The user should have a reference image (or a folder of reference images) for this avatar already on disk — ask for the path if not given. Never ask the user to re-describe the avatar in words; the reference image carries the identity, not a text description.
3. **Product** (optional) — if a product needs to appear (e.g. a supplement bottle), get a reference image for it too.

Do not ask more than this. Everything else (scene count, timing, prompt wording) is derived automatically.

## Pipeline

### Step 1 — Download the source
If given a URL, download it:
```bash
yt-dlp -f "bv*+ba/b" -o "/home/claude/reel-clone/work/source.mp4" "<URL>"
```
If given a local file, copy it to `/home/claude/reel-clone/work/source.mp4` instead.

### Step 2 — Detect scenes automatically
Run the bundled scene detector:
```bash
python /mnt/skills/user/reel-clone/scripts/detect_scenes.py /home/claude/reel-clone/work/source.mp4 /home/claude/reel-clone/work/scenes.json
```
This writes a JSON list of `{index, start, end}` covering the whole video with no gaps or overlaps (adjacent scenes always share a boundary, never overlap — see script for the merge-short-scene logic already handled for you). Read `scenes.json` before continuing.

If the video is a single continuous shot (common for a 4-second clip), expect exactly one scene — that's correct, not a failure.

### Step 3 — Cut each scene into its own clip
Before generating anything, physically cut the source video into per-scene clips (not just a text description of them):
```bash
ffmpeg -i /home/claude/reel-clone/work/source.mp4 -ss <start> -to <end> -c copy /home/claude/reel-clone/work/scene_<index>.mp4
```
Do this for every scene in `scenes.json`. These clips are the actual motion/lighting/background source — they do the identity-preserving work, not a text prompt.

### Step 3.5 — Pick the right reference image per scene (before/after avatars)
Many source clips for this workflow are two-clip before/after videos: the first clip shows a "before transformation" state, the second shows "after transformation." Each character may have its own before/after reference pair, named however the user names it (e.g. "Adam before"/"Adam after", "Day One"/"Week 8" — don't assume a fixed label scheme, match by whatever before/after naming the user gives for that character).
- Default: earlier scene(s) → the "before" reference, later scene(s) → the "after" reference, splitting at the midpoint of the scene list unless the user specified otherwise.
- If the user explicitly states which scenes/timestamps map to which reference, follow that instead of the default split.
- If the character only has one reference image (no before/after pair), use it for every scene as before.
- If it's ambiguous which of the two provided images is "before" vs "after" (naming doesn't make it obvious), ask once rather than guessing.
State which reference you're using per scene before generating, so the user can correct it if the default split is wrong for that particular clip.

### Step 4 — Generate each scene using video-to-video character swap, NOT text-to-video
**This is the step that must be a 1:1 identity swap, not a creative reinterpretation.** Do not extract a frame and write a text description of the scene to feed a text/image-to-video model — that produces a loose reinterpretation, wastes credits on retries, and is the wrong tool for this job.

Instead, find and use Higgsfield's **video-to-video character swap / Recast** capability specifically (check the available Higgsfield MCP tools for one that takes a source *video* plus a character/identity reference — as opposed to a tool that only accepts a text prompt and generates from scratch). Feed it:
- The actual cut scene clip from Step 3 (`scene_<index>.mp4`) as the motion/lighting/background source
- The correct avatar reference (before or after, per Step 3.5) as the identity to swap in

**Critical: this must be a two-step generation, not a direct Soul ID reference.** Higgsfield's video-to-video/motion-transfer tool (e.g. `motion_control`) takes a still-image reference (`image_id`), not a Soul ID directly — Soul IDs only plug into still-image generation models (e.g. `soul_2`/`text2image_soul_v2`, `soul_cinema_studio`). So per scene:
1. First generate a plain identity still from the correct character's trained Soul ID (before or after, per Step 3.5) — neutral framing, no scene-specific prompt, just the character. This is a fresh generation per scene, not a reused stored/uploaded image like "Avatar 1" — reusing an old static reference image instead of generating fresh from the Soul ID is what caused wrong-person results before.
2. Feed that new still's resulting job/image ID into the video-to-video motion-transfer tool as its `image_id`, paired with that scene's cut clip (`scene_<index>.mp4`) as the motion source.

Before submitting each motion-transfer job, state explicitly: which Soul ID was used, the resulting still's job ID, and which scene it's paired with — so a mistake is visible before rendering (which costs time/credits) rather than after.

This preserves the original motion, camera work, lighting, and background exactly, and only replaces the person — which is the actual goal, not a scene rebuilt from a description. Do not write a scene-description text prompt for this step at all; the only text this call needs is the `@name` identity tag, never a description of camera/setting/pose, since the source clip already carries all of that.

If no video-to-video/character-swap tool is available among the connected Higgsfield MCP tools, stop and tell the user explicitly rather than falling back to text-to-video generation — that fallback is what caused the bad results and wasted credits last time.

**Always request 9:16 vertical output.** Every generation call to Higgsfield must specify a 9:16 aspect ratio (or the tool's equivalent parameter — e.g. `aspect_ratio: "9:16"` or a vertical/portrait/TikTok preset if that's how the tool exposes it) — this is a fixed default for every run, not something to ask the user about each time. If a scene's source clip isn't already 9:16, request output at 9:16 anyway rather than preserving the source's original ratio, since the final deliverable always needs to be vertical for these accounts.


**Realism rules for this step** (full detail in `references/realism-playbook.md`):
- The identity still from the Soul ID is the start frame, and realism lives in the start frame. Generate it in real-phone conditions: lived-in room, uneven warm practical light, off-center framing, natural skin texture. Not studio light, not a seamless backdrop.
- Keep any extra text positive and short. Describe what you want ("a single small red dot on the floor, the air is clear"), never "no X". Negations are a coin toss on these models.
- Never generate text or logos. Products are "plain, matte, no text" in generation; the real logo or caption goes on in the edit.
- Reject and regenerate any take with: morphing hands or fur, a subject that changes size, garbled text, a visible laser beam or glowing light rays, or a camera glide that is too smooth.

Save each result as `/home/claude/reel-clone/work/gen_<index>.mp4`.

### Step 5 — Stitch back together in original order and timing
```bash
python /mnt/skills/user/reel-clone/scripts/stitch_clips.py /home/claude/reel-clone/work/scenes.json /home/claude/reel-clone/work/output.mp4
```
Since Step 4 now swaps directly on the original scene clip (video-to-video), durations should already match closely — this step is a safety-net trim for any small drift and concatenates the scenes in order.

**Aspect ratio safety check:** after stitching, verify the final `output.mp4` is actually 9:16 before delivering it:
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 /home/claude/reel-clone/work/output.mp4
```
If it isn't 9:16 (e.g. a generation came back a different ratio despite the request), correct it before Step 6 rather than delivering an off-ratio video:
```bash
ffmpeg -i /home/claude/reel-clone/work/output.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy /home/claude/reel-clone/work/output_916.mp4
```
(Crop-to-fill keeps the subject centered rather than letterboxing/squishing — adjust the crop expression if the subject isn't centered in frame.)


### Step 5.5 — Realism finish (always run; this is what makes it look real on a phone)
AI generators render at about 24fps natively and pad the output to 30 or 60fps with held and interpolated frames. On a phone that reads as lag and "AI": a test clip had 28% stalled frames. This pass removes the padding, keeps only the real, evenly timed frames at 24fps, applies a light denoise and halo-free sharpen (no added grain), tags bt709 colour, and normalizes audio to −14 LUFS:
```bash
python /mnt/skills/user/reel-clone/scripts/realism_finish.py /home/claude/reel-clone/work/output.mp4 /home/claude/reel-clone/work/final.mp4
```
It prints stall % before and after. After should be about 0–2%. Then verify that the output's own consecutive frames never repeat:
```bash
ffmpeg -v error -i /home/claude/reel-clone/work/final.mp4 -vf "scale=270:480,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - | grep -o 'YAVG=[0-9.]*' | awk -F= '{n++; if($2<0.3)s++} END{print "frames",n,"stalls",s+0}'
```
Do not "fix" lag with motion interpolation (minterpolate, RIFE, or blending to 60 or 30fps): it smears small fast objects and ghosts edges. Do not add film grain: platform recompression turns it into mush. Deliver `final.mp4`, not `output.mp4`.

Hook check: if nothing moves in the first ~1.5s, offer a hook-first cut that cold-opens on the highest-motion moment (trim and concat in ffmpeg; keep the audio running continuously underneath).

### Step 6 — Deliver
Present `/home/claude/reel-clone/work/final.mp4` to the user. Tell them how to keep the quality: never judge or share it from the Google Drive or Dropbox app preview, which streams a low-res transcode. Save the real file to the phone first (iPhone: Drive → ⋮ → Send a copy → Save Video; Android: ⋮ → Download), or AirDrop it. Avoid iMessage, WhatsApp, and Google Photos "Storage saver". Turn on TikTok "Upload HD" or Instagram "Upload at highest quality". Ask if they want captions/text overlays added — if yes, write new caption text in the same visual style (position/timing) as the source, never copying the source's actual wording verbatim, and burn it in with ffmpeg drawtext or hand off to their existing caption tool.

## Running this 100+ times a day

- This entire pipeline is one skill invocation per source video — don't build a queue system on top of it unless asked. Just run it again for the next link.
- **Render time (the motion-transfer/video-to-video step) is the real bottleneck, not the pipeline scripts** — expect several minutes per scene at higher quality tiers regardless of how efficient the surrounding steps are. The lever for volume is running multiple source videos' pipelines concurrently (submit generation jobs for video 2 while video 1's are still rendering), not trying to make a single video finish faster.
- If several links need cloning in one sitting, kick off Steps 1-4 (download through job submission) for each one without waiting for the previous video's render to finish, then collect/stitch results as they complete.
- **Never silently fall back to a generic/stored reference image if a Soul ID lookup or still-generation step fails.** Stop and tell the user explicitly — a silent fallback to something like an old "Avatar 1" static image is what caused wrong-person results before, and it's worse than an error because it looks like it worked.
- If Higgsfield generation is the bottleneck (rate limits, credits), that's a Higgsfield account/plan question, not a pipeline problem — flag it to the user rather than trying to work around it.
