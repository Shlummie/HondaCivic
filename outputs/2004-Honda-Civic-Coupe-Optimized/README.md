# Optimized 2004 Honda Civic coupe

The model was delivered as `2004_Honda_Civic_Coupe_LOD0.glb` (plus LOD1/LOD2) and the editable `2004_Honda_Civic_Coupe_Optimized.blend`. Those binaries are not included in this repository; this folder keeps the renders, textures and reports. The original detailed revision is documented in the neighboring `2004-Honda-Civic-Coupe-Grille-Mirrors` folder.

| Version | Triangles | Vehicle meshes | Use |
| --- | ---: | ---: | --- |
| LOD0 | 99,914 | 11 | Closest view / main vehicle |
| LOD1 | 48,308 | 11 | Medium distance |
| LOD2 | 26,715 | 11 | Far distance |

The detailed source contained 1,410,095 triangles and 619 meshes. The main optimized mesh has about 93% fewer triangles. Each LOD has 11 material primitives. LOD0 uses three materials: shared opaque and transmissive PBR shaders plus the body shader with a baked normal map. The distance versions use two.

The body, grille, inward-facing mirrors, primary lights, cabin and mechanical underbody remain. Tire lettering, rotor friction rings, repeated optical rings, small CV-boot folds and other minor details have been simplified or omitted. Small details will look simpler at close range.

The distance versions retain the main model's window surfaces to keep their reflections stable. The parcel shelf retains its original thickness, and tire tread vertices are constrained to the source tire radius with a 0.6 mm tolerance.

The geometry audit removed unused vertices and zero-area faces, rebuilt the pillar and tail-lamp covers with clean topology, corrected inward-facing underbody components, and preserved aperture boundaries in the distance body meshes. The far LOD retains the main optical covers for clean lamp clearances. The mirror surfaces use corrected smooth normals to eliminate broken reflection shading while preserving their inward angles.

The `Validation` folder contains the geometry audit, repair record, and Khronos glTF validation reports for all three exports. `BUG_AUDIT.json` summarizes the results and scope. Checks cover invalid mesh data, degenerate geometry, normals, UVs, material slots, body self-intersections, body contact with windows/wheels/outer lamp covers, and GLB reimport. Intentional open edges and mechanical assembly contacts are not treated as defects. `Inspection` contains close-ups of the mirrors, window joint, and underbody. These checks do not replace testing the asset in the intended game engine.

All GLBs include their textures. The five source PNG textures are also supplied in `Textures`. The Blender file packs its textures and keeps each LOD in a separate scene so the versions do not overlap.

Units are meters. Blender uses -X forward and Z up; GLB uses Y up. The four wheel pivots are at the wheel centers and rotate about local Y in Blender. Brake calipers and wheel wells remain fixed to the chassis. No vehicle controller or suspension animation is included.

Show only one LOD at a time and configure distance switching in the target engine. No collision mesh or lightmap UV layer is supplied. `MaterialPaletteUV` is a compact PBR lookup atlas; `BodyNormalUV` is the body normal-map layout. These are not hand-authored painting UVs. The transmissive material uses glTF transmission support, so an engine may need its glass shader configured on import.

The optimization report records geometry, file size, sampled body deviation, seam/clearance checks and GLB reimport results. This remains a photo-based reconstruction rather than a factory CAD or scan model.
