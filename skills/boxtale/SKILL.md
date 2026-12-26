---
name: boxtale
description: Makes a stylized bevel or sharp-edged cuboid 3D animation reel or multi-part short-story series (9:16) blending expressive Roblox-like acting with crisp stylized voxel/bevel 3D studio geometry. Supports stylized_bevel (RoundedBoxGeometry) and strict_voxel profiles, genre-aware floors (marble cathedral, warm wood cabin, ancient ruins, village paths, or optional reflective glass-grid mirror-world), handSocketL/R zero-clipping prop anchoring, hero signature accessories (fluttering scarf, badge, hero_swept hair), 19 expressive faces with colored irises and seamless radial blush, drama/action pose library with resetPose(), upgraded Obsidian Dragon & Phoenix rigs with mouthAnchor and aimed aimConeBeam/deflectShield VFX, 9 sky/mood modes (day, overcast, dusk, night, storm, fire, sepia, interior, night_int), safe-zone lower-third captions (bottom 435px), diegetic watermark plaques, IG/TikTok SVG endcards, multi-part shared_modules, and stereo spatial audio with hybrid ElevenLabs overrides. Use when the user runs /boxtale or asks for a stylized blocky/bevel 3D story animation, multi-part fantasy/drama series, Indonesian slice-of-life reel, or mirror-world story.
---

# /boxtale (v3 — Short Reel & Multi-Part Series Engine)

```
┌──────────────────────┐
│  [Sky / StainedGlass]│  9 sky & interior moods (day, dusk, storm, fire, sepia, interior...)
│  [Columns / Lanterns]│  stylized_bevel (RoundedBox) + faceted marble, crystals & trees
│   🐉  ──🔥──▶  🛡️    │  Obsidian Dragon / Phoenix mouthAnchor -> aimed beam -> shield
│       (◕‿◕) 🧣        │  hero_swept hair, fluttering scarf, handSocketL/R, 19 expressions
│   [HIGHLIGHT] LINE.  │  safe-zone lower-third pixel subtitle (bottom: 435px, 62px)
│   [Floor / Plaque]   │  marble / wood / ruins / village (or optional mirror glass grid)
└──────────────────────┘
```

## Signature Visual Identity (v3 Production Lock)
Built from lessons learned across both short 4.8s urban reels AND long-form 6-minute multi-part fantasy/drama trilogies:

1. **Dual Geometry Profile (`style_profile`)**:
   - **`"stylized_bevel"` (Default for drama, fantasy, village & storytelling):** Uses Three.js `RoundedBoxGeometry` (`rBox()`) with subtle studio bevels (`0.04–0.12`) paired with faceted `CylinderGeometry`, `OctahedronGeometry`, and `DodecahedronGeometry` for marble columns, crystals, organic trees, torches, and creature anatomy—preserving the unmistakable Boxtale silhouette while elevating finish to 3D studio quality.
   - **`"strict_voxel"`:** Classic sharp 90-degree `BoxGeometry` edges for pure Minecraft × Roblox urban reels.
2. **Genre-Aware Floors (Optional `mirror_world`)**:
   - **NEVER force a reflective glass floor or trapped greyscale mirror-twin into fantasy, kingdom, historical, or village/family stories**—it breaks narrative logic and confuses viewers.
   - `mirror_world` defaults to **`true`** ONLY for urban psychological presets (`cinema`, `street`, `tease`, `showcase`) and **`false`** for all other presets (`cathedral`, `village`, `ruins`, `kingdom`, `dragon`, `bedroom`, `station`, `market`). Override explicitly with `"mirror_world": true | false`.
   - Use genre-matched built-in floor kits: `makeMarbleFloor()` (cathedral marble + gold inlay + crimson carpet), `makeWoodFloor()` (warm cabin planks + woven rug), `makeAncientStoneFloor()` (mossy stone + glowing rune circle), `makeVillageGround()` (grass + village path), or `makeGlassGrid()` / `makeGlassHatch()`.
3. **Safe-Zone Lower-Third Subtitles, Multi-Emotion Highlights & Endcards**:
   - Default `#caption` sits cleanly at **`bottom: 435px` (`62px` font)**—never overlapping character faces or center action, while staying safely above Instagram Reels / TikTok bottom buttons (`SAFE_BOTTOM = 1500px`). Configurable via `"caption_position": "lower" | "mid" | "upper"`.
   - Multi-emotion highlight palette via `"caption_style"` (accepts a single string OR per-beat array, e.g. `["gold", "fire", "purple", "red"]`): `"gold"` (`#ffd54a`), `"purple"` (`#c77dff`), `"fire"` (`#ff7b29`), `"red"` (`#ff4757`).
   - Place creator handles organically in-world via `makeWatermarkPlaque("@handle")` (on rugs, wooden beams, plaques) and close episodes with `"endcard"` featuring official Instagram & TikTok SVG badges.

## First use
This skill's folder is the "Base directory" loaded by the agent.
```bash
SKILL_DIR="<base directory of this skill>"
KIT=$(python3 -c 'import os,sys;print(os.path.realpath(os.path.join(sys.argv[1],"..","..","kit")))' "$SKILL_DIR")
[ -s "$KIT/vendor/gsap.min.js" ] && [ -d "$KIT/node_modules/three" ] || bash "$KIT/setup.sh"
```
Needs ffmpeg and Node.

## Steps
1. **Plan Format & Scope.** Decide whether this is a short reel (`4.8s`) or a long-form / multi-part episode (`30s–130s`, using `"duration"`, `"template"`, and `"shared_modules"`). Pick `"style_profile"`, `"sky"`, and `"mirror_world"` to match the genre.
2. **Spec.** Write `<name>.boxtale.json` (schema below).
3. **Pre-Render Visual Audit (`--snap`).**
   - For short reels (`≤ 10s`): run `python3 "$SKILL_DIR/build.py" <spec.json> --snap 0.7,2.0,3.2,4.3`.
   - **Mandatory Long-Form Pre-Render Audit (`> 30s`):** Run `--snap` across **12–16 timestamps** spanning every scene change and climax beat, stitch them into a single audit grid, and inspect for: (a) pillar/torch/wing camera occlusion, (b) dark-on-dark silhouette legibility, (c) wide-shot ratio, (d) zero prop clipping in hands, and (e) safe-zone subtitle clearance.
4. **Fast Motion & Audio Draft (`--draft`).** Run `python3 "$SKILL_DIR/build.py" <spec.json> --draft` for a fast 12 fps preview MP4 with full mixed audio for ear-audit before final render.
5. **Render Full Video.** Run `python3 "$SKILL_DIR/build.py" <spec.json>` for the 1080×1920 @ 30 fps `.mp4` and `.sheet.jpg`.
6. **Hand over** the mp4 path.

## Spec
```json
{
  "preset": "cathedral",
  "style_profile": "stylized_bevel",
  "sky": "interior",
  "duration": 4.8,
  "lines": [
    ["THEY LAUGHED", "AT MY SPIRIT."],
    ["UNTIL THE HALL", "SHATTERED!"],
    ["BEHOLD", "THE OBSIDIAN!"],
    ["NO ONE LAUGHS", "TONIGHT."]
  ],
  "highlights": [1, 1, 1, 0],
  "caption_position": "lower",
  "caption_style": "purple",
  "badge": "",
  "diegetic_watermark": "@yourhandle",
  "endcard": {
    "tag": "PART 2 BESOK",
    "hook": "SIAPA ROH SEBENARNYA?",
    "ig": "@yourhandle",
    "tiktok": "@yourhandle",
    "start": 3.85
  },
  "mirror_world": false,
  "audio_engine": "spatial",
  "reverb": "cathedral",
  "sfx": "auto",
  "ambient": "hearth",
  "silence_windows": [[2.2, 2.45]],
  "shared_modules": []
}
```
- **`preset`**: `"cathedral"`, `"village"`, `"ruins"`, `"cinema"`, `"street"`, `"kingdom"`, `"dragon"`, `"showcase"`, `"tease"`, `"bedroom"`, `"station"`, `"market"`.
- **`style_profile`**: `"stylized_bevel"` (default) or `"strict_voxel"`.
- **`sky`**: `"day"`, `"overcast"`, `"dusk"`, `"night"`, `"storm"`, `"fire"`, `"sepia"` (auto-enables warm vintage flashback wash), `"interior"`, `"night_int"`, or `"custom"`.
- **`mirror_world`**: Omit (`null`) for genre-smart defaults, or set explicitly (`true`/`false`).
- **`duration`**, **`hold`**: Episode length in seconds.
- **`shared_modules`**: Array of JS paths (e.g., `["../shared-cast.js", "../shared-worlds.js"]`) automatically linked by `kit/anim.py` into `./shared/<filename>` so Part 1, Part 2, and Part 3 share ONE identical Character & World Bible with 100% visual consistency.
- **Spatial Audio & Hybrid Override (via `kit/spatial_audio.py`)**: Set `"audio_engine": "spatial"` (or any of `"reverb": "cathedral"|"wood_cabin"|"ruins"|"outdoor"|"none"`, `"audio_dir": "audio"`, `"silence_windows": [[t0, t1]]`, `"whisper_echo_windows": [[t0, t1]]`, `"felt_piano_windows": [[t0, t1]]`, `"voice": "vo.wav"`, `"sync_audio": true`). Any matching `<kind>.wav|.mp3|.ogg` placed inside `audio_dir` (e.g., custom ElevenLabs SFX) automatically overrides the procedural DSP slot!

---

## Mandatory Production Rules (v3)

### 1. Character Bible — Hero Readability, Zero-Clipping Hand Sockets, 19 Faces & Drama Poses
- **Mandatory `handSocketL` & `handSocketR`:** NEVER parent a held prop (crystal, staff, ring, lantern, megaphone) to `root`, `bodyGrp`, or bare `armR`. ALWAYS attach held items directly to `ch.handSocketL` or `ch.handSocketR` (child of `elbowL`/`elbowR`) so props follow shoulder & elbow rotations with **zero floating and zero arm-clipping**.
- **Hero Readability in Crowds:** Protagonists MUST stand out immediately from background extras—combine `hair: 'hero_swept'`, an animated wind scarf (`scarfCol` + `ch.flutterScarf(t)`), optional diagonal `sashCol`, toggleable glowing chest crest (`badgeCol` → `ch.badgeMesh`), and vibrant colored irises (`irisCol`).
- **19 Expressive 2D Face Decals (`faceTex`)**:
  - Original 12: `'calm'`, `'happy'`, `'sad'`, `'cry'`, `'cry_double'`, `'shock'`, `'grit'`, `'elder'`, `'tease_squint'`, `'tease_goofy'`, `'tease_smirk'`, `'sleep'`.
  - New Drama/Action 7: `'shout'`, `'panic'`, `'warm_smile'`, `'happy_tear'`, `'peaceful'`, `'shut_tight'`, `'sweat'`.
  - Modifiers: `irisCol` (colored iris + white sclera + dual glints), `blush: true` & `flushed: true` (soft radial gradients—zero hard cube seams!), `lashes`, `wrinkles`, `tear`, `sweat`, `mustache`, `glasses`.
- **Mandatory `resetPose(t)` & Pose Library:** ALWAYS call `ch.resetPose(t)` at the start of every frame/beat before setting a pose so HyperFrames seeking/scrubbing NEVER leaves stale limb rotations stuck from an earlier beat. Built-in poses: `setWalk(phase)`, `poseAkimbo()`, `poseOutstretched()`, `poseKneelApologize()`, `poseBowRespect()`, `poseShieldFace()`, `poseReachHand('R'|'L')`, `poseStaffSlam(k)`, `poseProneTease(t)`.

### 2. Fantasy Creatures, Aimed Beams & Anti-Dark-on-Dark Lighting Law
- **Articulated Fantasy Rigs:** Use upgraded `makeBoxDragon()` (articulated `jaw`, layered bone + translucent membrane wings, sweeping tail, `mouthAnchor`, `.setFlight(t)`, `.setKneel(t)`, `.sweepWing(t)`) and `makePhoenix()` (feathered wings, glowing core, tail plumes, `mouthAnchor`, `.soar(t)`).
- **Precision Aimed Beams (`makeConeBeamSystem`):** ALWAYS fire breath/magic beams from `creature.mouthAnchor` using `beam.aimConeBeam(mouthAnchor, targetVec3, progress, t, showShield)`. It computes exact world-space origin/direction and maps narrow `rBottom` to the mouth and wide `rTop` to the target—permanently preventing inverted cones or missed targets—while spawning `impactSplash` and `deflectShield` right at `targetVec3`.
- **STRICT Anti-Dark-on-Dark Entity Law:**
  - NEVER paint a major dark dragon, creature, or villain pure `#000000` inside a dark hall.
  - ALWAYS use textured obsidian/indigo tones (e.g., `#27193c`), glowing emissive veins (`veinCol`), and a dedicated rim/key light (`dragonKeyLight`) attached to the creature so its silhouette stays razor-sharp against dark backgrounds.
  - NEVER cover a creature's face or body with opaque random smoke/swirl particles that hide its design.

### 3. Cinematography — 70%+ Wide-Shot Law, Multi-Angle Climax & Occlusion Guard
- **70% Wide / Medium-Wide Framing Law:** Keep at least **70% of an episode in Wide, Establishing, or Medium-Wide shots (`FOV 52°–64°`)** so grand architecture (cathedral halls, cozy cabins, ruined temples) and crowd reactions stay visible. Limit tight close-ups to **1–2 seconds max** for pivotal prop inserts (ring, cracked crystal, letter).
- **Multi-Angle Climax Cuts:** Never hold one static camera across a major battle or reveal—cut cleanly across 2–3 contrasting angles (low heroic shot, reverse diagonal over-shoulder, panoramic titan-vs-titan).
- **Safe Camera Corridor & Occlusion Guard:** Inside pillared interiors (like `makeCathedralHall`), clamp camera X strictly inside `[-HALL_CAM_MAX_X, +HALL_CAM_MAX_X]` (`±5.4`) so wide lenses never park behind marble columns, shields, torches, or dragon wings. Tag heavy structural columns/walls with `mesh.userData.occluder = true` so `kit/preflight.mjs` automatically warns if `window.__checkCameraOcclusion()` detects a blocked sightline.

### 4. Spatial Cinema Audio & Series Production Rules
- **Narrator-First Spatial Audio (Avoid Loud Full-Orchestra Music):** For voiceover storytelling, prefer `audio_engine: "spatial"` with room reverb (`cathedral` / `wood_cabin` / `ruins`), subtle ambient beds, crisp foley SFX, **Dead Silence Drops (`silence_windows`)** before dramatic twists, ultra-delicate **`felt_piano_windows`** only during emotional beats, and **`whisper_echo_windows`** for whispered lines. Place custom ElevenLabs SFX files inside `audio_dir` to override any procedural slot seamlessly.
- **Multi-Part Series Consistency (`shared_modules`):** Keep character builders and world builders in shared JS modules (`shared-cast.js`, `shared-worlds.js`) listed under `"shared_modules"` in every part's JSON spec so revisions propagate identically to Part 1, Part 2, and Part 3.
- **Companion Series Poster / Cover Rule (9:16):** When producing thumbnails/covers across Part 1–N, maintain a uniform layout: top pill episode badge (`PART 1`, `PART 2`, `PART 3`), consistent 3D title typography in the upper-lower safe band, controlled studio key + rim lighting, and clean uncluttered framing around the hero and creature.

## Style Kit API (for custom scenes & `shared_modules`)
Copy `template.html` next to your spec and set `"template": "my-scene.html"`. Keep everything above `// #  PRESET SCENES`:
- **Geometry & Textures**: `rBox(w, h, d, mat, x, y, z, radius)`, `boxMesh(...)`, `boxMat(col, opts)`, `pixelTex(...)`, `marbleTex(...)`, `woodPlankTex(...)`, `ancientStoneTex(...)`, `stainedGlassTex(...)`, `pavementTex(...)`, `faceTex(mood, opts)`.
- **Skies & Floors**: `makeMinecraftSky(scene, mode)`, `makeMarbleFloor()`, `makeWoodFloor()`, `makeAncientStoneFloor()`, `makeVillageGround()`, `makeGlassGrid()`, `makeGlassHatch()`, `makeWatermarkPlaque(handle)`.
- **World Kits**: `makeCathedralHall(scene)` (`HALL_CAM_MAX_X = 5.4`, marble columns, upper balconies, stained glass, chandelier), `makeVillageCabin(scene)` (sunbeam + golden dust motes + exterior twilight hills + fireplace + `.tick(t)`), `makeVillageWell(x, z)`, `makeAncientRuins(scene)` (crumbled columns + rune ring + eclipsed moon + drifting ash + `.tick(t)`), plus `makeClockTower()`, `makeRuko()`, `makeCastleGate()`, `makeMarketStall()`, `makeTorchBrazier()`, `makeBoxTree()`, `makeBannerPole()`, `makeBuntingLine()`.
- **Characters & Poses**: `makeBoxChar({ outfit, skin, hair, hairCol, irisCol, scarfCol, sashCol, badgeCol, mood, tear, blush, flushed, sweat, lashes, wrinkles, mustache, glasses, mirror, scale })` returning `{ root, bodyGrp, head, armL, elbowL, handSocketL, armR, elbowR, handSocketR, legL, kneeL, legR, kneeR, badgeMesh, resetPose, flutterScarf, setMood, setWalk, poseAkimbo, poseOutstretched, poseKneelApologize, poseBowRespect, poseShieldFace, poseReachHand, poseStaffSlam, poseProneTease }`, plus `makeCrowd(list)`.
- **Creatures & Precision VFX**: `makeBoxDragon(...)` (`mouthAnchor`, `jaw`, `dragonKeyLight`, `setFlight`, `setKneel`, `sweepWing`), `makePhoenix(...)` (`mouthAnchor`, `soar`), `makeBoxMonster(...)`, `makeConeBeamSystem(...)` (`.aimConeBeam(originAnchor, targetVec3, progress, t, showShield)`), `makeFacetedCrystal(...)` (`.pulse`, `.shatter`), `makeEclipseWave(...)` (`.expand`), `makeFogSpot(text)`, `makeRollingCarpet()`, `makeMegaphone()`.
