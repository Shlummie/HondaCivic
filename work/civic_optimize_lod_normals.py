import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
rows=[]
for suffix in ['Body','Wheel FL.001','Wheel FR.001','Wheel RL.001','Wheel RR.001']:
    src=bpy.data.objects['LOD0 - '+suffix];m=src.data;m.calc_loop_triangles()
    vs=[v.co.copy() for v in m.vertices];ts=[tuple(t.vertices) for t in m.loop_triangles];cn=[n.vector.copy() for n in m.corner_normals];tn=[tuple(cn[i] for i in t.loops) for t in m.loop_triangles]
    tree=BVHTree.FromPolygons(vs,ts,all_triangles=True)
    for level in [1,2]:
        o=bpy.data.objects['LOD'+str(level)+' - '+suffix];data=o.data;data.update();normals=[];tr=src.matrix_world.inverted()@o.matrix_world;nt=tr.to_3x3().transposed()
        for f in data.polygons:
            for li in f.loop_indices:
                p=data.vertices[data.loops[li].vertex_index].co;hint=tr@p.lerp(f.center,.002)
                q,n,idx,d=tree.find_nearest(hint)
                nn=barycentric_transform(q,*[vs[k] for k in ts[idx]],*tn[idx]).normalized();normals.append(tuple((nt@nn).normalized()))
        data.normals_split_custom_set(normals);rows.append(o.name)
scene=bpy.data.scenes['Civic - Optimized LOD1'];bpy.context.window.scene=scene;scene.camera=bpy.data.objects['Camera - Front three quarter'];scene.render.filepath=str(OUT/'Civic_Optimized_LOD1.png');scene.render.resolution_x=1000;scene.render.resolution_y=639;bpy.ops.render.render(write_still=True)
scene=bpy.data.scenes['Civic - Optimized LOD2'];bpy.context.window.scene=scene;scene.camera=bpy.data.objects['Camera - Front three quarter'];scene.render.filepath=str(OUT/'Civic_Optimized_LOD2.png');scene.render.resolution_x=800;scene.render.resolution_y=511;bpy.ops.render.render(write_still=True)
bpy.context.window.scene=bpy.data.scenes['Civic - Optimized LOD0']
result={'source_normals_transferred_to':rows}
