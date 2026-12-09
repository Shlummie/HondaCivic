import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
WORK=Path(r'work')
def tree(o):
    o.data.calc_loop_triangles();return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
o=bpy.data.objects['LOD2 - Lamp lenses - no shadow'];o.data=bpy.data.objects['LOD0 - Lamp lenses - no shadow'].data.copy();body=bpy.data.objects['LOD2 - Body'];bt=tree(body)
offset=0;history=[]
while True:
    hits=bt.overlap(tree(o));history.append({'forward_adjustment_m':offset,'intersections':len(hits)})
    if not hits:break
    if offset>=.003:raise RuntimeError('Lens clearance needs a shape repair: '+str(history))
    for v in o.data.vertices:
        if v.co.x < -1.5:v.co.x-=.0002
    o.data.update();offset+=.0002
o['audit_note']='Keeps LOD0 outer optical covers; verified against distance body openings.'
(WORK/'civic-bug-lamp-clearance.json').write_text(json.dumps(history,indent=2))
result={'far_lod_lamp_clearance':history}
