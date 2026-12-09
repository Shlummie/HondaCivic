import bpy,json
from pathlib import Path
WORK=Path(r'work')
OUT=WORK.parent/'outputs'/'2004-Honda-Civic-Coupe-Optimized'
exec(compile((WORK/'civic_bug_audit.py').read_text(),str(WORK/'civic_bug_audit.py'),'exec'))
audit_result=result
for level in audit_result['levels']:
    for name in ['zero_area_triangles','loose_vertices','duplicate_faces','nonmanifold_edges_gt2_faces','inconsistent_winding_edges','inward_closed_components','invalid_normals','palette_crossings','body_self_overlap_candidates']:
        assert level[name]==0,(level['level'],name,level[name])
    assert not level['body_contact_pairs']
jobs=[(0,'Camera - Rear three quarter','Civic_Optimized_Rear.png',1600,1022),
      (0,'Camera - Front three quarter','Civic_Optimized_Front.png',1600,1022),
      (1,'Camera - Front three quarter','Civic_Optimized_LOD1.png',1000,639),
      (2,'Camera - Front three quarter','Civic_Optimized_LOD2.png',800,511)]
for level,cam,file,w,h in jobs:
    s=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=s;s.camera=bpy.data.objects[cam]
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=64;s.cycles.use_denoising=True
    s.render.filepath=str(OUT/file);bpy.ops.render.render(write_still=True)
s=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=s;s.camera=bpy.data.objects['Camera - Front three quarter'];s.render.resolution_x=1600;s.render.resolution_y=1022;s.render.filepath=str(OUT/'Civic_Optimized_Front.png')
exec(compile((WORK/'civic_optimize_export.py').read_text(),str(WORK/'civic_optimize_export.py'),'exec'))
result={'audit':audit_result,'export':result}
