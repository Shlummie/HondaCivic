import bpy,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Red')
WORK=Path(r'work')
root=bpy.data.objects['Civic 2004 EX - Vehicle'];dg=bpy.context.evaluated_depsgraph_get()
roof=bpy.data.objects['Continuous roof and A B C pillar shell'];ev=roof.evaluated_get(dg);me=ev.to_mesh()
tree=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[list(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
misses=[];heights=[]
for i in range(25):
    for j in range(31):
        x=-.025+.525*i/24;y=-.370+.740*j/30
        hit=tree.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
        if hit[0] is None or hit[0].z<1.25:misses.append([x,y])
        else:heights.append(hit[0].z)
seen={};duplicates=[];empty=[];nonfinite=[];sources=[]
for obj in root.children_recursive:
    if obj.type not in {'MESH','CURVE','FONT'} or obj.hide_render:continue
    ev=obj.evaluated_get(dg);me=ev.to_mesh()
    arr=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',arr)
    if not len(me.vertices):empty.append(obj.name)
    if not np.isfinite(arr).all():nonfinite.append(obj.name)
    h=hashlib.sha256();h.update(arr.tobytes());h.update(np.array(obj.matrix_world,dtype=np.float64).tobytes())
    h.update(str([tuple(p.vertices) for p in me.polygons]).encode());key=h.hexdigest()
    if key in seen:duplicates.append([seen[key],obj.name])
    else:seen[key]=obj.name
    sources.append(obj.name);ev.to_mesh_clear()
sunroof=[o.name for o in bpy.context.scene.objects if 'sunroof' in o.name.lower() or 'moonroof' in o.name.lower()]
clearances=json.loads((WORK/'civic-red-overlap-probe.json').read_text())
audit={'revision':3,'configuration':'Red body, solid roof','sunroof_objects':sunroof,'roof_coverage':{'samples':775,'missing_surface_samples':misses,'minimum_roof_z_m':min(heights),'maximum_roof_z_m':max(heights)},'targeted_clearance_check':clearances,'geometry_sanity':{'evaluated_components':len(sources),'exact_duplicate_geometry_and_transform':duplicates,'empty_components':empty,'non_finite_components':nonfinite},'scope':'Targeted exterior/cabin clearance checks. Attached gaskets, frit, trim and fasteners are intentionally seated against their mounting parts.'}
assert not sunroof and not misses and not empty and not nonfinite and not duplicates
assert not clearances['intersections']
(OUT/'DETAIL_AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
result=audit
