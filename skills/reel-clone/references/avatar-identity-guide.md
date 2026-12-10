# Keeping avatar identity locked across generations

**Use video-to-video character swap (Higgsfield Recast or equivalent), not text/image-to-video generation.**

The earlier version of this skill extracted a still frame and wrote a text description
of the scene, then generated a brand-new video from that text plus a reference image.
That produces a *reinterpretation* of the scene, not a clone — text descriptions lose
detail (exact camera path, exact lighting falloff, exact background elements), and the
generation model fills those gaps with its own guesses. That's why output looked like
random/unrelated generations and burned credits on retries.

**The correct approach: feed the actual cut source clip into a video-to-video
character-swap tool**, along with the avatar's reference image. This class of tool
(Higgsfield calls theirs "Recast"/"Character Swap") reads the real motion, camera work,
lighting, and background from the clip itself and re-renders only the person — so the
result is a genuine 1:1 clone with a new identity, not a new video "inspired by" a
description of the old one.

## Rules

- Never write a scene-description text prompt for the generation call itself. The
  source clip already contains everything (camera, lighting, background, motion) —
  restating it in text is redundant at best and a source of drift at worst.
- Always pass the real cut clip (`scene_<index>.mp4`), not a still frame, as the input.
- Identity comes from the avatar's reference image/character (e.g. a saved Higgsfield
  Soul character), never from a physical description in text.
- If an avatar has separate before/after reference images, pick the correct one for
  the scene's intended state (see SKILL.md Step 3.5) rather than describing the state
  change in text.
- If the connected Higgsfield MCP tools don't include a video-to-video/character-swap
  option, stop and say so — don't fall back to text-to-video, since that's the exact
  failure mode this doc exists to prevent.
