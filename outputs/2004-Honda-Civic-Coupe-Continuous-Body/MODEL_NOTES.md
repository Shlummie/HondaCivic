# 2004 Honda Civic coupe — continuous body revision

The exterior body is now one connected mesh named **Continuous exterior body shell**. The roof, A/C pillars, upper quarters, cowl, trunk crown and rear body share welded edges. The raised roof-to-quarter overlap and folded rear-quarter/deck junction have been replaced with continuous surfaces on both sides.

Red paint, the solid roof without a sunroof, the modeled underbody, and the revised headlights and mirrors are retained. Door, trunk, fuel-flap and shoulder lines were fitted to the repaired surface. Glazing, lamps, trim, wheels and mechanical parts remain separate components of the same vehicle hierarchy.

Validation recorded in `BODY_AUDIT.json`:

- One connected exterior body component; 72,473 vertices and 119,113 faces.
- No non-manifold junctions apart from intentionally open boundaries, and no unwelded edges at the repaired upper-body or rear-quarter borders.
- 756 vertical rays across the former C-pillar overlap and 1,550 side rays across the rear transitions found no duplicate body layers.
- All 16 checked body-to-glass, lamp and mirror pairs clear the body.
- No empty meshes or non-finite coordinates.

`MODEL_AUDIT.json` records vehicle dimensions, export contents, and GLB reimport verification. One Blender unit equals one meter; the vehicle faces -X in Blender. The GLB uses Y up and excludes the studio.

The Blender file retains the exterior and underbody inspection scenes. The body includes designed window, lamp and cabin/underbody openings; it is not a watertight print solid. Panel lines are visual seams, without opening-panel animation. This remains a photo-based reconstruction at full scale, with approximate component contours rather than factory CAD or scan geometry.
