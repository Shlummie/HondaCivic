import bpy,json
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
changed=[]
for level in [1,2]:
    root=bpy.data.objects['Civic 2004 - Optimized LOD'+str(level)]
    for o in root.children_recursive:
        if o.type=='MESH' and ('Windows' in o.name or 'Lamp lenses' in o.name):
            o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
            for f in o.data.polygons:f.use_smooth=True
            o.data.update();changed.append(o.name)
scene=bpy.data.scenes['Civic - Optimized LOD2'];bpy.context.window.scene=scene
scene.camera=bpy.data.objects['Camera - Front three quarter'];scene.render.resolution_x=800;scene.render.resolution_y=511
scene.render.filepath=str(OUT/'Civic_Optimized_LOD2.png');bpy.ops.render.render(write_still=True)
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
result={'recomputed_glass_normals':changed}
