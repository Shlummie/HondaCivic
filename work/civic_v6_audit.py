from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
import numpy as np
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior'];bpy.context.view_layer.update()
body=bpy.data.objects['Continuous exterior body shell'];dg=bpy.context.evaluated_depsgraph_get();cache={}
def tree(name):
    if name not in cache:
        o=bpy.data.objects[name];e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles()
        cache[name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles],all_triangles=True)
        e.to_mesh_clear()
    return cache[name]
targets=['Front windshield','Rear heated glass']+[n+' '+str(s) for s in [-1,1] for n in ['Door side glass','Coupe rear quarter glass','OEM headlamp smooth clear lens','Tail lamp red outer cover','Clear reverse lens cover','OEM mirror painted cap','OEM mirror reflective glass']]
intersections=[]
for name in targets:
    hits=tree(body.name).overlap(tree(name))
    if hits:intersections.append({'part':name,'triangle_pairs':len(hits)})
bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
visited=set();components=[]
for v in bm.verts:
    if v in visited:continue
    todo=[v];visited.add(v);nv=0;fs=set()
    while todo:
        a=todo.pop();nv+=1;fs.update(a.link_faces)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in visited:visited.add(b);todo.append(b)
    components.append({'vertices':nv,'faces':len(fs)})
components.sort(key=lambda p:-p['faces'])
hole_names=['Front windshield bonded black perimeter','Rear heated glass bonded black perimeter']+[n+' '+str(s) for s in [-1,1] for n in ['Door side glass bonded black reveal','Coupe rear quarter glass bonded black reveal']]
hole_edges=[]
for name in hole_names:
    p=[Vector(v.co[:3]) for v in bpy.data.objects[name].data.splines[0].points]
    hole_edges.extend(zip(p,p[1:]+p[:1]))
def at_hole(co):
    q=Vector((co.x,co.y))
    for aa,bb in hole_edges:
        a=Vector((aa.x,aa.y));b=Vector((bb.x,bb.y));ab=b-a
        if ab.length_squared<1e-14:continue
        t=max(0,min(1,(q-a).dot(ab)/ab.length_squared))
        if (a+ab*t-q).length<.00010:return True
    return False
unexpected=[];stitch_edges=[]
for e in bm.edges:
    if not e.is_boundary:continue
    p=(e.verts[0].co+e.verts[1].co)*.5
    if -1.1601<p.x<1.7701 and abs(p.y)<.8001 and p.z>.8001 and not at_hole(p):unexpected.append(tuple(p))
    if -1.1601<p.x<1.7701 and abs(abs(p.y)-.8)<.0001 and p.z>.8001:stitch_edges.append(tuple(p))
topology={'connected_components':components,'boundary_edges_total':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges_excluding_openings':sum(not e.is_manifold and not e.is_boundary for e in bm.edges),'unexpected_upper_body_boundary_edges':len(unexpected),'unwelded_lower_stitch_edges':len(stitch_edges),'unexpected_boundary_samples':unexpected[:20]+stitch_edges[:20]}
bad=[e for e in bm.edges if not e.is_manifold and not e.is_boundary]
topology['nonmanifold_samples']=[{'center':tuple((e.verts[0].co+e.verts[1].co)*.5),'faces':len(e.link_faces),'length':e.calc_length()} for e in bad[:30]]
topology['nonmanifold_ranges']={axis:[min((sum(v.co[i] for v in e.verts)/2 for e in bad),default=0),max((sum(v.co[i] for v in e.verts)/2 for e in bad),default=0)] for i,axis in enumerate('xyz')}
rear_borders=[]
for e in bm.edges:
    if not e.is_boundary:continue
    p=(e.verts[0].co+e.verts[1].co)*.5
    if 1.5649<p.x<1.8401 and abs(p.y)>.7199 and p.z>.1909 and min(abs(p.x-1.565),abs(p.x-1.84),abs(p.z-.191),abs(abs(p.y)-.72))<.0001:rear_borders.append(tuple(p))
topology['unwelded_rear_transition_edges']=len(rear_borders)
topology['rear_transition_boundary_samples']=rear_borders[:20]
bm.free()
layers=[];symmetry=[]
for x in np.linspace(.85,1.67,27):
    for y in np.linspace(.68,.812,14):
        heights=[]
        for side in [-1,1]:
            z=2.;hits=[]
            for k in range(6):
                p,n,i,d=tree(body.name).ray_cast(Vector((x,side*y,z)),Vector((0,0,-1)),2)
                if p is None or p.z<.825:break
                hits.append(float(p.z));z=p.z-.0001
            heights.append(hits[0] if hits else None)
            if len(hits)>1:layers.append({'x':float(x),'y':float(side*y),'z':hits})
        if all(h is not None for h in heights):symmetry.append(abs(heights[0]-heights[1]))
empty=[];invalid=[]
side_layers=[]
for x in np.linspace(1.574,1.83,25):
    for z in np.linspace(.205,.965,31):
        for side in [-1,1]:
            y=2.;hits=[]
            for k in range(6):
                p,n,i,d=tree(body.name).ray_cast(Vector((x,side*y,z)),Vector((0,-side,0)),2)
                if p is None or side*p.y<.725:break
                hits.append(abs(p.y));y=abs(p.y)-.0001
            if len(hits)>1:side_layers.append({'x':float(x),'z':float(z),'side':side,'layers':hits})
for o in root.children_recursive:
    if o.type=='MESH' and not o.hide_render:
        if not o.data.vertices or not o.data.polygons:empty.append(o.name)
        if any(not all(math.isfinite(c) for c in v.co) for v in o.data.vertices):invalid.append(o.name)
report={'body_object':body.name,'topology':topology,'body_clearance_pairs':len(targets),'body_intersections':intersections,'c_pillar_surface_rays':27*14*2,'multiple_body_layers_above_825mm':layers[:30],'multiple_layer_count':len(layers),'maximum_c_pillar_side_to_side_difference_m':max(symmetry) if symmetry else None,'empty_meshes':empty,'non_finite_meshes':invalid,'scope':'Outer skin connectivity, welded lower patch border, window apertures, attached glazing/light/mirror clearances, and former C-pillar overlap region. Designed openings and internal lower-body boundaries remain open.'}
Path(r'work/civic-v6-audit-report.json').write_text(json.dumps(report,indent=2))
report['rear_transition_side_rays']=25*31*2
report['rear_transition_multiple_layer_count']=len(side_layers)
report['rear_transition_multiple_layer_samples']=side_layers[:20]
report['scope']='Connected exterior sheet, shared upper-body and rear-quarter borders, designed window and lamp openings, glazing/light/mirror clearances, and sampled former overlap regions. Internal lower-body boundaries remain open.'
Path(r'work/civic-v6-audit-report.json').write_text(json.dumps(report,indent=2))
result=report
