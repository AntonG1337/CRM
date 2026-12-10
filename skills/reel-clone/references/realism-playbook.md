# AI video realism playbook

These rules come from public practitioner sources (r/Seedance_AI paid A/B tests, Runway, Kling and Seedance docs, creator guides) and from frame-by-frame analysis of real Higgsfield output.

## Generation (in order of impact)
1. **Image first, never text alone.** Animate an approved still (image-to-video or video-to-video). Text-only gives you a different subject and product in every clip.
2. **Realism lives in the start frame.** A studio-lit start frame can't be prompted into "phone footage". Build the frame in real conditions: a lived-in room, uneven practical light, off-center framing.
3. **Positive phrasing only.** Negations ("no beam", "NEVER illustration") lose to plain positive descriptions.
4. **One action per 3–5s beat.** Complex or fast motion is where fur, hands and edges melt. Build the gag in the edit.
5. **Over ~15s, use one continuous take or a hard cut.** Stitched prompts drift (the room, light and props change).
6. **No text or logos in generation.** Models misspell them ("elmudo"). Add them as an overlay in post.
7. **The camera moves like a phone in a hand:** slight shake, small framing corrections, off-center. A perfect glide is the #1 tell.
8. **Light physics:** lasers show only a dot, never a beam in lit air. Lamps don't throw visible rays. Reflections stay soft.

## Takes
Make 3–4 takes per shot. Reject a take for a subject that changes size, a visible beam or rays, garbled text, melting fur or hands, or a shape-shifting product.

## Post (`scripts/realism_finish.py` does 1–4)
1. **Cadence:** keep only the real, evenly timed frames at 24fps. AI padding to 30 or 60 causes a hitch you see as lag. Never interpolate.
2. **Detail:** `hqdn3d=1:1:2:2,cas=0.7`. Sharpen lightly, no halos, no added grain.
3. **Colour:** bt709-tagged yuv420p, so iPhones don't shift the gamma.
4. **Audio:** compressor + loudnorm to −14 LUFS, TP −1.5.
5. **Export:** H.264 High, 1080×1920, about 12–17 Mbps, faststart.

## Delivery (where quality usually dies)
- Cloud app previews (Google Drive, Dropbox) stream a low-res transcode. Save the real file to the device before judging or uploading it.
- AirDrop or a cable is safe. iMessage, WhatsApp and Google Photos "Storage saver" recompress the file.
- Turn on TikTok "Upload HD" and Instagram "Upload at highest quality".

## Safest route when realism matters most
Film the hard physical parts for real on a phone (animals, lasers, liquids, hands using the product), and use AI for everything else.
