import bpy,bmesh,json
from collections import defaultdict
from pathlib import Path
WORK=Path(r'work')
SOURCE=WORK.parent/'outputs'/'2004-Honda-Civic-Coupe-Grille-Mirrors'/'2004_Honda_Civic_Coupe_Grille_Mirrors.blend'
old_scene=bpy.data.scenes.get('Civic audit repair parts')
if old_scene:
    for o in list(old_scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.scenes.remove(old_scene)
before=set(bpy.data.objects);scene=bpy.data.scenes.new('Civic audit repair parts');original=bpy.context.window.scene;bpy.context.window.scene=scene
def clean_sheet(m):
    faces=[list(f.vertices) for f in m.polygons if f.area>1e-12];edges=defaultdict(list)
    for i,f in enumerate(faces):
        for a,b in zip(f,f[1:]+f[:1]):edges[tuple(sorted((a,b)))].append(i)
    adj=defaultdict(set)
    for fs in edges.values():
        for f in fs:adj[f].update(g for g in fs if g!=f)
    unseen=set(range(len(faces)));groups=[]
    while unseen:
        k=unseen.pop();group={k};todo=[k]
        while todo:
            f=todo.pop()
            for g in adj[f]&unseen:unseen.remove(g);group.add(g);todo.append(g)
        groups.append(group)
    largest=max(groups,key=lambda g:sum((m.vertices[faces[i][1]].co-m.vertices[faces[i][0]].co).cross(m.vertices[faces[i][2]].co-m.vertices[faces[i][0]].co).length for i in g))
    incident=defaultdict(set)
    for i in largest:
        for v in faces[i]:incident[v].add(i)
    verts=[];mapping={};splits=0
    for v,fs in incident.items():
        unseen=set(fs);nfans=0
        while unseen:
            f=unseen.pop();fan={f};todo=[f]
            while todo:
                a=todo.pop()
                for b in adj[a]&unseen:
                    if v in set(faces[a])&set(faces[b]) and any(v in e and a in ids and b in ids for e,ids in edges.items() if v in e):
                        unseen.remove(b);fan.add(b);todo.append(b)
            idx=len(verts);verts.append(tuple(m.vertices[v].co));nfans+=1
            for f in fan:mapping[(v,f)]=idx
        splits+=nfans-1
    final=[tuple(mapping[(v,f)] for v in faces[f]) for f in sorted(largest)]
    m.clear_geometry();m.from_pydata(verts,[],final);m.update()
    return {'removed_fragment_faces':len(faces)-len(largest),'split_point_contacts':splits}
names=['Satin black B pillar '+str(side) for side in [-1,1]]+['Tail lamp red outer cover '+str(side) for side in [-1,1]]
with bpy.data.libraries.load(str(SOURCE),link=False) as (a,b):b.objects=names
rows=[]
for o in b.objects:
    scene.collection.objects.link(o);o['audit_source_name']=o.name;o.name='Audit repair | '+o.name
    bpy.context.view_layer.update();matrix=o.matrix_world.copy();o.parent=None;o.matrix_world=matrix
    thickness=.0015 if 'pillar' in o.name else .0008
    o.modifiers.clear();o.data=o.data.copy()
    bm=bmesh.new();bm.from_mesh(o.data)
    before_bad=sum(len(e.link_faces)>2 for e in bm.edges)
    dead=[f for f in bm.faces if f.calc_area()<1e-14]
    if dead:bmesh.ops.delete(bm,geom=dead,context='FACES')
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0000001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
    o.data.calc_loop_triangles();before_tri=len(o.data.loop_triangles)
    mod=o.modifiers.new('Reduce thin outer surface before thickness','DECIMATE');mod.ratio=min(1,(180 if 'pillar' in o.name else 340)/before_tri);mod.use_collapse_triangulate=True
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    sheet_repairs=clean_sheet(o.data)
    mod=o.modifiers.new('Clean physical sheet thickness','SOLIDIFY');mod.thickness=thickness;mod.offset=-1;mod.use_quality_normals=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bm=bmesh.new();bm.from_mesh(o.data);bad=sum(len(e.link_faces)>2 for e in bm.edges);bound=sum(e.is_boundary for e in bm.edges);bm.free()
    o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
    for p in o.data.polygons:p.use_smooth=True
    o.data.calc_loop_triangles()
    rows.append({'part':o['audit_source_name'],'base_nonmanifold_edges':before_bad,'repaired_nonmanifold_edges':bad,'boundary_edges':bound,'triangles':len(o.data.loop_triangles),'sheet_repairs':sheet_repairs})
for o in set(bpy.data.objects)-before:
    if o not in b.objects:bpy.data.objects.remove(o,do_unlink=True)
bpy.context.window.scene=original
(WORK/'civic-bug-repair-parts.json').write_text(json.dumps(rows,indent=2))
result={'prepared':rows}
