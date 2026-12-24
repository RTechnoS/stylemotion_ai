---
name: toon-ink
description: Makes a stylized Toon-Ink Cel 3D short-story animation reel (9:16) with its own unmistakable illustrated identity: 3-band colored cel shading, inverted-hull plum-black ink outlines (#281726), 12 fps stepped (on-twos) character motion, warm multiply paper grain, readable high-fill lighting, and rich 4-layer living backgrounds. Supports traditional kingdoms, misty rural villages, and modern/sci-fi cities. Use when the user runs /toon-ink or asks for an inked 3D cartoon story, cel-shaded chibi animation, stylized fairytale kingdom, village journey, or neon sci-fi city short.
---

# /toon-ink

```
┌──────────────────────┐
│  [TOON-INK STORY]    │  clean pill tag inside top safe area
│  ⛰   ☁   🌕   ⛰     │  Layer 1: gradient sky + moon/sun + horizon ring
│   ▟▙  ▟██▙  ▟▙       │  Layer 2: inked architecture, stalls, or skyline
│  🌳 🏮  • •  🏮 🌿   │  Layer 3: ribbed lampions, bushes, villagers/NPCs
│   (◉)   (◉)   (•‿•)  │  ink-outlined chibi heroes, 12 fps on-twos motion
│  Above the clouds... │  thick plum-outlined bold caption (safe area)
└──────────────────────┘
```

## Signature Visual Identity (NEVER drop these)
What makes `/toon-ink` immediately recognizable in half a second—across **traditional**, **village**, and **modern/sci-fi** stories—is its locked visual grammar:
1. **3-Band Colored Cel Ramp (`MeshToonMaterial`)**: Shadows shift toward cool plum (`#73658a`), midtones stay rich (`#d4c8d8`), lit planes stay clean (`#ffffff`). Never fall back to plain default Lambert/PBR shading that looks like raw generic 3D.
2. **Inverted-Hull Ink Outlines (`#281726`)**: Every solid character, prop, building, and floating object gets a crisp plum-black back-face hull outline (`mesh()` applies this automatically). Never use harsh pure `#000000` outlines.
3. **Stepped Cel Motion (`onTwos(t, 12)`)**: Character hops, arm waves, lantern sways, and face swaps animate at **12 fps** (`step_fps: 12`) with subtle squash-and-stretch (`squash(t)`), while camera tracks remain smooth and cinematic.
4. **Warm Paper Grain & Soft Vignette**: A subtle multiply paper-grain canvas overlay and gentle plum radial vignette sit over the WebGL render (always **under** `#hud`, never blurring text or badges).
5. **Bold Comic Captions**: `Montserrat 800` white text with thick `#281726` stroke (`paint-order: stroke fill`), positioned at `y = 1365` safely inside Instagram's `220..1500` frame.

## First use
This skill's folder is the "Base directory" Claude Code shows when it loads it.
```bash
SKILL_DIR="<base directory of this skill>"
KIT=$(python3 -c 'import os,sys;print(os.path.realpath(os.path.join(sys.argv[1],"..","..","kit")))' "$SKILL_DIR")
[ -s "$KIT/vendor/gsap.min.js" ] && [ -d "$KIT/node_modules/three" ] || bash "$KIT/setup.sh"
```
Needs ffmpeg and Node.

## Steps
1. **Story & Setting.** Choose the right preset (`kingdom`, `village`, or `city`) or build a custom scene from the `STYLE KIT`. Draft 1 to 4 crisp captions in English (or the user's requested story language), under ~24 characters each.
2. **Spec.** Write `<name>.toon.json` (see below).
3. **Verify Stills First.** Run `python3 "$SKILL_DIR/build.py" <spec.json> --snap 0.7,2.0,3.2,4.3`. Visually inspect **every** panel for:
   - Crisp `#281726` ink outlines and readable 3-band cel color separation.
   - Zero bare primitives (no naked white sphere lanterns, plain lollipop trees, or unadorned boxes).
   - Zero camera occlusion (no bamboo stalk, sail, wall, or sign blocking the lens or overlapping `#badge`).
   - Captions sitting cleanly inside the red Instagram safe frame (`x: 100..980`, `y: 220..1500`).
4. **Render Full Video.** Run `python3 "$SKILL_DIR/build.py" <spec.json>` to generate `<name>.mp4` and `<name>.sheet.jpg`.
5. **Hand over** the mp4 path and summarize what is shown in each beat.

## Spec
```json
{
  "preset": "kingdom",
  "lines": ["Above the clouds...", "stands a hidden kingdom", "full of old legends", "Keep exploring"],
  "badge": "TOON-INK STORY",
  "mood": "golden",
  "hero_cloth": "#2a4d69",
  "partner_cloth": "#d45d5d",
  "accent": "#f2c14e",
  "title_color": "#fff8ec",
  "step_fps": 12
}
```
- **`preset`**: `"kingdom"` (Nusantara festival gate, Joglo pavilion, scalloped stalls, ribbed lampions, umbul-umbul), `"village"` (misty bamboo river, arched wooden bridge, glowing saung, golden snail), or `"city"` (twilight skyscrapers, elevated monorail, neon signs, curved LED street lamps, vending machines, hovering drone buddy).
- **`lines`**: 1 to 4 short captions synced to the 4 camera beats (`0.0s`, `1.35s`, `2.65s`, `3.75s`).
- **`badge`**: Short uppercase label pill in the top safe zone (max 24 chars).
- **`mood`**: `"golden"` (warm afternoon), `"morning"` (bright cool sky), or `"dusk"` (readable twilight indigo/peach).
- **`hero_cloth`**, **`partner_cloth`**, **`accent`**, **`title_color`**: Hex colours (`#rrggbb`).
- **`step_fps`**: Animation stepping rate for characters/props (`12` default for authentic on-twos cel feel; `0` disables stepping).
- **`template`** (optional): Path to a custom scene HTML next to the spec.
- **`hold`** (optional): Extra seconds held on the last frame. **`out`** (optional): Custom output path.

## Mandatory Scene Quality Rules

### Rule 1 — Detailed Asset Grammar (Anti-Flat, Anti-Bare-Primitive)
Frequently featured props must ALWAYS have recognizable multi-part silhouettes and trim details:
- **Lanterns (`makeLampion` / `makeLanternString`)**: NEVER use bare white spheres. Every paper lampion must include a warm amber/coral ribbed body, dark top & bottom wooden caps, gold rim rings, hanging string on a curved catenary rope, and a bottom red-gold tassel.
- **Market Stalls (`makeStall`)**: Must include timber posts, front counter panel, striped pitched roof with **scalloped valance edge**, rimmed jars/baskets, wooden stools, and corner hanging lampions.
- **Bamboo & Trees (`makeBambooClump`, `makeBanyan`, `makeKamboja`)**: Multi-stem bamboo with visible node rings and layered leaf puffs; banyan trees with hanging aerial roots and multi-sphere matte canopies. NEVER use a single stick topped with one sphere.
- **Urban Buildings & Tech Props (`makeBuilding`, `makeNeonSign`, `makeStreetLamp`, `makeVendingMachine`, `makeDroneBuddy`)**: Buildings need lit multi-color window grids, roof trims, rooftop units, and beacon antennas. Neon signs need framed metal housings. Vending machines need illuminated product grids and dispenser slots.
- **Hero Accessories**: Chibi characters wear distinctive headgear (`blangkon` batik cap + red knot, golden `siger` crown + cempaka flower, glowing headphones, or translucent visor) and hold grounded, non-floating props anchored directly at the hand pivot.

### Rule 2 — 4-Layer Living Background Rule (Anti-Empty-World)
Never leave a frame with an empty flat floor or blank horizon. Every scene MUST populate all four depth layers:
1. **Layer 1 — Sky & Distant Horizon**: Smooth gradient sky (`buildSky`) + focal celestial motif (sun, moon, or ringed planet) + `makeMountainRing()` or distant skyscraper skyline.
2. **Layer 2 — Secondary Architecture & Side Framing**: Flanking walls, arches, stalls, bridges, pavilions, elevated tracks, or tall `makeUmbul()` banners that frame the vertical 9:16 composition.
3. **Layer 3 — Ground Breakup & Ambient Life**: Stone runner paths, crosswalk stripes, flower-dotted `makeBush()` clusters, benches, vending machines, river rocks, lotus pads, and distant `makeVillagerSilhouette()` background NPCs so villages and cities feel genuinely inhabited.
4. **Layer 4 — Continuous Atmospheric Motion**: Mood-matched gentle movement—floating fireflies/sparks at dusk, drifting petals by day, sliding mist puffs over water, swaying lampions & banners, or a gliding monorail/drone.

### Rule 3 — Readable Stylized Lighting (Clarity Over Realism)
Do NOT chase physically dark shadows or stark single-side light directions:
- Always call `applyReadableLight(scene, ...)` with a **high `HemisphereLight` (`1.0–1.35`)** so shadow sides stay colorful and clearly legible.
- Add a soft colored **rim light** from behind to pop hero silhouettes cleanly away from busy backgrounds.
- Keep emissive elements (lampions, neon signs, hologram cores) saturated and moderately bright (`0.7–1.2` glow), never clipped flat white.
- Maintain clear value separation: **heroes highest contrast → midground architecture moderate → distant mountains/sky soft & hazy**.

### Rule 4 — Style Consistency Across Genres
Even when switching from **traditional kingdoms** to **rural villages** to **modern/sci-fi cities**, keep the exact same:
- `#281726` inverted-hull ink outlines and 3-band colored toon ramp
- Big-head rounded chibi proportions (`head r=0.58`, tapered torso, fingerless capsule limbs)
- `onTwos(t, SPEC.step_fps)` stepped animation rhythm
- Warm paper grain overlay and plum-stroked captions

## Style Kit API (for custom scenes)
Copy `template.html` next to your spec and set `"template": "my-scene.html"`. Keep everything above `// #  PRESET SCENES`:
- **Core Timing & Maths**: `clamp`, `lerp`, `smooth`, `backOut`, `track(t, keys)`, `onTwos(t, fps)`, `squash(phase, amp)`, `rng(seed)`.
- **Core Toon Rendering**: `matte(color, opts)` (auto 3-band toon), `goldMat()`, `mesh(geo, mat, cast, recv)` (auto inverted-hull `#281726` outline!), `rbox(w, h, d, r, seg)`, `applyReadableLight(scene, opts)`, `buildSky(top, mid, bot)`.
- **Procedural Textures**: `makeTex(w, h, fn, repeat)`, `brickTex(rx, ry)`, `stoneTileTex(rx, ry)`, `roofTileTex(base)`, `batikTex(bg, fg, accent)`, `faceTex(mood)` (`'happy' | 'shock' | 'smug' | 'cheer'`).
- **Traditional & Village Assets**: `makeCandiBentar(brickM, stoneM)`, `makePendopo(woodM, roofM, stoneM, goldM)`, `makeStoneLantern(stoneM)`, `makeLotusPond(stoneM)`, `makeLampion(col, scale, hasString)`, `makeLanternString(x0, z0, x1, z1, y, count, sag, cols)`, `makeUmbul(x, z, col, accent, h)`, `makeStall(x, z, rotY, c1, c2)`, `makeBanyan(scale, seed)`, `makeKamboja(scale, seed)`, `makeBambooClump(x, z, count, seed)`, `makeBush(scale, c1, c2, seed)`, `makeMountainRing(r, count, col, hBase, seed)`, `makeGoldenSnail()`.
- **Modern & Sci-Fi Assets**: `makeBuilding(w, h, d, wallCol, winCol, seed)`, `makeNeonSign(label, bgCol, glowCol, w, h)`, `makeStreetLamp(h)`, `makeVendingMachine(col)`, `makeDroneBuddy(col, eyeCol)`.
- **Characters**: `makeChibi({ role: 'prince' | 'princess' | 'tech', clothColor, accent, skin, batikBg, accessory, gold })` with `.setFace('happy' | 'shock' | 'smug' | 'cheer')`, and `makeVillagerSilhouette(x, z, rotY, cloth, hat)`.

## Taste & Constraints
- Every position, rotation, and pose must be a **pure deterministic function of `t`** (no frame-to-frame accumulation, no `Math.random()`).
- Use `onTwos(t, SPEC.step_fps)` for character motion & prop sway, keeping camera tracks smooth so cuts feel intentional and crisp.
- Keep foreground clear of clutter; verify every beat with `--snap` before running a full MP4 render.
- Original characters, shop names, and worlds only—no trademarked logos or franchises.
