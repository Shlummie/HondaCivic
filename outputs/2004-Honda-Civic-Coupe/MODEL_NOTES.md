# 2004 Honda Civic EX Coupe

Stock U.S.-market EM2 facelift coupe in a visual approximation of Satin Silver Metallic. Created in Blender 5.2.2 through the official Blender MCP connection.

## Files

- **2004_Honda_Civic_EX_Coupe.blend** — editable source with named collections, materials, separate wheel assemblies, studio lighting and five cameras. Open the scene `2004 Honda Civic Coupe`.
- **2004_Honda_Civic_EX_Coupe.glb** — self-contained vehicle export, with curves, text and modifiers baked to mesh. Studio equipment is excluded.
- **Civic_2004_front.png**, **Civic_2004_rear.png**, **Civic_2004_side.png** — rendered previews.
- **MODEL_AUDIT.json** — measured geometry, counts and export checks.

## Dimensions and features

| Measurement | Honda specification | Model measurement |
|---|---:|---:|
| Body length | 175.4 in / 4.45516 m | 4.45516 m |
| Body width, excluding mirrors | 66.7 in / 1.69418 m | 1.69418 m |
| Height | 55.1 in / 1.39954 m | Roof crown: 1.39954 m |
| Wheelbase | 103.1 in / 2.61874 m | 2.61874 m |
| Front and rear track | 57.8 in / 1.46812 m | 1.46812 m |

Dimensions and EX equipment were checked against the [American Honda 2004 Civic Coupe factsheet](https://xr793.com/wp-content/uploads/2019/05/2004-Honda-Civic-Coupe-Factsheet.pdf). Trim, display plates, tire lettering and mirrors extend beyond the nominal body measurements; the complete geometry bounds are recorded in the audit.

Modeled details include the coupe roof and rear quarter windows, long two-door seams, facelift headlamp housings with amber markers and dual reflectors, triangular rear lamps with clear reverse optics, Honda badges, factory-style five-spoke 15-inch alloys, four-lug hubs, P195/60R15 tire proportions, front disc/rear drum brakes, moonroof, wipers, fuel flap, mirrors and a simplified cloth cabin.

## Editing

The Blender scene uses meters. The nose points along **negative X**, the driver's side is **negative Y**, and **Z** is up. Move the complete vehicle using `Civic 2004 EX - Vehicle`. Each wheel has its own parent empty at the axle center. The GLB uses the standard glTF Y-up coordinate system.

Collections separate body, glazing, trim, wheels, lights, interior, underbody and studio. `Civic.Construction` contains a hidden body reference used to fit details; it is excluded from renders and the GLB. An existing default scene was retained separately.

Materials are self-contained and require no downloaded texture files. The source retains curves and modifiers. The export contains approximately 679,000 triangles; materials may look different in viewers with limited transmission or clearcoat support.

## Accuracy limits

This is a photo-based reconstruction at the published principal dimensions. Panel curvature, lamp internals, wheel-spoke contours and small components are approximations. It is not factory CAD or a measured scan. The interior and underbody are simplified; there is no engine, opening-door rig, collision setup or production UV unwrap. The display plates are decorative.

Reference photographs were used for observation and are not embedded or redistributed in these files:

- [Stock coupe side photograph](https://veh-markets.com/uploads/postfotos/2004-honda-civic-lx-coupe-very-low-19k-miles-accident-free-clean-no-reserve-1.JPG)
- [2004 coupe front photograph](https://veh-markets.com/uploads/postfotos/2004-honda-civic-value-package-coupe-8.JPG)
- [Satin Silver coupe rear view, Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2004_Honda_Civic_LX_Coupe_in_Satin_Silver_Metallic,_rear_right,_05-17-2022.jpg)
- [2004–05 coupe OEM five-spoke alloy wheel reference](https://www.oemwheelshop.com/products/15-civic-04-05-4-lug-cpe-15x6-alloy-5-spoke-wide-spoke-original-oem-wheel-rim-4)
