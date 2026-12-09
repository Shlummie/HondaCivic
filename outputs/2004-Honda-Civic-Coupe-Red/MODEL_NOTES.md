# 2004 Honda Civic coupe — red, solid roof

Revision 3, edited through the official Blender MCP connection. This custom version has red paint and a closed steel roof. The earlier silver versions remain in their separate folders.

## Changes

- Removed the sunroof glass, opening and perimeter seal. Rebuilt the continuous roof skin and added recessed interior headlining.
- Applied red paint to the body, roof, mirrors, handles and painted trim.
- Shortened the wheel-arch hems to remove protruding ends below the body.
- Refitted all six windows inside their metal openings, refined the rubber seals, and added flat black bonded borders around the side glass.
- Recessed headlamp reflectors behind the clear covers, corrected the cover fit, and seated the taillight optics behind their lenses.
- Added separate clear reverse-light lens sections in the red rear-light covers.
- Cut recesses for the side-mirror glass instead of letting the housing pass through the reflective insert.
- Refined panel-gap widths and body surface normals.
- Separated glass-face and cut-edge normals to remove bright edge artifacts, and added the interior door-top trim.

## Files

- `2004_Honda_Civic_Coupe_Red.blend`: editable Blender source, with materials, named parts, wheel assemblies, studio and cameras.
- `2004_Honda_Civic_Coupe_Red.glb`: self-contained vehicle geometry export, excluding studio equipment.
- `Civic_Red_Front.png`, `Civic_Red_Rear.png`, `Civic_Red_Side.png`, `Civic_Red_Roof.png`: rendered review views.
- `MODEL_AUDIT.json`: measured dimensions and GLB reimport verification.
- `DETAIL_AUDIT.json`: targeted part-clearance, roof-coverage and duplicate-geometry checks.

## Scale and scope

Meters are used throughout. Nominal body length is 4.45516 m, body width without mirrors 1.69418 m, wheelbase 2.61874 m and track 1.46812 m. Source proportions come from the [Honda 2004 Civic Coupe factsheet](https://xr793.com/wp-content/uploads/2019/05/2004-Honda-Civic-Coupe-Factsheet.pdf) and photographs in the [Honda 2004 brochure](https://importarchive.com/brochure/hondacivic2004_01).

This remains a photo-based reconstruction with a simplified cabin and underbody. The red paint and solid roof are the requested custom configuration. It is not scan-accurate factory CAD, and the paint is not a calibrated manufacturer color match. The model has no engine, opening-panel rig, collision setup or production UV unwrap.

Clearance checks found no intersections across 622 selected pairs: the main glass against the body, roof and cabin parts, lamp covers against their internals and body, mirror inserts against housings, and tires against body panels. The closed roof passed 775 coverage samples, with no remaining sunroof objects, empty parts or exact duplicate components. Gaskets, bonded borders, fasteners and attached trim intentionally meet or enter their mounting surfaces; they are not treated as loose-part collisions. The audit is a targeted geometric and visual inspection, not a universal proof that every possible pair of parts is disjoint.

The nose points along negative X, the driver's side is negative Y, and Z is up. Move the whole car using `Civic 2004 EX - Vehicle`. The GLB uses glTF Y-up coordinates. Glass and clearcoat can render differently in other applications.
