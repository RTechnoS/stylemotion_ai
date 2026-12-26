# stylemotion_ai

Procedural AI animation style skills for vertical **9:16** reels and short-form stories. Type a slash command like `/harvest-ps1 morning harvest on the farm` or `/boxtale in this city, the ground is glass` and render a complete animated MP4 directly from code—no stock footage, no manual video editor, rendered locally on your machine.

![Custom styles, looping: harvest-ps1, boxtale, toon-ink](docs/custom-styles.gif)

![All styles, looping: ps2, sims, roblox, anthropic, vox, low-poly, minecraft, zach-3d-films, kurzgesagt, dan-koe, stick-figure, map-route, breakdown, graph, minimalistic-graphics](docs/all-styles.gif)

## Style Library

### Signature Styles

| Skill | Visual Style & Identity | Example Prompt |
|---|---|---|
| `/harvest-ps1` | 1999 PS1 isometric cozy farm & village diorama with 15-bit Bayer dithering, smooth Gouraud clay-chibi characters, dithered outdoor skies, stepped iris wipes, and parchment RPG HUD | `morning harvest on the farm, then a sunset ride` |
| `/boxtale` | Stylized bevel (`RoundedBoxGeometry`) or sharp cuboid 3D story & multi-part series engine with genre-aware floors (`cathedral`, `village`, `ruins`, optional mirror-world), `handSocketL/R`, 19 faces, aimed creature VFX, safe-zone lower-third captions, IG/TikTok endcards, and stereo spatial audio | `in this city, the ground is glass` |
| `/toon-ink` | 3-band cel-shaded 3D storybook cartoon with plum ink outlines, 12 fps stepped character motion, warm paper grain, and 4-layer living worlds | `lantern night at the royal gate` |

### Core Styles

| Skill | Visual Style & Identity | Example Prompt |
|---|---|---|
| `/ps2` | Sixth-generation PS2 open-world night street scene with wet neon reflections, radar HUD, wanted stars, and gold mission banner | `grandma outruns the cops` |
| `/sims` | 2004 cutaway life-sim house seen from above with floating mood crystal, glossy need bars, and pop-up notifications | `my Sim tries to make toast` |
| `/roblox` | Soft plastic blocky character world with bright rooms and punchy one-word captions | `the floor is lava, at school` |
| `/anthropic` | Quiet cinematic launch film with one locked horizon line while procedural shader worlds hard-cut around it | `every horizon humans have crossed` |
| `/vox` | Stop-motion paper-collage desk explainer with folded map, halftone cut-outs, red yarn, and highlighter swipe | `why planes avoid Tibet` |
| `/low-poly` | Retro PS1/N64 low-resolution 3D with wobbly vertices, dithering, and outlined yellow captions | `the dog who waited at the station for 10 years` |
| `/minecraft` | Block-by-block voxel assembly animation with 16×16 pixel textures and bouncy drops | `build a tiny cottage block by block` |
| `/zach-3d-films` | 3D cartoon "what if" explainer short timed to voiceover with slow-motion impacts and force ripples (also `/zach-d-films`) | `could ancient armour stop an arrow?` |
| `/kurzgesagt` | Flat-vector space and science explainer with glowing planets, dark crescents, and rounded label tags | `do all the planets fit between Earth and the Moon?` |
| `/dan-koe` | Minimal monochrome line art where a single white dot branches into a glowing tree | `one choice, then the next` |
| `/stick-figure` | Code-animated cartoon stick-figure explainer with voiceover, underscore music, and sound effects | `why did pirates wear eye patches?` |
| `/map-route` | Clean 3D white city map with a self-drawing route line, bouncing pin, and live ETA card | `home to the gym, 2.8 km` |
| `/breakdown` | Dark studio 3D exploded-view device teardown with animated layers and leader-line labels | `my phone, every part labelled` |
| `/graph` | Minimal self-drawing growth curve paired with a live animated counter | `0 to 100K followers in 9 months` |
| `/minimalistic-graphics` | Calm black-and-white rising hairline steps with a hopping white dot and orbiting finale | `every step feels small until you look back` |

## Setup & Installation

Requires macOS or Linux with **ffmpeg**, **Node.js 18+**, and **Python 3.9+**.

```bash
git clone https://github.com/RTechnoS/stylemotion_ai.git ~/stylemotion_ai
cd ~/stylemotion_ai && ./install.sh
```

Running `./install.sh` symlinks every skill inside `skills/` into `~/.claude/skills/` and installs the local rendering toolkit (`three.js`, `GSAP`, `Playwright`, and `HyperFrames`) inside `kit/`.

- **Updating:** Run `git pull && ./install.sh` whenever new styles are added.
- **Local Voiceovers (optional):** `/stick-figure` and `/zach-3d-films` use local offline TTS and word-level timing (no API key needed). Run `./install.sh --voice` once (Python 3.10–3.13, ~1 GB).
- **Slow IPv6 Networks:** Force IPv4 during setup with `ANIM_IPV4=1 ./install.sh`.
- **Windows Support:** `/zach-d-films` includes `kit\setup.ps1`, and quick skills can run via Git Bash.
- **Plugin Usage:** Packaged with `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json` under the `stylemotion_ai` namespace.

## Workflow & Output

Every quick skill follows a fast, deterministic local pipeline powered by `kit/anim.py`:

1. **Draft Spec (`*.json`):** Configure the preset, dialogue/captions, mood, camera beat, or custom template. Optional universal audio fields work on **every** skill:
   - `"sfx": "auto"` (or custom `[{ "t": 1.2, "kind": "pop", "vol": 0.7 }]` with `pop`, `blip`, `whoosh`, `iris`, `thud`, `step`, `chime`, `ding`, `splash`)
   - `"ambient": "farm" | "night" | "rain" | "hearth" | "city"` (`"ambient_vol": 0.18`)
   - `"voice": "narration.wav"` / `"audio": "bgm.mp3"` (with optional `"sync_audio": true` to match video duration to voiceover)
   - **Stereo Spatial Cinema Audio (`kit/spatial_audio.py`)**: Set `"audio_engine": "spatial"` with `"reverb": "cathedral" | "wood_cabin" | "ruins" | "outdoor"`, VO sidechain ducking, `"silence_windows"`, `"whisper_echo_windows"`, `"felt_piano_windows"`, and `"audio_dir"` for automatic ElevenLabs slot overrides.
   - **Multi-Part Series Sharing**: Set `"shared_modules": ["../shared-cast.js", "../shared-worlds.js"]` so Part 1–N share one identical Character & World Bible.
2. **Pre-Flight Guard & Keyframe Snapshots (`--snap`):** Every build automatically runs a ~1–2s Playwright pre-flight check (`kit/preflight.mjs`) to catch JS/WebGL errors and blank frames immediately before rendering (`--no-check` to skip). Inspect still frames in seconds with `python3 skills/<name>/build.py spec.json --snap 0.8,2.0,3.2,4.3`.
3. **Fast Motion Draft (`--draft`):** Run `python3 skills/<name>/build.py spec.json --draft` to render a `12 fps` draft MP4 (`<name>.draft.mp4`, with mixed audio) for rapid motion, timing, and transition review.
4. **Full Render (`1080×1920`, `30 fps`):** Generates a finished vertical `.mp4` (with mixed AAC audio when configured) plus a `.sheet.jpg` contact sheet with the Instagram Reels safe area (`top=220..bottom=1500, side=100`) marked for instant QA.
5. **Shared Post-Processing (`vendor/post.js` & `vendor/grade.js`):** 3D templates can import `createPostFX` from `./vendor/post.js` (Three.js `EffectComposer` + `UnrealBloomPass` + vignette, film grain, color grading, and directional motion smear), while 2D/pixelated templates can import zero-dependency `applyGradeOverlay` from `./vendor/grade.js`.

<details>
<summary>Project Structure & Adding New Styles</summary>

```text
stylemotion_ai/
├── .claude-plugin/          # Plugin & marketplace manifests (stylemotion_ai)
├── docs/                    # Looping style preview GIFs
├── kit/                     # Shared builder (anim.py), procedural SFX (sfx.py), spatial audio
│                            # (spatial_audio.py), pre-flight guard (preflight.mjs), post-FX & setup
├── install.sh               # Skill linker + one-time environment bootstrap
└── skills/
    └── <style-name>/
        ├── SKILL.md         # Visual identity lock, rules, spec & Style Kit API
        ├── build.py         # Spec validation & kit/anim.py entrypoint
        └── template.html    # Procedural Three.js / GSAP / GLSL animation engine
```

To create a new style skill, duplicate an existing folder in `skills/`, define its visual rules and Style Kit API in `SKILL.md`, build the procedural renderer in `template.html` reading `const SPEC = __SPEC__`, and run `./install.sh`.

</details>

## Credits

- Originally forked from [artemnovitckii/claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) by [Artem Novitckii](https://novitckii.com) (core `kit/` pipeline and base styles).
- Extended in **stylemotion_ai** with new signature styles (`/harvest-ps1`, `/boxtale`, `/toon-ink`) and upgraded style guidelines.

