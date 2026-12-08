# ESBE Render Dragon Shader

[ESBE 3G](https://github.com/McbeEringi/esbe-3g) (v2.2, by McbeEringi) ported to RenderDragon for Minecraft Bedrock.

The look is the one of ESBE 3G: waving water, plants and leaves, water that shows the sky and clouds, soft block shadows,
wet ground in rain, round sun, moon ball with phases, twinkling stars, aurora and soft clouds in the sky.
It is a light shader, there are no subpacks, and no extra buffers or passes.

What is from Naresh (and not from ESBE):

| Part | File |
|---|---|
| Torch, lantern and fire light | `lib/torch.h` |
| Tone mapping mix (four curves), blended a little into the ESBE tone curve | `lib/tone.h` |

Everything else is ESBE 3G, rewritten from the old GLSL/HLSL into `.sc` files for RenderDragon.
This repository keeps its own layout and its own build tool (`naresh.py`).

## What you need

- Python 3.11 or newer
- lazurite: `pip install -r requirements.txt`
- the Minecraft apk (the game materials are taken from it, they must be from the same game version you build for)

## Build

```bash
cd ~/Desktop/naresh-renderdragon

pkg update -y
pkg install python git -y
pip install -r requirements.txt          # on Termux do not upgrade pip, it is not allowed

# Termux only: allow access to your downloads folder
termux-setup-storage

python naresh.py setup --apk ~/storage/downloads/minecraft.apk
python naresh.py check
python naresh.py pack -p android
```

`setup` is only needed once.

- `shaderc` (the shader compiler) is downloaded by `setup`. If the download does not work, run
  `python naresh.py setup --shaderc /path/to/shaderc` or `python naresh.py setup --shaderc-url LINK`.
- The game materials are taken from the apk with `--apk`. Save the apk of the installed game with an apk extractor app
  (a `.apks` or `.xapk` file works too). A folder with `*.material.bin` files also works: `--vanilla FOLDER`.
  If the installed game can be read by the system, `setup` finds it alone.

`-p` can be `android`, `ios`, `windows` or `all`. The pack is written to `build/`.

`python naresh.py build` only compiles the materials.

## Settings

Open `lib/settings.h`, change a value and build again.

| Setting | What it does |
|---|---|
| `ESBE_TONE_MIX` | how much of the tone mapping mix of Naresh goes into the ESBE tone curve (0 is pure ESBE) |
| `ESBE_TORCH_SCALE` | strength of the torch light of Naresh (0 switches it off) |
| `NRS_TORCH_POWER`, `NRS_TORCH_COLOR` | strength and colour of the torch light |
| `NRS_TM_SOFT`, `NRS_TM_FILMIC`, `NRS_TM_ACES`, `NRS_TM_REINHARD` | how much of each curve is in the tone mapping mix |
| `NRS_TM_CONTRAST`, `NRS_TM_SATURATION`, `NRS_TM_WARMTH` | grade of the mix |
| `ESBE_FANCY` | 1 = waving plants and water, wet ground, flat shading (ESBE fancy). 0 is a little faster |
| `ESBE_SKY_WEATHER` | 1 = the sky follows the rain. Set 0 if a build error mentions `FogAndDistanceControl` in the Sky material |

## Folders

| Folder | Content |
|---|---|
| `shaders/` | one folder per material, `project.json` is the lazurite project |
| `lib/` | shader code shared by all materials |
| `include/` | headers that the compiler needs |
| `assets/` | pack icon, ESBE water colours (`biomes_client.json`) and the ESBE sun, moon and cloud textures |
| `vanilla/` | game materials (filled by setup) |
| `tools/` | shaderc and helper scripts |
| `docs/` | notes |

Materials that ESBE 3G does not change (weather, the End sky, ...) are not in this pack, so the game uses its own.

See `docs/how-it-works.md` for how the build works.

## License

MIT License. ESBE 3G is Copyright (c) 2020 McbeEringi, also MIT (see `LICENSE-ESBE`).
The simplex noise in `lib/esbe_noise.h` is by Ashima Arts and Stefan Gustavson (MIT).
The torch light and the tone mapping mix are Copyright (c) 2026 ESBE

⚠️This project is currently being completed by mixing it with Naresh RD shader sources. This is not the final project yet and its copyright holders are the original owners of these shaders.

See `LICENSE`, `LICENSE-ESBE` and `NOTICE.md`.
