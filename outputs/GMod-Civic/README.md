# 2004 Honda Civic Coupe for Garry's Mod

The red Civic from this project, converted into a standalone, drivable Sandbox vehicle. It uses Garry's Mod's built-in vehicle physics; no Workshop vehicle base is required.

## Spawn and drive

1. Start a **Sandbox** map.
2. Hold **Q**, open **Vehicles**, choose **Honda Civic**, and click **2004 Honda Civic Coupe**.
3. Look at the car and press **E** to enter.

| Control | Action |
| --- | --- |
| W | Accelerate |
| S | Brake / reverse |
| A / D | Steer |
| Space | Handbrake |
| E | Enter / exit |
| Left Ctrl | Switch vehicle camera |
| F | Headlights |
| R | Horn |

If the menu is stale, restart GMod. You can also run `civic_spawn` in the developer console while looking at clear ground.

## Installation

Copy the entire `honda_civic_2004` folder into your Garry's Mod `garrysmod/addons` directory, for example:

`<Steam library>\steamapps\common\GarrysMod\garrysmod\addons\honda_civic_2004`

The installed folder should directly contain `addon.json`, `lua`, `materials`, `models`, `scripts`, and `sound`.

To uninstall, close GMod and remove only the `honda_civic_2004` addon folder.

## Included

- The project's 99,914-triangle main model with 48,308- and 26,715-triangle distance versions, plus a 36-triangle cabin floor, firewall and dashboard cowl lining.
- Four physical wheels, animated wheel rotation, steering and suspension.
- A three-part convex chassis collision model.
- Native automatic transmission, front-wheel drive, a 1,180 kg chassis and a 127 hp vehicle-script setting.
- Source materials for the red paint, glass, lenses, metal, rubber and cabin; the main body retains its baked normal map.
- First- and third-person vehicle cameras, projected headlights, brake-light sprites, a synthesized horn and a small speed display.
- Standard Sandbox undo, cleanup, duplication and vehicle spawning support.

This is a game conversion of the project's photo-based model. Handling values are gameplay tuning rather than a validated simulation of the real car. The engine sound comes from the built-in GMod/HL2 vehicle sounds. Doors and the cabin steering wheel are not animated.

## Verification

Tested in the GMod x86-64 build on `gm_flatgrass` on September 23, 2026. All 20 gameplay checks passed, including model loading, collision, four grounded physics wheels, suspension travel, driver entry and exit, forward acceleration, steering, visible wheel steering, reverse, handbraking, the headlight toggle and the horn asset. All three compiled LODs were inspected in the engine and retain the complete body shell: 99,950, 48,344 and 26,751 triangles including the cabin lining.

The `Verification` folder contains the engine reports and in-game exterior, seated and cabin screenshots. The temporary test scripts (`work/gmod/*.lua`) are not part of the addon.

## Source and build

The `.blend` and `.glb` source assets are not included in this repository. The exported SMD/QC sources, conversion scripts and test scripts are in `work/gmod`; see the top-level README for the build steps. Garry's Mod supplies `bin/win64/studiomdl.exe`.

The rig uses the wheel attachment and pose-parameter conventions in [Valve's vehicle physics source](https://github.com/ValveSoftware/source-sdk-2013/blob/master/src/game/server/fourwheelvehiclephysics.cpp). The menu registration follows [Facepunch's vehicle definition](https://wiki.facepunch.com/gmod/Structures/Vehicle).
