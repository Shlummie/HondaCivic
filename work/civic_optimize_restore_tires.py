import bpy,json,re
from pathlib import Path
names=['LOD'+str(level)+' - Wheel '+wid for level in [0,1,2] for wid in ['FL','FR','RL','RR']]
current={n:bpy.data.objects[n] for n in names}
# Mesh object names have the same prefix as pivots; select the meshes explicitly.
current={o.name:o for o in bpy.data.objects if o.type=='MESH' and re.match(r'^LOD[012] - Wheel (FL|FR|RL|RR)',o.name)}
assert len(current)==12,len(current)
before=set(bpy.data.objects)
with bpy.data.libraries.load(r'outputs/2004-Honda-Civic-Coupe-Optimized/2004_Honda_Civic_Coupe_Optimized.blend',link=False) as (a,b):
    b.objects=list(current)
counts=[]
for name,loaded in zip(list(current),b.objects):
    dst=current[name];materials=list(dst.data.materials);dst.data=loaded.data.copy();dst.data.materials.clear()
    for m in materials:dst.data.materials.append(m)
    count=0
    floor=.0009-dst.matrix_world.translation.z
    for v in dst.data.vertices:
        if v.co.z<floor:v.co.z=floor;count+=1
    counts.append({'mesh':name,'contact_patch_vertices_aligned':count})
for o in set(bpy.data.objects)-before:bpy.data.objects.remove(o,do_unlink=True)
result={'wheels':counts}
