# AI Video Realism Playbook: Cat Laser Ad
*Built 10 Dec 2026 from public practitioner sources (Reddit r/Seedance_AI, creator and vendor guides, Runway, Kling and Seedance docs) and from a frame-by-frame review of your current Higgsfield clip. Sources are at the bottom. Most guides are vendor blogs, so the rules below are the ones that several independent sources agree on.*

---

## The 8 rules (in order of impact)

1. **Start from an image, never from text alone.** Generate or shoot one approved still first, then animate it (image-to-video). Text-to-video gives you a different product, and a different cat, in every clip. Runway says image- or reference-driven generation gives "the most realistic motion", while text-only prompts give "more unrealistic motion or morphing".
2. **Put realism in the start frame, not the prompt.** If the start frame is studio-lit, writing "handheld phone footage" won't fix it. Build the start frame in the conditions you want: a messy real apartment, uneven warm light, off-center framing.
3. **Describe what you want; don't list what you don't want.** A team running paid A/B tests on r/Seedance_AI found that negations are "a coin toss on these models". "NEVER illustration style" lost every run against a plain positive description of real footage. So write "only a small red dot is visible on the floor", not "no laser beam".
4. **One action per beat, short clips.** Give one simple action per 3–5 second clip. Fast or complex motion is where fur slides, edges warp and text drifts. Build the gag in the edit instead of asking the model for a chain of movements.
5. **Over 15 seconds, use one continuous take, not stitched prompts.** Two 15-second prompts stitched together drifted to a different room, light and props even with the same character text (r/Seedance_AI). Stitch only where there's a hard cut in the story.
6. **Keep text and logos out of generation completely.** Models misspell and morph text, which is how you got "elmudo". Keep the product blank in generation, and add the real logo or captions as an overlay in the edit.
7. **The camera must move like a phone in a hand.** A perfectly smooth glide is the #1 tell. Use: handheld, slight shake, off-center, a small framing correction, a touch of focus hunting.
8. **Finish in post:** a light grain you can't consciously see, a slight softening, a warm uneven grade, a constant 30fps, and an export about 10–15 Mbps at 1080×1920. Platforms recompress anyway, so a bigger file doesn't mean a better look.

---

## What was wrong with your clip, and the fix for each

| Tell in your clip | Fix |
|---|---|
| Visible red beam through the air | Positive phrasing: *"a single small bright red dot moves across the wooden floor; the air between the device and the floor is clear and empty"*. Or generate with the laser off and add the dot in post (most reliable). |
| Glowing red bloom on the cabinet | Same as above. Also: *"the dot is tiny, about the size of a fingertip, slightly soft at the edges"*. |
| Garbled "elmudo" logo, product shape changes | Use one canonical product photo as the start frame for every product shot. Prompt the body as *"plain matte white body"*. Add the ROJECO logo in the edit if you want it. |
| Cat changes size (adult, then kitten) | Use the same cat reference image for every clip, and describe it identically: *"one adult orange tabby, large and chunky, about 5 kg"*. Pick from takes and reject any where it shrinks. |
| Fur smearing mid-pounce | Use shorter pounce clips (2–3 s), ask for *"calm, natural motion"*, and choose crouch-and-wiggle shots over full mid-air leaps. Or use slow motion of real footage. |
| Catalog kitchen, smooth push-in | Use a lived-in apartment start frame and handheld camera language (rule 7). |
| Weak opening (cat lying on a cat tree for 4 s) | Open on the hook shot: pet-cam view, the cam timestamp, the pounce. |
| 68 Mbps, 60fps, duplicated frames | Export at a constant 30fps, about 10–15 Mbps. Already done for you in `ad-exports/`. |

---

## Ready-to-paste prompts (image-to-video, start frame attached)

**Shot A: Pet-cam hook (3–5 s)**
> Security camera footage from a small home pet camera mounted high in the corner of a lived-in apartment living room, wide slightly fisheye view, slightly soft focus, mild compression, afternoon window light, a few toys and a throw blanket on the floor. One adult orange tabby cat, large and chunky, crouches low with its tail twitching, then pounces once at a single small bright red dot on the wooden floor. The air between the white device on the shelf and the floor is clear and empty. Static camera. Calm, natural motion. Quiet room tone only.

**Shot B: Handheld setup (3–4 s)**
> Handheld vertical phone video, slightly off-center framing with a small natural framing correction, warm uneven indoor lamp light in the evening. A woman's hand presses the button on a plain matte white cylindrical device with two small black horns, sitting on a cluttered bookshelf. Ambient room sound only.

**Shot C: Floor-level pounce (2–3 s)**
> Handheld phone footage from floor level in a lived-in apartment, slight camera shake, natural motion blur. The same adult orange tabby cat crouches, wiggles its hips and pounces once at a single small bright red dot on the rug. The dot is tiny and slightly soft at the edges. Calm, natural motion.

**Shot D: The payoff (3 s)**
> Handheld phone video, dim warm lamp light at night. The same adult orange tabby cat lies flat on its side on the rug, breathing slowly, eyes half closed, completely relaxed. Slight handheld drift. Quiet room tone.

Generate 3–4 takes of each and keep the best. Reject any take with a visible beam, a cat that changes size, text on the device, or melting fur.

---

## The safest route: a hybrid

Use AI for the shots without the cat (her at work, the front door, the phone screen). Film the cat and the laser for real on your phone. That's 5 minutes in any apartment, and the dot will look right automatically. This also answers the comments the research found ("anyone have a video of a cat engaging that isn't AI?", 50 likes; "I just don't trust any of today's ads", 200 likes).

---

## Post-processing recipe (I can run this on any clip you send)

1. Constant 30fps (drops interpolated duplicate frames).
2. Light grain at a strength you can't consciously see. Sources say: if you notice the grain, reduce it.
3. Slight desaturation and contrast drop for a phone-camera look.
4. Optional: a pet-cam overlay (timestamp, REC dot, soft fisheye) for Shot A.
5. Export H.264, 1080×1920, about 10–15 Mbps, AAC audio, faststart.
6. Upload with TikTok "Upload HD" and Instagram "highest quality" turned on. Send files to your phone via AirDrop or Drive, never through iMessage or WhatsApp video.

---

### Sources
- r/Seedance_AI, ["The realistic AI UGC look is mostly in the prompt"](https://www.reddit.com/r/Seedance_AI/comments/1w5v1p6/) (negations a coin toss; stitched takes drift; one action per beat)
- [Runway: tips for realistic AI videos](https://runwayml.com/resources/tips-make-realistic-ai-videos) · [XBRUSH: why AI output looks fake](https://xbrush.ai/en/blog/ai-realism-condition-design) · [videoai.me: iPhone look](https://videoai.me/blog/how-to-make-ai-videos-that-look-filmed-on-iphone) · [invideo: grain and blur](https://invideo.io/faq/does-adding-film-grain-and-blur-to-ai-generated-video/)
- [aitoolsguidebook: product commercial](https://aitoolsguidebook.com/en/articles/ai-product-commercial-video/) · [nereo: product consistency](https://www.nereo.io/blog/how-to-keep-products-consistent-in-ai-videos) · [wireflow: AI commercials](https://www.wireflow.ai/blog/how-to-make-ai-commercials-and-ads-for-your-brand) · [mito: on-brand AI ads](https://mito.ai/blog/how-to-keep-ai-video-ads-on-brand/)
- [Atlas Cloud: AI UGC workflow](https://www.atlascloud.ai/blog/tips/how-to-make-ai-ugc-ads) · [Medium: UGC prompt](https://mateostarcevicfilipovic.medium.com/the-one-prompt-that-makes-ai-ugc-ads-stop-looking-plastic-copy-it-below-55b0a4fccdc3) · [nikhil.pro: Seedance/Veo UGC](https://nikhil.pro/ai-ugc-ads-seedance-veo-chatgpt/) · [Sprites: prompts tested on 6 models](https://www.sprites.ai/creative-arena/prompts)
- [Kapwing: AI models for realistic animals](https://www.kapwing.com/resources/best-ai-video-models-for-realistic-animals/) · [Hailuo: fur dynamics](https://hailuoai.video/knowledge/realistic-fur-dynamics-clumping-matting-ai-video) · [PCWorld: distorted AI video fixes](https://www.pcworld.com/article/3057497/why-your-ai-videos-look-distorted-and-5-fixes-that-actually-work.html)
- [Artlist: start and end frame](https://artlist.io/blog/ai-video-start-and-end-frame/) · [Seedance 2 image-to-video guide](https://seedance2pro.io/en/blog/seedance-2-image-to-video-guide) · [getimg: image-to-video product ad test](https://getimg.ai/blog/best-image-to-video-model-for-product-ads-test)
- [CapCut: preserving quality after compression](https://www.capcut.com/create/video-upload-quality-preserve-shorts-after-compression) · [Topaz community: upscaling for social](https://community.topazlabs.com/t/video-upscaling-settings-for-social-media/48264)
