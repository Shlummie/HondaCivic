import bpy,bmesh,json,math,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from collections import defaultdict
work=Path(r'work')
exec((work/'civic_optimize_budget.py').read_text(),globals())
info=json.loads((work/'civic-optimize-inspection.json').read_text())
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
col=bpy.data.collections['Civic.Optimized.LOD0'];root=bpy.data.objects['Civic 2004 - Optimized LOD0']
def count(m):m.calc_loop_triangles();return len(m.loop_triangles)
def rdp(points,eps):
    if len(points)<3:return points
    a=points[0];b=points[-1];ab=b-a;den=ab.length_squared
    distances=[(p-(a+ab*max(0,min(1,(p-a).dot(ab)/den)))).length if den>1e-15 else (p-a).length for p in points[1:-1]]
    d=max(distances)
    if d<=eps:return [a,b]
    k=1+distances.index(d)
    return rdp(points[:k+1],eps)[:-1]+rdp(points[k:],eps)
def thin_curve(data,eps):
    for sp in list(data.splines):
        if sp.type!='POLY':continue
        pts=[Vector(p.co[:3]) for p in sp.points]
        cyclic=sp.use_cyclic_u
        if cyclic:
            k=max(range(1,len(pts)),key=lambda i:(pts[i]-pts[0]).length_squared)
            newpts=rdp(pts[:k+1],eps)[:-1]+rdp(pts[k:]+pts[:1],eps)[:-1]
        else:newpts=rdp(pts,eps)
        if len(newpts)<2:continue
        data.splines.remove(sp);ns=data.splines.new('POLY');ns.points.add(len(newpts)-1);ns.use_cyclic_u=cyclic
        for p,q in zip(ns.points,newpts):p.co=(*q,1)
def material_signature(mat):
    if not mat or not mat.use_nodes:return None
    records=[]
    for n in mat.node_tree.nodes:
        vals=[]
        for s in n.inputs:
            if not hasattr(s,'default_value'):continue
            v=s.default_value
            if isinstance(v,(float,int,str,bool)):vals.append((s.name,round(v,7) if isinstance(v,float) else v))
            else:
                try:vals.append((s.name,tuple(round(float(t),7) for t in v)))
                except:pass
        records.append((n.bl_idname,n.name,vals))
    return repr((records,[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in mat.node_tree.links]))
canon={};rows=[];start=time.time()
for idx,entry in enumerate(info['objects']):
    name=entry['name']
    if bpy.data.objects.get('LOD0 | '+name):continue
    src=bpy.data.objects[name];tmp=src.copy();tmp.data=src.data.copy();tmp.name='Optimization temporary';col.objects.link(tmp);tmp.parent=None;tmp.matrix_world=src.matrix_world.copy()
    if src.type in {'CURVE','FONT'}:
        tmp.data.resolution_u=2;tmp.data.render_resolution_u=2;tmp.data.bevel_resolution=0
        if src.type=='FONT':tmp.data.bevel_depth=0;tmp.data.extrude=0
        else:
            eps=.00045
            if entry['collections'][0] in ['Civic.Underbody','Civic.Wheels']:eps=.0009
            if any(k in name for k in ['perimeter','seam','shut line','glass','Honda emblem']):eps=.00022
            thin_curve(tmp.data,eps)
    for mod in tmp.modifiers:
        if mod.type=='BEVEL':mod.segments=1
        if mod.type=='SUBSURF':mod.levels=min(mod.levels,1);mod.render_levels=min(mod.render_levels,1)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    data=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    bpy.data.objects.remove(tmp,do_unlink=True)
    obj=bpy.data.objects.new('LOD0 | '+name,data);col.objects.link(obj);obj.matrix_world=src.matrix_world.copy()
    wid=wheel_id(name);parent=bpy.data.objects['LOD0 - Wheel '+wid] if wid else root
    mw=obj.matrix_world.copy();obj.parent=parent;obj.matrix_world=mw
    for prop in ['visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow']:
        if hasattr(src,prop):setattr(obj,prop,getattr(src,prop))
    obj['source_name']=name;obj['source_category']=entry['collections'][0];obj['source_triangles']=entry['triangles']
    for i,mt in enumerate(data.materials):
        key=material_signature(mt)
        if key in canon:data.materials[i]=canon[key]
        else:canon[key]=mt
    pre=count(data);target=min(pre,budget(entry));locked=0
    # Exact aperture vertices are excluded from collapse so glazing and trims keep their joins.
    lock_boundaries=name=='Continuous exterior body shell'
    if lock_boundaries:
        bm=bmesh.new();bm.from_mesh(data);bm.verts.ensure_lookup_table();bm.verts.index_update()
        locks={v.index for e in bm.edges if e.is_boundary for v in e.verts};bm.free()
        vg=obj.vertex_groups.new(name='Simplifiable interior vertices')
        ids=[i for i in range(len(data.vertices)) if i not in locks]
        vg.add(ids,1.0,'REPLACE');locked=len(locks)
    # Cache the smooth authored normals before reducing dense body and optical surfaces.
    transfer=name=='Continuous exterior body shell' or src.type=='MESH' and (data.has_custom_normals or 'tire' in name.lower() or 'mirror' in name.lower())
    if transfer:
        data.calc_loop_triangles();ov=[v.co.copy() for v in data.vertices];ot=[tuple(t.vertices) for t in data.loop_triangles]
        cn=[n.vector.copy() for n in data.corner_normals];on=[tuple(cn[i] for i in t.loops) for t in data.loop_triangles]
        tree=BVHTree.FromPolygons(ov,ot,all_triangles=True)
    if pre>target+4:
        mod=obj.modifiers.new('Geometry budget','DECIMATE');mod.decimate_type='COLLAPSE';mod.ratio=target/pre;mod.use_collapse_triangulate=True
        if lock_boundaries:mod.vertex_group=vg.name;mod.vertex_group_factor=1
        bpy.context.view_layer.objects.active=obj;obj.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name);obj.select_set(False)
        if transfer:
            normals=[]
            for v in obj.data.vertices:
                q,n,i,d=tree.find_nearest(v.co)
                n=barycentric_transform(q,*[ov[k] for k in ot[i]],*on[i]).normalized()
                normals.append(tuple(n))
            obj.data.normals_split_custom_set_from_vertices(normals)
    obj.vertex_groups.clear()
    after=count(obj.data);obj['optimized_triangles']=after
    rows.append({'name':name,'category':entry['collections'][0],'before':entry['triangles'],'preprocessed':pre,'target':target,'after':after,'locked_boundary_vertices':locked})
    if idx%20==0 or idx==len(info['objects'])-1:
        (work/'civic-optimize-build-progress.json').write_text(json.dumps({'completed':idx+1,'total':len(info['objects']),'last':name,'triangles_so_far':sum(r['after'] for r in rows),'seconds':time.time()-start}))
totals=defaultdict(int)
for row in rows:totals[row['category']]+=row['after']
result={'triangles':sum(r['after'] for r in rows),'source_triangles':info['total_triangles'],'parts':len(rows),'categories':dict(totals),'material_count':len(canon),'seconds':time.time()-start}
(work/'civic-optimize-build-report.json').write_text(json.dumps({'summary':result,'parts':rows},indent=2))
bpy.data.libraries.write(str(work/'civic-optimized-unmerged.blend'),{scene},fake_user=True,compress=True)
