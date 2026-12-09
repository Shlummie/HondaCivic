from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
import hashlib
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior'];bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get();cache={};info={}
def tree(name):
    if name not in cache:
        obj=bpy.data.objects[name];ev=obj.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
        verts=[obj.matrix_world@v.co for v in me.vertices]
        cache[name]=BVHTree.FromPolygons(verts,[tuple(p.vertices) for p in me.loop_triangles],all_triangles=True)
        info[name]={'vertices':len(verts),'triangles':len(me.loop_triangles)}
        ev.to_mesh_clear()
    return cache[name]
pairs=[]
for side in [-1,1]:
    s=str(side);lens='OEM headlamp smooth clear lens '+s
    for n in ['Formed body shell','Headlamp aperture correction skin '+s,'OEM headlamp stamped silver bezel '+s,'OEM headlamp low beam faceted reflector '+s,'OEM headlamp high beam faceted reflector '+s,'OEM headlamp amber prismatic cover '+s,'OEM headlamp amber turn bulb '+s]:pairs.append((lens,n))
    for beam in ['low beam','high beam']:
        a='OEM headlamp '+beam+' faceted reflector '+s
        for n in ['OEM headlamp rear casing '+s,'OEM headlamp '+beam+' rear bulb carrier '+s,'Formed body shell','Headlamp aperture correction skin '+s]:pairs.append((a,n))
    for n in ['OEM mirror painted cap '+s,'OEM mirror rolled rear bezel '+s,'OEM mirror folding pedestal '+s,'Mirror sail panel '+s,'Continuous roof and A B C pillar shell','Door side glass '+s]:pairs.append(('OEM mirror reflective glass '+s,n))
    pairs.append(('OEM mirror painted cap '+s,'Continuous roof and A B C pillar shell'))
    pairs.append(('OEM mirror painted cap '+s,'Door side glass '+s))
hits=[]
for a,b in pairs:
    overlaps=tree(a).overlap(tree(b))
    if overlaps:hits.append({'a':a,'b':b,'triangle_pairs':len(overlaps)})
empty=[];invalid=[];dups=[];hashes={}
for o in [root]+list(root.children_recursive):
    if o.type!='MESH' or o.hide_render:continue
    if not o.data.vertices or not o.data.polygons:empty.append(o.name)
    if any(not all(math.isfinite(c) for c in v.co) for v in o.data.vertices):invalid.append(o.name)
    sig=hashlib.sha256(repr(([(tuple(v.co)) for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons],[tuple(r) for r in o.matrix_world])).encode()).hexdigest()
    if sig in hashes:dups.append([hashes[sig],o.name])
    else:hashes[sig]=o.name
report={'checked_pairs':len(pairs),'intersections':hits,'empty_meshes':empty,'non_finite_meshes':invalid,'exact_duplicate_geometry_and_transform':dups,'scope':'New headlamp lenses versus skin, bezel, reflectors, corner optics; reflector bowls versus backing and body; mirror glass versus cap, bezel, pedestal, sail, roof and door glazing; mirror caps versus roof and door glazing. Mechanical seams and support contacts are intentional.','source_meshes':info}
Path(r'work/civic-v5-clearance-report.json').write_text(json.dumps(report,indent=2))
result={k:v for k,v in report.items() if k!='source_meshes'}
