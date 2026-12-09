from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from itertools import product
dg=bpy.context.evaluated_depsgraph_get();cache={}
def tree(name):
    if name not in cache:
        obj=bpy.data.objects[name];ev=obj.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
        verts=[obj.matrix_world@v.co for v in me.vertices]
        cache[name]=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in me.loop_triangles],all_triangles=True)
        ev.to_mesh_clear()
    return cache[name]
pairs=[]
for side in [-1,1]:
    for g in ['Door side glass','Coupe rear quarter glass']:
        pairs.append((g+' '+str(side),'Continuous roof and A B C pillar shell'))
    for l in ['Tail lamp red outer cover','Clear reverse lens cover']:
        pairs.append((l+' '+str(side),'Rear quarter and bumper formed skin'))
    pairs.append(('Tail lamp red outer cover '+str(side),'Clear reverse lens cover '+str(side)))
exhaust=['Exhaust front downpipe','Centre exhaust pipe','Catalytic converter lower shell','Centre exhaust resonator','Rear oval muffler shell','Exhaust tailpipe']
structural=['Stamped floorpan with tunnel and rear-seat rise','Shaped fuel tank under rear seat','Front subframe rear crossmember','Front subframe nose crossmember','Rear suspension crossmember','Engine lower oil sump','Transaxle cast lower case','Pressed spare-wheel well','Centre tunnel heat shield','Fuel tank exhaust heat shield','Rear muffler heat shield']
pairs+=list(product(exhaust,structural))
for side in [-1,1]:pairs.append(('Front halfshaft '+str(side),'Engine lower oil sump'))
hits=[]
for a,b in pairs:
    if bpy.data.objects.get(a) and bpy.data.objects.get(b):
        overlaps=tree(a).overlap(tree(b))
        if overlaps:hits.append({'a':a,'b':b,'triangle_pairs':len(overlaps)})
report={'checked_pairs':len(pairs),'intersections':hits,'scope':'Glass versus aperture skin, rear lenses versus body and each other, exhaust versus floor/structure/tank/shields, front halfshafts versus sump. Mounted parts intentionally meet their fasteners and support brackets.'}
Path(r'work/civic-v4-clearance-report.json').write_text(json.dumps(report,indent=2))
result=report
