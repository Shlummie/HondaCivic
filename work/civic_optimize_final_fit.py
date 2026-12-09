import bpy,json
from pathlib import Path
scene=bpy.data.scenes['Civic - Optimized LOD0'];src=bpy.data.scenes['Civic - Exterior']
for p in ['caustics_reflective','caustics_refractive','sample_clamp_direct','sample_clamp_indirect','blur_glossy']:
    setattr(scene.cycles,p,getattr(src.cycles,p))
for side in [-1,1]:
    o=bpy.data.objects['LOD0 | OEM headlamp smooth clear lens '+str(side)]
    o.location.x-=.0006
result={'lens_clearance_adjustment_m':.0006,'matching_source_render_settings':True}
