from pathlib import Path
exec(Path(r'work/civic_v7_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt,barycentric_transform
import numpy as np
work=Path(r'work')
obj=bpy.data.objects['Continuous exterior body shell'];m=obj.data
assert not obj.get('v7_grille_aperture'),'Grille body already rebuilt'
m.calc_loop_triangles();ov=[v.co.copy() for v in m.vertices];ot=[tuple(t.vertices) for t in m.loop_triangles]
on=[n.vector.copy() for n in m.corner_normals];otn=[tuple(on[k] for k in t.loops) for t in m.loop_triangles]
oldtree=BVHTree.FromPolygons(ov,ot,all_triangles=True)
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles()
rv=[v.co.copy() for v in ref.data.vertices];rt=[tuple(t.vertices) for t in ref.data.loop_triangles]
rn=[v.normal.copy() for v in ref.data.vertices]
tree=BVHTree.FromPolygons(rv,rt,all_triangles=True)
def front(p):
    q,n,i,d=tree.ray_cast(Vector((-4,p[0],p[1])),Vector((1,0,0)),3)
    assert q is not None,('front projection miss',list(p))
    return q
Y=.500;Z0=.599;Z1=.813;X=-1.90
bm=bmesh.new();bm.from_mesh(m)
for co,no in [((0,-Y,0),(0,1,0)),((0,Y,0),(0,1,0)),((0,0,Z0),(0,0,1)),((0,0,Z1),(0,0,1))]:
    local=[f for f in bm.faces if any(v.co.x<X+.001 for v in f.verts)]
    geom=set(local)
    for f in local:geom.update(f.edges);geom.update(f.verts)
    bmesh.ops.bisect_plane(bm,geom=list(geom),dist=1e-7,plane_co=co,plane_no=no)
dead=[f for f in bm.faces if (lambda p:p.x<X and abs(p.y)<Y+1e-7 and Z0-1e-7<p.z<Z1+1e-7)(f.calc_center_median())]
for f in bm.faces:
    p=f.calc_center_median()
    if any(v.co.x<X for v in f.verts) and abs(p.y)<Y+1e-7 and Z0-1e-7<p.z<Z1+1e-7:
        q,n,i,d=tree.find_nearest(p)
        if d>.002:dead.append(f)
dead=list(set(dead))
bmesh.ops.delete(bm,geom=dead,context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.verts.ensure_lookup_table();bm.verts.index_update()
vs=[v.co.copy() for v in bm.verts];fs=[tuple(v.index for v in f.verts) for f in bm.faces]
boundary={}
for e in bm.edges:
    if not e.is_boundary:continue
    for v in e.verts:
        p=v.co
        if p.x<X and abs(p.y)<=Y+2e-6 and Z0-2e-6<=p.z<=Z1+2e-6 and min(abs(abs(p.y)-Y),abs(p.z-Z0),abs(p.z-Z1))<2e-6:
            if abs(p.x-front((p.y,p.z)).x)<.0005:boundary[(round(p.y,6),round(p.z,6))]=p.copy()
bm.free()
for yz in [(-Y,Z0),(Y,Z0),(Y,Z1),(-Y,Z1)]:
    boundary.setdefault(tuple(round(a,6) for a in yz),front(yz))
pts=list(boundary.values())
outer3=(sorted([p for p in pts if abs(p.z-Z0)<2e-6],key=lambda p:p.y)+
        sorted([p for p in pts if abs(p.y-Y)<2e-6 and p.z>Z0+2e-6],key=lambda p:p.z)+
        sorted([p for p in pts if abs(p.z-Z1)<2e-6 and p.y<Y-2e-6],key=lambda p:-p.y)+
        sorted([p for p in pts if abs(p.y+Y)<2e-6 and Z0+2e-6<p.z<Z1-2e-6],key=lambda p:-p.z))
outer=[Vector((p.y,p.z)) for p in outer3]
assert len(outer)>30,len(outer)
# Rounded factory U-shape; densely sample the straight hood edge without spline overshoot.
raw=[(-.397,.751),(-.380,.713),(-.353,.666),(-.329,.642),(-.297,.630),(-.230,.622),(0,.619),(.230,.622),(.297,.630),(.329,.642),(.353,.666),(.380,.713),(.397,.751)]
lower=[Vector((p[1],p[2])) for p in smooth_points([(0,y,z) for y,z in raw],7,False)]
grille=lower+[Vector((.397-.794*i/80,.751)) for i in range(1,80)]
head=json.loads((work/'civic-v5-head-design.json').read_text())['outline_yz']
holes=[grille]+[[Vector((s*y,z)) for y,z in head] for s in [-1,1]]
coords=list(outer);edges=[(i,(i+1)%len(outer)) for i in range(len(outer))]
for loop in holes:
    k=len(coords);coords.extend(loop);edges.extend((k+i,k+(i+1)%len(loop)) for i in range(len(loop)))
for y in np.arange(-Y+.004,Y,.008):
    for z in np.arange(Z0+.004,Z1,.005):
        p=Vector((float(y),float(z)))
        if not any(inpoly(p,h) for h in holes):coords.append(p)
cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,2e-7,False)
faces=[]
for f in cf:
    p=sum((cv[k] for k in f),Vector((0,0)))/len(f)
    if inpoly(p,outer) and not any(inpoly(p,h) for h in holes):faces.append(f)
kd=KDTree(len(outer3))
for i,p in enumerate(outer3):kd.insert((p.y,p.z,0),i)
kd.balance();used=sorted({k for f in faces for k in f});ids={k:len(vs)+i for i,k in enumerate(used)}
for k in used:
    yz=cv[k];_,idx,d=kd.find((yz.x,yz.y,0))
    vs.append(outer3[idx].copy() if d<2e-6 else front(yz))
for f in faces:
    ids3=[ids[k] for k in f]
    a,b,c=[vs[k] for k in ids3[:3]]
    fs.append(ids3 if (b-a).cross(c-a).x<0 else list(reversed(ids3)))
# Use the previously verified explicit weld and boundary conformity helpers.
src=(work/'civic_v6_finish_body.py').read_text()
helpers=src[src.index('def weld('):src.index('# Discard the tiny disconnected remnants')]
exec(helpers,globals())
m.clear_geometry();m.from_pydata(vs,[],fs);m.validate();m.update()
normals=[]
for v in m.vertices:
    p=v.co
    if p.x<X and abs(p.y)<Y-1e-6 and Z0+1e-6<p.z<Z1-1e-6:
        q,n,i,d=tree.find_nearest(p);a,b,c=[rv[k] for k in rt[i]]
        n=barycentric_transform(q,a,b,c,*[rn[k] for k in rt[i]]).normalized()
    else:
        q,n,i,d=oldtree.find_nearest(p)
        if i is not None:n=barycentric_transform(q,*[ov[k] for k in ot[i]],*otn[i]).normalized()
    normals.append(tuple(n))
for p in m.polygons:p.use_smooth=True
m.normals_split_custom_set_from_vertices(normals)
obj['v7_grille_aperture']='Front nasal skin rebuilt and welded around the grille and existing headlamp openings.'
(work/'civic-v7-grille-design.json').write_text(json.dumps({'grille_yz':[list(p) for p in grille],'outer_boundary_vertices':len(outer),'front_patch_faces':len(faces),'removed_old_faces':len(dead),'patch_bounds':{'x_max':X,'y_abs_max':Y,'z_min':Z0,'z_max':Z1}},indent=2))
save()
result={'body_vertices':len(m.vertices),'body_faces':len(m.polygons),'patch_faces':len(faces),'border_samples':len(outer)}
