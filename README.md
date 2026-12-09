# 2004 Honda Civic Coupe (Blender + Garry's Mod)

A photo-based 3D reconstruction of a U.S.-market 2004 Honda Civic coupe (EM2 facelift), built in Blender 5.2 entirely from Python scripts, and a drivable Garry's Mod vehicle addon made from the optimized model.

![Optimized model](outputs/2004-Honda-Civic-Coupe-Optimized/Civic_Optimized_Front.png)

## What is in this repository

| Path | Contents |
| --- | --- |
| `outputs/GMod-Civic/honda_civic_2004/` | Ready-to-install Garry's Mod addon: compiled model with three LODs, materials, vehicle script, horn sound and Lua autorun. |
| `outputs/GMod-Civic/README.md` | Addon controls, features and in-engine test results. |
| `outputs/GMod-Civic/Verification/` | In-game screenshots and the JSON reports written by the test scripts. |
| `outputs/2004-Honda-Civic-Coupe*/` | Renders, notes and audit reports for each model revision (silver original, refined, red, detail, lights/mirrors, continuous body, grille/mirrors, optimized). |
| `outputs/2004-Honda-Civic-Coupe-Optimized/Textures/` | The five PBR textures used by the optimized model. |
| `work/civic_*.py` | The Blender Python scripts that built, fixed, audited, rendered and exported each revision. |
| `work/gmod/` | Blender-to-Source exporter, exported SMD/QC model sources, vehicle-script generator, build script and the Lua test harness. |
| `work/civic_validate_glb.cjs` | Runs the Khronos glTF Validator on the three GLB LODs. |

The `.blend` and `.glb` files are not included. The SMD/QC sources in `work/gmod/source` are enough to recompile the Garry's Mod model.

## Install the Garry's Mod addon

Requires Garry's Mod (Sandbox). No Workshop vehicle base is needed.

1. Copy `outputs/GMod-Civic/honda_civic_2004` into `<Steam library>/steamapps/common/GarrysMod/garrysmod/addons/`.
2. Start a Sandbox map, open the spawn menu (Q), go to **Vehicles > Honda Civic** and spawn **2004 Honda Civic Coupe**, or run `civic_spawn` in the console while looking at open ground.
3. Press E to enter. W/S accelerate and brake/reverse, A/D steer, Space is the handbrake, F toggles headlights, R sounds the horn, Left Ctrl switches the camera.

To uninstall, remove the `honda_civic_2004` folder from `garrysmod/addons`.

## Rebuild the Garry's Mod model

Requirements: Windows, Garry's Mod (for `bin/win64/studiomdl.exe` and the stock `jeep_test.txt` vehicle script), Python 3, and PowerShell.

Compile from the included SMD/QC sources:

```powershell
$env:GMOD_ROOT = 'C:\Program Files (x86)\Steam\steamapps\common\GarrysMod'   # your install
powershell -ExecutionPolicy Bypass -File work\gmod\build.ps1 -SkipExport
```

The script regenerates `scripts/vehicles/civic_2004.txt` and `sound/civic2004/horn.wav` in the addon folder, writes a temporary `work/gmod/game/gameinfo.txt`, compiles `work/gmod/source/civic_2004.qc` and copies the compiled model files into `outputs/GMod-Civic/honda_civic_2004/models/civic2004`. Logs go to `work/gmod/compile.log`.

If you have the optimized `.blend`, omit `-SkipExport` and pass `-Blender <path to blender.exe>` (and `-Asset <path to .blend>` if it is not at `outputs/2004-Honda-Civic-Coupe-Optimized/2004_Honda_Civic_Coupe_Optimized.blend`) to re-export the SMDs, QC and VTF/VMT materials first with `work/gmod/export_civic.py`.

## The Blender scripts

The `work/civic_*.py` scripts are a step-by-step build log rather than a one-command pipeline. Each script was executed inside a running Blender 5.2 session, in order, through a Blender MCP connection (`work/invoke_civic_mcp.py --code <script>`). They:

- use relative paths such as `work/...` and `outputs/...`, so Blender's working directory must be the repository root;
- load shared helpers with `exec(Path('work/civic_*_common.py').read_text())`;
- from the second revision on, expect the previous revision's `.blend` or intermediate `work/*.blend` files, which are not in this repository.

`work/civic_common.py` and `work/civic_body.py` start the first revision from an empty scene. Later prefixes (`civic_v2_`, `civic_red_`, `civic_v4_` to `civic_v7_`, `civic_optimize_`, `civic_bug_`) correspond to the revisions in `outputs/`. `work/package_civic_optimized.py` and `work/package_civic_audited.py` assemble the optimized release and its manifest.

`work/invoke_civic_mcp.py` needs the Python `mcp` client package and the Blender MCP server module (`blmcp`) in the same Python environment, plus Blender with the MCP extension enabled (`work/configure_blender.py` sets it to listen on `127.0.0.1:9876`). Set `BLENDER_PATH` if `blender` is not on your `PATH`.

To validate GLB exports (place `2004_Honda_Civic_Coupe_LOD0.glb` to `LOD2.glb` in `outputs/2004-Honda-Civic-Coupe-Optimized/` first; requires Node.js):

```bash
cd work/civic-validator && npm install && cd ..
node civic_validate_glb.cjs final
```

## Accuracy and limits

- The model matches the published principal dimensions (length, width, height, wheelbase, track) but is a visual reconstruction from photographs, not factory CAD or a scan. Panel curvature, lamp internals and small parts are approximations; the interior and underbody are simplified.
- Driving behavior uses Garry's Mod's built-in `prop_vehicle_jeep` physics with tuned values; it is not a simulation of the real car. Doors and the cabin steering wheel are not animated, and the engine sound is the stock game sound.
- The addon was tested on `gm_flatgrass` in the x86-64 branch of Garry's Mod.

## Legal

This is an unofficial fan project. It is not affiliated with or endorsed by Honda Motor Co., Ltd., Valve Corporation or Facepunch Studios. "Honda" and "Civic" are trademarks of Honda Motor Co., Ltd. The generated vehicle script is derived from the `jeep_test.txt` script that ships with Garry's Mod.

Code and original assets are released under the MIT License; see `LICENSE`.
