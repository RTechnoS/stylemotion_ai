---
name: boxtale
description: Makes a sharp-edged boxy 3D short-story animation reel (9:16) blending Roblox-like expressive storytelling with Minecraft-like crisp cuboid geometry, a default bright blue Minecraft sky with flat white rectangular box clouds, and pixel-block surface textures. Features a signature reflective tinted glass-grid floor concealing greyscale mirror-world twins, 12 expressive faces, 9 micro-box hairstyles, 10 contextual outfits, cinematic camera moves (top-down crane, walk-along dolly, slow emotional push-in, through-glass split, low-angle podium, vertical tilt reveal), crisp hard cuts, diegetic rolling-carpet wipes, glass condensation text VFX, and bold uppercase pixel captions with yellow keyword highlights. Use when the user runs /boxtale or asks for a boxy Roblox/Minecraft hybrid story animation, reflective glass-floor narrative, or Indonesian slice-of-life voxel reel.
---

# /boxtale

```
┌──────────────────────┐
│    [flat box clouds] │  overcast flat grey sky + layered box clouds
│    ⟐ Clock Tower ⟐   │  tangled catenary cables + hanging laundry
│   [KOPI]   [BENGKEL] │  stepped terracotta roofs + warm amber windows
│    ▣_▣     ▣_▣       │  sharp cuboid characters, micro-box hair
│   [YELLOW] WHITE.    │  uppercase pixel caption, yellow keyword pop
│ ▒▒| glass grid |▒▒   │  reflective dark glass + greyscale mirror-twins
└──────────────────────┘
```

## Signature Visual Identity (Stage 1 Lock)
What separates `/boxtale` from `/roblox` (rounded glossy plastic studs) and `/minecraft` (strict 16x16 grid blocks):
1. **Sharp-Edged Cuboid Geometry**: Clean 90-degree flat-shaded boxes with crisp straight silhouettes—no soft plastic bevels. Only cylindrical comfort props (such as a striped *guling* bolster pillow or lamp shade) use subtle low-poly facets.
2. **Reflective Glass-Grid Mirror Floor**: Dark tinted glass panes framed in crisp grid mullions. Underneath sits a **true mirror-world** layer combining flipped character reflections AND desaturated **greyscale mirror-twins** showing sad/trapped expressions.
3. **Subtle Pixel-Block Surface Textures**: Low-contrast procedural checkerboard/pixel-noise maps (`pixelTex`) applied to wallpaper, skies, brick, asphalt, shirts, and roll-up mats—giving gentle tactile craft without noisy photorealism.
4. **Warm-vs-Cool Storytelling Contrast**: Desaturated cool overcast grey exterior (`#9ea0a2`) with flat box clouds contrasted sharply against warm amber-gold interior bulbs, shop windows, and walnut wainscoting rooms.
5. **Bold Pixel Subtitles**: Uppercase `PixelifySans 700` white captions with **one highlighted keyword in warm yellow (`#ffd54a`)**, crisp solid black outline, centered in the lower-middle story band.

## First use
This skill's folder is the "Base directory" Claude Code shows when it loads it.
```bash
SKILL_DIR="<base directory of this skill>"
KIT=$(python3 -c 'import os,sys;print(os.path.realpath(os.path.join(sys.argv[1],"..","..","kit")))' "$SKILL_DIR")
[ -s "$KIT/vendor/gsap.min.js" ] && [ -d "$KIT/node_modules/three" ] || bash "$KIT/setup.sh"
```
Needs ffmpeg and Node.

## Steps
1. **Theme & Preset.** Choose `"street"` (Indonesian overcast ruko street & clock tower), `"bedroom"` (warm wainscoting room with bolster pillow, window skyline & roll-up mat), or `"station"` (dusk commuter platform with glowing skyline & train).
2. **Spec.** Write `<name>.boxtale.json` (see below). Keep caption lines punchy (1–3 words per line, uppercase) and pick the keyword index to highlight in yellow.
3. **Preview Stills First.** Run `python3 "$SKILL_DIR/build.py" <spec.json> --snap 0.7,2.0,3.2,4.3`. Visually inspect every POV for sharp cuboid alignment, clean mirror-grid reflections, clear captions, and unobstructed sightlines.
4. **Render Full Video.** Run `python3 "$SKILL_DIR/build.py" <spec.json>` for the mp4 and contact sheet.
5. **Hand over** the mp4 path.

## Spec
```json
{
  "preset": "street",
  "lines": [
    ["OUR SKY", "IS GREY,"],
    ["CHASING", "US."],
    ["ONE", "CITY."],
    ["EXCEPT", "MY HOME."]
  ],
  "highlights": [0, 1, 0, 1],
  "badge": "BOXTALE STAGE 1",
  "watermark": "",
  "accent": "#ffd54a",
  "mirror_world": true,
  "step_fps": 0
}
```
- **`preset`**: `"street"`, `"bedroom"`, or `"station"`.
- **`lines`**: 1 to 4 beat entries (each a list of 1–2 short uppercase lines).
- **`highlights`**: Which word/line index per beat renders in `accent` yellow (`-1` for none).
- **`mirror_world`**: Toggle the desaturated greyscale mirror-twin world visible below the glass grid.
- **`step_fps`**: Optional animation stepping (`0` smooth 30 fps default; will be tuned further in Stage 2 after analyzing reference video motion).
- **`template`** (optional): Custom scene HTML next to the spec. **`hold`** (optional): Extra hold seconds. **`out`** (optional): Output path.

## Mandatory Character & Environment Rules

### 1. Character Bible — Exact Proportions, 11 Expressions, 9 Hairstyles & 10 Contextual Outfits
Never build chunky/generic cube people. Follow these exact proportional and expressive standards:
- **Exact Sleek Cuboid Proportions**:
  - Head: `0.84 × 0.86 × 0.80` (flush onto torso collar, NO neck cylinder).
  - Torso: `0.92 × 1.04 × 0.44` (slim rectangular block; symmetrical flared trapezoidal skirt `CylinderGeometry(0.65, 0.86, 0.74, 4)` with `rotateY(Math.PI/4)` baked BEFORE scaling `[1, 1, 0.56]`).
  - Articulated 2-Bone Arms: slim `0.25 × 0.25` cross-section with real **shoulder (`armL/R`) + elbow (`elbowL/R`)** joints supporting expressive poses (`.poseAkimbo()` hands-on-hips, `.poseOutstretched()`, `.poseProneTease(t)`).
  - Articulated 2-Bone Legs: slim `0.29 × 0.29` upper + `0.27 × 0.27` shin with real **knee (`kneeL/R`)** joints and neat `0.29 × 0.14 × 0.36` flat shoes/flip-flops.
  - **Age & Height Scaling**: Kids stand at `scale: 0.78–0.84` in front of adults (`scale: 0.96–1.04`) so multi-character crowds read naturally.
- **11 Expressive 2D Face Decals (`faceTex`)** — Go far beyond plain smile/frown:
  - `'calm'` (neutral flat mouth + subtle eye glint), `'happy'` (`^ ^` closed arcs + rectangular pink blush), `'sad'` (slanted brows + downturned arc), `'cry'` (sad + glossy vertical translucent tear streak), `'shock'` (raised brows + small `o` mouth), `'grit'` (angry brows + clenched white teeth rectangle), `'elder'` (silver brows + forehead wrinkles + crow's feet + cheek laugh lines), `'tease_squint'` (`> <` laughing eyes + pink tongue sticking out), `'tease_goofy'` (wide white sclera eyes with off-center pupils + two square buck teeth), `'tease_smirk'` (side-eye white sclera + tongue out), `'sleep'` (peaceful closed arcs).
  - Modifiers: `lashes: true` (female upper-outer eyelash flick), `wrinkles: true` (forehead + crow's feet + silver brows), `tear: true`, `blush: true`, `mustache: true` (3D extruded black handlebar mustache).
- **9 Micro-Box Hairstyles (`hair`)** — Always offset cleanly above skull (`y = 0.44`, bangs at `z = 0.42`) to prevent z-fighting:
  - `'flat_crop'`, `'side_part'`, `'spiky'` (angled sawtooth spikes), `'long_bob'` (straight framing side/back slabs), `'pigtails'` (two angled diagonal cuboid pigtails with red hair-tie cubes + parted bangs), `'elder_bun'` (silver parted cap + back bun + bright red/gold flower hair clip), `'elder_flat'` (short silver crew cut), `'bald_sides'` (smooth bald scalp with thin side-hair strips), `'curls_bob'` (layered puffed curls).
- **10 Creative Contextual Outfits (`outfit`)**:
  - Everyday Indonesian: `'sd_boy'`, `'sd_girl'` (white shirt + red tie + red shorts or pleated skirt + white socks), `'kebaya_floral'` (pink blouse + white V-placket + 5-petal pixel flowers + brown skirt), `'mayor_suit'` (dark suit + red tie + crisp white cuffs + diagonal crimson ceremonial sash with text & gold rosette medal), `'stripe_blouse'`, `'button_shirt'`, `'sweater'`, `'hoodie'` (supports `mismatchedFlipFlops: true`).
  - Fantasy / Kingdom / Fiction: `'royal_noble'` (navy tunic + gold trim + emblem + crimson shoulder cape), `'knight'` (steel breastplate + shoulder pauldrons + crimson cross tabard).
- **Mirror-World Twin (`mirror: true`)**: Renders the exact same rig in desaturated greyscale (`#b7babf` / `#7a7d82` / `#5a5d62`) with sad/shocked expressions positioned cleanly below `makeGlassGrid()` or recessed `makeGlassHatch()` (at `y ≈ -2.9` so heads never clip through the glass plane).

### 2. Asset Detail & Tidiness Rules (Indonesian Everyday Density)
- **Strict Grid Alignment**: Every wall, pole, window pane, bedframe, curtain, and glass mullion aligns tightly along orthogonal X/Y/Z axes—no sloppy overlapping clutter.
- **Outdoor Street Essentials (`makeClockTower`, `makeRuko`, `makeCables`, `makeLaundryLine`, `makeShopSign`)**: Symmetrical avenue framed toward a tall clock tower with vertical ladder struts; sagging black catenary utility cables crisscrossing concrete poles with transformer boxes; hanging laundry lines; ruko shops with stepped terracotta roofs, AC outdoor units, glowing warm windows, bold fascia signs (`KOPI`, `BENGKEL`, `WARUNG`), and sidewalk railings.
- **Indoor Bedroom Essentials (`makeBedroomSet`)**: Lower walnut wainscoting + upper pixel-textured warm beige wallpaper, 4-pane window framing flat city silhouettes outside, blocky draped curtains on a wooden rod, crisp white bed with faceted pink-striped *guling* bolster, nightstand + warm bedside lamp, framed minimalist wall painting, dark double-door wardrobe, pinned sticky note, and optional roll-up pixel carpet.
- **Glass-Grid Floor (`makeGlassGrid`)**: Never leave a flat matte floor where a mirror belongs—use dark semi-transparent glass tiles bordered by crisp brown/steel grid mullions revealing reflections and the hidden world below.

### 3. Default Sky Rule (Minecraft-Style Daylight Sky) & Lighting
- **DEFAULT Sky (`sky: "day"` via `makeMinecraftSky(scene, "day")`)**: Unless the story explicitly calls for an overcast, dusk, or night mood, EVERY exterior scene MUST default to a **crisp Minecraft-inspired daylight sky**:
  - **Vivid sky-blue vertical gradient**: rich azure zenith (`#1b8bf5`) transitioning smoothly through clean mid-sky blue (`#4caaff`) to airy pale cyan-blue at the horizon (`#96d3ff`).
  - **Flat stepped rectangular white box clouds**: crisp, hard-edged orthogonal rectangular white slabs (`#ffffff` top/side with subtle cool `#dce8f5` underside) arranged in **overlapping 2-tier flat blocky clusters** drifting smoothly across a single high sky altitude (`y = 15–19`). NEVER use round fluffy spheres or soft blurred cloud sprites.
  - **Square pixel sun**: a crisp glowing square block (`BoxGeometry`, pale warm cream `#fff9d6`) sitting high above the horizon.
- **Mood Overrides**: `"overcast"` (muted flat grey sky `#8f9194 → #b2b4b6` + grey flat box clouds for melancholic scenes), `"dusk"` (amber-crimson volcanic/sunset sky), `"night"` (deep silhouette blue-black `#0b0e18` where streetlamps & shop windows carve out dramatic pools of light).
- **Warm-vs-Cool Storytelling Contrast**: Keep indoor rooms and shop windows glowing warm amber-cream (`#ffd38a`) with sharp directional shadows casting crisp silhouettes across walls and floors.

### 5. Stage 2 Cinematography — Camera Moves, Angles, Transitions & VFX (Learned from Reference Film)
Never leave a camera static or dead. Every shot uses purposeful framing and continuous subtle motion:
1. **8 Signature Camera Moves & Angles (`CAM` helpers)**:
   - **Top-Down Bird's-Eye Crane (`top_down`)**: Steep `75°–90°` downward framing over the symmetrical avenue, glass grid, or a single hero looking straight up; slow smooth vertical crane push.
   - **Low Walk-Along Tracking Dolly (`walk_dolly`)**: Camera glides smoothly backward at waist-to-knee height (`y = 1.4–2.1`) facing a walking hero down the central street vanishing point, showing the glass reflection in the lower third and sky/landmark in the upper third.
   - **Slow Emotional Push-In (`emotional_push`)**: Deliberate smooth 6–12% dolly-in + slight FOV tighten (`46° → 40°`) during confession, crying, anger, or plot-twist realizations.
   - **Through-Glass / Under-Glass Split (`glass_split`)**: Either a steep downward look past the hero's shoes into the trapped twin below, a 90° top-down split over chalk/fog drawings on glass, a **2-story vertical cutaway cross-section** (warm room above + greyscale room below), OR a dramatic upward POV from beneath the glass panes.
   - **Heroic Low-Angle Podium / Rooftop (`low_podium`)**: Low camera (`y ≈ 1.3`) tilted upward at a speaker with a megaphone (`makeMegaphone()`) or a hero shouting atop a tower against the blocky sky.
   - **Vertical Tilt Reveal (`tilt_reveal`)**: Smooth continuous pitch tilt sweeping from ground/shoes → up to the hero → up to the Minecraft sky & drifting box clouds.
   - **Reaction Close-Up Push (`reaction_push`)**: Tight shoulder-up framing with a gentle 5% push-in for punchlines (e.g., teacher in square black glasses `glasses: true` at blackboard, Walikota on megaphone).
   - **Prop Insert Cut (`prop_insert`)**: Tight angled close-up highlighting a pivotal story object (iron padlock, bedside lamp, rolled carpet corner, fog text).
2. **Transitions & Editing Rhythm**:
   - **Crisp Hard Cuts (`cut`)**: 95% of shot changes are instant hard cuts aligned to sentence beats (every **1.2 s – 2.8 s**). Never use cheesy 3D spins or muddy slow crossfades.
   - **Match-Axis Glass Flips**: Cut directly between looking down onto the glass and looking straight up from underneath the exact same tile/text.
   - **Diegetic Physical Wipes**: Use an unrolling pixel carpet (`makeRollingCarpet`) or lifted sky-panel edge sweeping directly across the frame as a physical scene wipe.
   - **Zero Dead Frames**: Even on reaction close-ups, keep a smooth 4–8% dolly or subtle drift alive throughout the shot.
3. **Signature VFX & Story Props**:
   - **Glass Breath Fog Text (`makeFogSpot(text)`)**: Soft translucent radial condensation oval on a glass pane displaying crisp pixel text (forward or mirrored from below!).
   - **Glass Chalk Drawing (`makeTicTacToe()`)**: Crisp white/yellow `X`/`O` grid drawn right onto the glass surface.
   - **Rolling Carpet Wipe (`makeRollingCarpet()`)**: Rotating pixel-textured carpet roll unfurling smoothly across the reflective glass grid.
   - **Double Waterfall Tears (`mood: 'cry_double'`)**: Twin vertical glossy cyan tear streams + wide open sobbing mouth.
   - **Character Props**: `glasses: true` (crisp square black eyeglasses), `makeMegaphone()` (cone + handle), `suspenders` elder outfit.

### 4. STRICT Anti-Empty & Anti-Flat Background Law (Mandatory 5-Layer World)
Never ship a `/boxtale` frame with bare flat walls, empty sky voids, lonely single-prop floors, or dead silhouettes. **Every single camera angle must visibly pass all 5 checks:**
1. **Layer 1 — Textured Sky + Layered Horizon Silhouettes**: Never leave a flat solid sky color. Combine a vertical sky gradient + layered flat translucent box clouds (`makeBoxClouds`) + stepped distant mountains, cliff spires, castle silhouettes, or city towers receding into atmospheric fog.
2. **Layer 2 — Ground Breakup & Depth Surface**: Never leave a single flat slab of floor. Break every ground plane with `makeGlassGrid()` mullions, zebra crossings, stone runner paths, recessed glowing magma cracks, wooden planks, rugs, or stepped curbs.
3. **Layer 3 — Flanking Architecture & Vertical Framing**: Frame left/right edges of vertical `9:16` shots with multi-part structures (`makeRuko`, `makeCastleGate`, `makeMarketStall`, `makeBoxTree`, ruined stone arches, utility poles, tall banners, or jagged rocks). Every building MUST have trim ledges, recessed/glowing windows, roof overhangs, and surface variation via `pixelTex()`.
4. **Layer 4 — Grounded Prop Clusters & Secondary Storytelling**: Group props in odd-numbered tactile clusters so worlds feel lived-in—wooden crates + barrels (`makeCrateStack`), flickering torch braziers (`makeTorchBrazier`), hanging bunting/laundry lines (`makeBuntingLine` / `makeLaundryLine`), sagging overhead cables (`makeCableSpan`), potted bushes, benches, or fallen rubble blocks.
5. **Layer 5 — Populated Cast & Continuous Motion**: Fill towns, castles, and crisis scenes with **6 to 12 diverse blocky villagers/guards/kids** (`makeBoxChar` with varied skin tones, heights, micro-box hairstyles, outfits, and moods—never identical clones!). Keep the air alive with moving background elements: drifting box clouds, bobbing mirror-twins, flickering fire cubes, flapping dragon wings, swaying bunting, rising embers, or strolling background pedestrians.

> **Pre-Render Audit Rule:** After running `--snap`, reject and rebuild any frame where: (a) more than 35% of the frame is blank untextured sky/wall/floor, (b) fewer than 2 background depth layers sit behind the hero, (c) lighting makes silhouettes muddy/illegible, or (d) any prop/pillar blocks the hero's face.

## Style Kit API (for custom scenes)
Copy `template.html` next to your spec and set `"template": "my-scene.html"`. Keep everything above `// #  PRESET SCENES`:
- **Core Textures**: `pixelTex(baseHex, variance, grid, seed)`, `stripeShirtTex(base, stripe, buttons, collar)`, `wallpaperTex(base)`, `clockFaceTex()`, `shopSignTex(text, bg, fg)`, `faceTex(mood, tear, blush)`.
- **Glass & Atmosphere**: `makeGlassGrid(w, d, tileSize, frameCol, glassAlpha)`, `makeBoxClouds(y, count, seed, color)`, `buildSky(top, bot)`.
- **Characters & Crowds**: `makeBoxChar({ outfit, skin, hair, shirt, stripe, bottom, mirror, mood, tear, mismatchedFlipFlops, bald, mustache, longHair, spiky, armor, cape, scale })` with `.setMood(m, tear)`, `.setWalk(phase)`, plus `makeCrowd(list)` for spawning lively multi-character towns.
- **Creatures (Fantasy & Fiction)**: `makeBoxDragon({ bodyCol, wingCol, bellyCol, hornCol })` with `.flap(t)` and `.fire(on)`; `makeBoxMonster({ bodyCol, coreCol })` with `.idle(t)`.
- **Street, Kingdom & Market Props**: `makeClockTower()`, `makeRuko(x, z, side, opts)`, `makeUtilityPole(x, z)`, `makeCableSpan(a, b, sag)`, `makeLaundryLine(x0, z0, x1, z1, y)`, `makeCastleGate()`, `makeBannerPole(x, z, col, trim)`, `makeTorchBrazier(x, z)`, `makeBoxTree(x, z, s, col)`, `makeMarketStall(x, z, rotY, c1, c2)`, `makeCrateStack(x, z)`, `makeBuntingLine(x0, z0, x1, z1, y)`, `makeRuinedArch(x, z, rotY)`.

## Stage 2 Roadmap
Once reference video footage is analyzed, Stage 2 will layer exact camera move templates (handheld drift, snap dolly, whip cuts, dramatic DOF rack focus), transition grammar, and audio/caption rhythm timing directly on top of this Stage 1 kit.
