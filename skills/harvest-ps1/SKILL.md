---
name: harvest-ps1
description: Makes a 1999 PlayStation-1-era isometric cozy farm and village diorama reel (9:16), inspired by classic PS1 farming life-sims. Renders internally at chunky 360x640 with 3x nearest-neighbor upscaling, PS1 vertex snapping, 4x4 Bayer 15-bit color dithering, smooth PS1 Gouraud clay-chibi characters & rounded farm animals, layered dithered outdoor sky domes with drifting clouds & mountain horizons, 16-128px procedural pixel textures, floating black-void cutaway interiors, stepped iris/fade transitions, top-right parchment monospace clock/calendar HUD, floating pixel emotion bubbles, and a classic RPG dialogue box. Use when the user runs /harvest-ps1 or asks for a Harvest Moon Back to Nature style animation, 1999 PS1 farm diorama, nostalgic retro RPG village scene, or cozy isometric pixel-3D story.
---

# /harvest-ps1

```
┌──────────────────────┐
│ ☁ ☁   ⛰️   ┌────────┐│  layered dithered PS1 sky + distant hills (NEVER flat!)
│            │☀ 16 Wed││  top-right parchment monospace clock & calendar HUD
│            │AM  9:10││
│   🍅🍅  [♥]  🌱🌱    │  tilled 3x3 soil plots, pixel crops & rounded chickens
│  🪵   (◔‿◔)  🧙     │  soft Gouraud clay-chibi farmer + sprite, 10 fps stepped
│ ┌──────────────────┐ │
│ │ FARMER           │ │  classic beveled parchment RPG dialogue box
│ │ Another quiet... │ │  pixel typewriter text + blinking ▼ prompt
│ └──────────────────┘ │
└──────────────────────┘
```

## Signature Visual Identity (Strict 1999 PS1 Cozy Farm Rules)
What makes `/harvest-ps1` unmistakably nostalgic **1999 PS1 farming RPG**—and completely distinct from `/low-poly` (moody snow station), `/boxtale` (sharp cuboid voxels), and `/sims` (2004 glossy PC life-sim):

### 1. Authentic PS1 Hardware Pipeline
- Internal WebGL canvas renders at **`360×640`** (`antialias: false`) scaled 3× cleanly to `1080×1920` via `image-rendering: pixelated`.
- Every material passes through `ps1()` for subtle **PS1 vertex snapping** and **4×4 Bayer 15-bit color dithering (`31` levels per RGB channel)**.
- **Split Shading Rule:**
  - Use **`gouraud()`** (`flatShading: false` + `ps1()`) on ALL organic forms: characters, faces, clothing, horses, dogs, cows, chickens, boulders, and leafy trees—producing authentic 1999 PS1 smooth clay-chibi warmth with ZERO muddy dark flat-shaded face triangles.
  - Use **`lam()`** (`flatShading: true` + `ps1()`) on crisp timber architecture, floorboards, furniture cabinets, tiled roofs, stone walls, and soil/cobble terrain.

### 2. MANDATORY Outdoor Sky & Horizon Rule (NEVER Empty Flat Sky!)
- Whenever an outdoor shot uses a lower camera angle (`pitch < 34°`) or any portion of the sky is visible in frame, **NEVER leave `scene.background` as a flat solid color!**
- You MUST call **`makePS1Sky(mode)`** (`'day' | 'sunset' | 'rain' | 'night'`), which paints a full 360° nearest-neighbor dithered PS1 sky dome containing:
  1. Multi-band dithered sky gradient matching the time of day (`day`, `sunset`, `rain`, `night`).
  2. **Drifting layered pixel-art clouds** (`skyDome.skyTex.offset.x` animated gently on stepped frames).
  3. **Distant rolling mountain ridges & pastoral treeline silhouettes** sealing the horizon seam so the grass plane never drops off abruptly into empty void.
  4. **Celestial details** (glowing sunset sun disc with dithered halo, or twinkling pixel stars + glowing crescent moon at night).
- Only **indoor cutaway rooms** (`cabin`, `hut`, `tavern`, etc.) use pure `#000000` black void around the floating timber room diorama.

### 3. Rounded Clay-Chibi Character & Animal Rule (ZERO Minecraft/Roblox Cubes!)
- Characters and farm animals MUST feel like soft, plump 1999 PS1 low-poly clay miniatures—**NEVER sharp 90° box/voxel stacks**:
  - Characters (`makeFarmer`, `makeRichNPC`, `makeSprite`) use plump spherical barrel torsos (`sph()`), tapered cylindrical limbs (`cyl()`), rounded chunky boots, puffy mitten hands, and smooth Gouraud round heads (`flatShading: false`).
  - Animals (`makeHorseWithRider`, `makeDog`, `makeCow`, `makeChicken`, `makeRooster`) use rounded barrel bodies, tapered cylindrical legs, soft spherical muzzles/ears, and bright readable pixel eyes.
  - **Isometric Face Readability:** Tilt caps and hair crowns slightly backward (`rotation.x = -0.22`) and angle the pixel face plate upward (`rotation.x = -0.14`) so big dark oval eyes and rosy cheeks stay bright and readable even from 38°–42° elevation.

### 4. Living Motion & Secondary Animation Rule (10 fps Stepped Cadence)
- Characters MUST NEVER stand frozen or only bob stiffly up and down like chess pieces. Drive every visible character with the Style Kit's living motion helpers at `10 fps` stepped cadence (`onStep`):
  - **`animWalk(ch, ts, phase, speed)`**: 2-beat alternating leg swing, opposite arm swing, playful waddle tilt (`body.rotation.z`), and step bounce.
  - **`animIdle(ch, ts, phase)`**: gentle breathing sway, subtle head tilt, and relaxed arm motion.
  - **`animTalk(ch, ts, phase)`**: cheerful nodding head bob, gesturing arms, and rhythmic speaking bounce.
- Always layer **living environmental motion**: drifting sky clouds, wagging dog tails, trotting horse legs & bobbing neck, grazing cows, pecking chickens, hopping sprites, scrolling waterfalls, rising steam/petals, flickering hearth flames (`fireLight.intensity`), or slanted falling raindrops.

### 5. Grounded PS1 RPG Camera POV, Angle & Transition Rules
- **4 Calibrated Camera POV Tiers (`isoCam`)**:
  - **Classic Isometric (`pitch: 38°–40°, dist: 18–20`)**: Farm clearings, cobblestone town squares, cutaway interiors.
  - **Low-Angle Scenic / Follow (`pitch: 21°–26°, dist: 14–16.5`)**: Sunset horseback rides, starry night hot springs & waterfalls—MUST pair with `makePS1Sky()` and foreground framing props.
  - **High Bird's-Eye Festival (`pitch: 50°–55°, dist: 18–20`)**: Crowded village plazas, circular festival rings, and multi-NPC events.
  - **Intimate Interior Close-Up (`pitch: 25°–28°, dist: 13.5–15.6`)**: Cozy tavern bars, hearthside conversations, and expressive NPC storytelling.
- **Grounded Camera Discipline**: Use gentle, steady RPG tracking or slow azimuth drifts (`≤ 6°–8°` over 4.8s). Never whip-spin or tilt erratically. Always stage hero subjects, animals, and signs inside the vertical sweet spot between `#clockBox` (`top: 244..395px`) and `#dlgWrap` (`top: 1244px`).
- **Authentic PS1 Scene Transitions (`transition`)**: Every clip opens and closes cleanly with a stepped 12 fps **`iris`** (circular RPG wipe from/to `#000`) or **`fade`** (stepped black fade), controlled by `SPEC.transition` (`'iris' | 'fade' | 'none'`).

### 6. Tactile Painterly Terrain, Anti-Flat Props & Classic Parchment HUD
- **Terrain:** Use fine `64×64` mottled painterly grass (`T.grass`) and organic feathered grass-to-dirt clearings (`T.farmGround`)—avoid harsh oversized checkerboard tiles. Mix rounded deciduous leaf trees (`makeLeafTree`) with pine trees (`makePineTree`), boulders, stumps, and flower beds.
- **Anti-Flat Architecture & Furniture:** Every structure and furniture piece combines multi-material faces or layered sub-parts (`T.books` only on bookshelf front with `T.woodBox` sides/top; CRT TV scanlines + LED; cuckoo clock dial + red roof; elf kitchen tile backsplash + sink + upper cupboard; cottages with shutters + flower boxes).
- **Classic Parchment HUD:** Top-right cream-tan calendar/clock uses crisp **monospace numerals (`JetBrains Mono`)** matching real 1999 PS1 UI + custom `16×16` pixel-art weather badge (`drawWeatherBadge`—never system emoji), paired with floating pixel emotion bubbles (`♥`, `♪`, `!`) and bottom beveled RPG dialogue box.

## First use
This skill's folder is the "Base directory" Claude Code shows when it loads it.
```bash
SKILL_DIR="<base directory of this skill>"
KIT=$(python3 -c 'import os,sys;print(os.path.realpath(os.path.join(sys.argv[1],"..","..","kit")))' "$SKILL_DIR")
[ -s "$KIT/vendor/gsap.min.js" ] && [ -d "$KIT/node_modules/three" ] || bash "$KIT/setup.sh"
```
Needs ffmpeg and Node.

## Steps
1. **Setting, POV & Story.** Pick one of the 4 built-in presets (`farm`, `cabin`, `town`, `hut`) or author a custom scene using the `STYLE KIT`. Choose the matching POV tier, time-of-day sky (`makePS1Sky` if outdoor), transition (`iris` or `fade`), and write 1–3 nostalgic RPG dialogue lines (under ~42 characters each).
2. **Spec.** Write `<name>.harvest.json` (below).
3. **Preview Stills First.** Run `python3 "$SKILL_DIR/build.py" <spec.json> --snap 0.8,2.0,3.2,4.3`. Visually inspect every frame to verify: zero empty flat outdoor skies, soft Gouraud clay-chibi faces, clear props above `#dlgWrap` & below `#clockBox`, and authentic PS1 pixel dithering.
4. **Render Full Video.** Run `python3 "$SKILL_DIR/build.py" <spec.json>` for `<name>.mp4` and `<name>.sheet.jpg`.
5. **Hand over** the mp4 path.

## Spec
```json
{
  "preset": "farm",
  "date": "16 Wed",
  "time": "AM  9:10",
  "weather": "sun",
  "speaker": "Farmer",
  "lines": [
    "Another quiet morning on the farm...",
    "The crops are ready to harvest!"
  ],
  "bubble": "heart",
  "transition": "iris",
  "step_fps": 10
}
```
- **`preset`**: `"farm"` (spring clearing with 3×3 tilled plots, ripe tomatoes, sprouts, blossoms, pecking chickens, helper sprite), `"cabin"` (black-void cutaway farmhouse with CRT TV, bookshelf, cuckoo clock, blue bed, diary, crates), `"town"` (cobblestone square with red postbox `〒`, barrels, Clinic sign, shuttered cottages, chatting villagers), or `"hut"` (black-void circular elf cottage with braided rug, green elf kitchen, 5 plaid beds, banquet table, 6 sprites).
- **`date`**, **`time`**, **`weather`**: Controls the top-right parchment monospace HUD and outdoor lighting/particles (`"sun"`, `"rain"`, or `"night"`).
- **`speaker`**, **`lines`**: Speaker tab and 1–3 short RPG dialogue beats with typewriter reveal.
- **`bubble`**: Floating pixel emotion icon (`"heart"`, `"note"`, `"bang"`, or `"none"`).
- **`transition`**: Stepped 12 fps PS1 entry/exit transition (`"iris"`, `"fade"`, or `"none"`).
- **`step_fps`**: Stepped animation cadence (`10` default).
- **`template`** (optional): Custom scene HTML next to the spec. **`hold`** (optional): Extra hold seconds. **`out`** (optional): Output path.

## Style Kit API (for custom scenes)
Copy `template.html` next to your spec and set `"template": "my-scene.html"`. Keep everything above `// #  PRESET SCENES`:
- **PS1 Rendering & Sky Core**: `ps1(mat)`, `gouraud(opts)` (soft clay-chibi & animals), `lam(opts)` (crisp architecture/terrain), `basic(opts)`, `pxTex(w, h, fn, rep, clampEdge)`, `makePS1Sky('day'|'sunset'|'rain'|'night')`, `updateTransition(t, dur, style)`, `isoCam({ target, az, pitch, dist })`, `sph(...)`, `cyl(...)`, `box(...)`, `blobShadow(r)`, `drawWeatherBadge(weather)`, `addWeatherParticles()`.
- **Living Motion Helpers**: `animWalk(ch, ts, phase, speed)`, `animIdle(ch, ts, phase)`, `animTalk(ch, ts, phase)`.
- **Pixel Textures**: `T.grass` (64×64 painterly), `T.farmGround`, `T.dirt`, `T.soil`, `T.plank`, `T.logWall`, `T.woodBox`, `T.cobble`, `T.plaster`, `T.roofTile`, `T.plaid(c1, c2)`, `T.tomato`, `T.sprout`, `T.flower`, `T.books`, `T.tvScreen`, `T.clockFace`, `T.kitchenFront`, `T.kitchenTile`, `T.rug`, `T.roundRug`.
- **Soft Rounded Characters & Animals**: `makeFarmer({ capCol, visorCol, shirtCol, overallCol, bandanaCol, hairCol, holding })`, `makeVillager(...)`, `makeRichNPC({ hairCol, topCol, bottomCol, skinCol, mood: 'calm'|'happy'|'cheer', hat: 'none'|'tophat'|'bandana'|'cap', hatCol, hairStyle: 'short'|'long'|'ponytail'|'braids', apron, mustache, glasses, prop: 'none'|'mug'|'lute' })`, `makeSprite(hatCol)`, `makeChicken()`, `makeRooster(colBody)`, `makeDog()`, `makeCow()`, `makeHorseWithRider()`.
- **Props**: `makePlot3x3(cropType, x0, z0)`, `makeLeafTree(x, z, crownCol)`, `makePineTree(x, z)`, `makeStump(x, z)`, `makeBoulder(x, z)`, `makeBookshelf(w, h, d)`, `makeElfKitchen()`, `makePostbox(x, z)`, `makeBarrel(x, z)`, `makePlaidBed(c1, c2)`, `makeEmotionBubble(kind)`.

## Copyright & Originality
- Inspired by classic 1999 PlayStation 1 farming life-sim games; 100% procedural Canvas 2D + Three.js primitives—never include copyrighted logos, trademarks, or ripped sprites.
