# How the build works

A RenderDragon shader pack is a set of `*.material.bin` files in `renderer/materials`.
They are made from shader source (`.sc` files) and the game's own material definitions.

## Steps
1. `naresh.py setup` copies shaderc to `tools/` and turns the game's `*.material.bin` files into small
   `*.material.json` files in `vanilla/` (`lazurite serialize`).
2. `naresh.py pack` runs `lazurite build` on the `shaders/` project. For each material, lazurite
   - reads the vanilla definition from `vanilla/` (the merge source),
   - adds our changes (`config.json`, `material.json`, `uniforms/`),
   - compiles `vertex.sc` and `fragment.sc` for every pass and flag combination with shaderc,
   - writes `<Material>.material.bin`.
3. It writes `manifest.json`, copies `assets/` and zips everything to a `.mcpack`. There are no subpacks.

## Files of a material (`shaders/<Material>/`)
| File | Use |
|---|---|
| `vertex.sc`, `fragment.sc` | shader code |
| `varying.def.sc` | inputs of the vertex shader and values passed to the fragment shader |
| `config.json` | gives the game's flags and passes plain macro names (`ALPHA_TEST`, `INSTANCING`, ...) |
| `material.json`, `uniforms/` | add uniforms such as `TimeOfDay` and connect them to the game values |

`shaders/project.json` lists the materials, the platforms of each profile and where the compiler looks for
`#include` files (`lib/` and `include/`).

## Shader code
Every shader includes `<naresh.sh>`, which pulls in the files of `lib/`:

| File | Content |
|---|---|
| `settings.h` | options |
| `nrs_math.h` | colour space helpers |
| `torch.h` | torch light of Naresh |
| `tone.h` | tone mapping mix of Naresh |
| `esbe_noise.h` | simplex noise and periodic perlin noise of ESBE |
| `esbe_tone.h` | ESBE tone curve (ACES), with a part of the mix of Naresh |
| `esbe_terrain.h` | wave random and water of ESBE |
| `esbe_entity.h` | light and tone for mobs and items in hand |

## Materials
| Material | ESBE 3G file |
|---|---|
| `RenderChunk` | `terrain.vsh`, `terrain.fsh` |
| `Sky` | `sky.vertex`, `sky.fsh` |
| `SunMoon` | `sun.vsh`, `sun.fsh` (needs the ESBE textures) |
| `Stars` | `stars.fragment` |
| `Actor`, `ActorGlint`, `ActorMultiTexture`, `ItemInHand*` | `entity.vertex`, `entity.fragment` |
| `Clouds` | the game clouds are hidden, ESBE draws its own in the sky |

## Checks
`python naresh.py check` finds missing files, wrong json and names in `$input` / `$output` that are not in `varying.def.sc`.
