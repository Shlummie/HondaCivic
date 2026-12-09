from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt,barycentric_transform
import numpy as np
obj=bpy.data.objects['Continuous exterior body shell'];m=obj.data
backup=Path(r'work/civic-v6-upperbody-checkpoint.blend')
if not backup.exists():bpy.data.libraries.write(str(backup),{obj},fake_user=True,compress=True)
m.calc_loop_triangles();oldverts=[v.co.copy() for v in m.vertices];oldtris=[tuple(t.vertices) for t in m.loop_triangles];oldnormals=[v.vector.copy() for v in m.corner_normals]
oldtree=BVHTree.FromPolygons(oldverts,oldtris,all_triangles=True)
oldtri_normals=[tuple(oldnormals[k] for k in t.loops) for t in m.loop_triangles]
ref=bpy.data.objects['Reference body surface'];ref.data.calc_loop_triangles();reftree=BVHTree.FromPolygons([v.co.copy() for v in ref.data.vertices],[tuple(t.vertices) for t in ref.data.loop_triangles],all_triangles=True)
X0=1.47;X1=1.84;Z0=.600;Y0=.800
bm=bmesh.new();bm.from_mesh(m);bm.normal_update()
for co,no in [((X0,0,0),(1,0,0)),((X1,0,0),(1,0,0)),((0,Y0,0),(0,1,0)),((0,-Y0,0),(0,1,0)),((0,0,Z0),(0,0,1))]:
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=co,plane_no=no)
dead=[f for f in bm.faces if X0-1e-7<f.calc_center_median().x<X1+1e-7 and abs(f.calc_center_median().y)>Y0-1e-7 and f.calc_center_median().z>Z0-1e-7]
# The previous headlight aperture Boolean left interior wall faces attached to
# the correction skin. Keep only the outward body sheet in this local region.
for f in bm.faces:
    p=f.calc_center_median()
    if -2.19<p.x<-1.46 and .36<abs(p.y)<.82 and .59<p.z<.85:
        q,n,i,d=reftree.find_nearest(p)
        if d>.00012 or f.normal.dot(n)<.65:dead.append(f)
bmesh.ops.delete(bm,geom=list(set(dead)),context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.verts.ensure_lookup_table();bm.verts.index_update()
vs=[v.co.copy() for v in bm.verts];fs=[tuple(v.index for v in f.verts) for f in bm.faces]
boundaries=[]
for side in [-1,1]:
    points=[]
    for e in bm.edges:
        if not e.is_boundary:continue
        for v in e.verts:
            p=v.co
            if not X0-2e-6<=p.x<=X1+2e-6 or side*p.y<Y0-2e-6 or p.z<Z0-2e-6:continue
            if min(abs(p.x-X0),abs(p.x-X1),abs(p.z-Z0),abs(side*p.y-Y0))<2e-6:points.append(p.copy())
    uniq={tuple(round(c,6) for c in p):p for p in points};points=list(uniq.values())
    bottom=sorted([p for p in points if abs(p.z-Z0)<2e-6],key=lambda p:p.x)
    right=sorted([p for p in points if abs(p.x-X1)<2e-6 and p.z>Z0+2e-6],key=lambda p:p.z)
    top=sorted([p for p in points if abs(side*p.y-Y0)<2e-6 and X0+2e-6<p.x<X1-2e-6],key=lambda p:-p.x)
    left=sorted([p for p in points if abs(p.x-X0)<2e-6 and p.z>Z0+2e-6],key=lambda p:-p.z)
    loop=[]
    for p in bottom+right+top+left:
        if not loop or (p-loop[-1]).length>1e-6:loop.append(p)
    if (loop[0]-loop[-1]).length<1e-6:loop.pop()
    assert len(loop)>25,(side,len(loop))
    boundaries.append((side,loop))
bm.free()

def side_y(x,z,side):
    p,n,i,d=oldtree.ray_cast(Vector((x,side*2,z)),Vector((0,-side,0)),2)
    return abs(p.y) if p is not None else None

def smoothstep(t):t=max(0,min(1,t));return t*t*(3-2*t)

patch_ids=[]
for side,loop in boundaries:
    outer=[Vector((p.x,p.z)) for p in loop];a=np.array(outer);b=np.roll(a,-1,axis=0)
    def inside(x,z):
        mask=(a[:,1]>z)!=(b[:,1]>z)
        return bool(np.count_nonzero(x<a[mask,0]+(b[mask,0]-a[mask,0])*(z-a[mask,1])/(b[mask,1]-a[mask,1]))%2)
    coords=list(outer);edges=[(i,(i+1)%len(outer)) for i in range(len(outer))]
    for x in np.arange(X0+.003,X1,.006):
        for z in np.arange(Z0+.003,1.03,.006):
            if inside(x,z):coords.append(Vector((x,z)))
    cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,2e-7,False)
    faces=[f for f in cf if inside(*sum((cv[k] for k in f),Vector((0,0)))/len(f))]
    used=sorted({i for f in faces for i in f});ids={k:len(vs)+i for i,k in enumerate(used)}
    kd=KDTree(len(loop))
    for i,p in enumerate(loop):kd.insert((p.x,p.z,0),i)
    kd.balance()
    for k in used:
        x,z=cv[k];_,idx,dist=kd.find((x,z,0))
        if dist<2e-6:y=abs(loop[idx].y)
        else:
            base=side_y(x,z,side)
            assert base is not None,(x,z)
            samples=[]
            for dx,w in [(-.024,1),(-.012,2),(0,3),(.012,2),(.024,1)]:
                v=side_y(x+dx,z,side)
                if v is not None:samples.append((v,w))
            sm=sum(v*w for v,w in samples)/sum(w for v,w in samples)
            weight=smoothstep((x-X0)/.045)*smoothstep((X1-x)/.045)*smoothstep((z-Z0)/.045)*smoothstep((base-Y0)/.028)
            y=base+(sm-base)*weight
        patch_ids.append(len(vs));vs.append(Vector((x,side*y,z)))
    fs.extend(tuple(ids[k] for k in (f if side<0 else reversed(f))) for f in faces)

# A coordinate weld and boundary-edge conformity produce a shared mesh border.
def weld(vertices,faces,epsilon):
    kd=KDTree(len(vertices))
    for i,p in enumerate(vertices):kd.insert(p,i)
    kd.balance();rep=list(range(len(vertices)))
    for i,p in enumerate(vertices):
        for co,j,d in kd.find_range(p,epsilon):
            if j<i:rep[i]=min(rep[i],rep[j])
    unique=sorted(set(rep));remap={k:i for i,k in enumerate(unique)};out=[];seen=set()
    for f in faces:
        ids=list(dict.fromkeys(remap[rep[i]] for i in f));key=tuple(sorted(ids))
        if len(ids)>=3 and key not in seen:out.append(ids);seen.add(key)
    return [vertices[k] for k in unique],out
vs,fs=weld(vs,fs,.000025)
m.clear_geometry();m.from_pydata(vs,[],fs);m.validate();m.update()
bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bm.verts.index_update()
bound=list({v for e in bm.edges if e.is_boundary for v in e.verts});kd=KDTree(len(bound))
for i,v in enumerate(bound):kd.insert(v.co,i)
kd.balance();ins={}
for e in bm.edges:
    if not e.is_boundary:continue
    a,b=e.verts;ab=b.co-a.co;length=ab.length
    if length<.00005:continue
    extra=[]
    for co,j,d in kd.find_range((a.co+b.co)*.5,length*.5+.000025):
        v=bound[j]
        if v in e.verts:continue
        t=(co-a.co).dot(ab)/(length*length)
        if 1e-5<t<1-1e-5 and (a.co+ab*t-co).length<.000025:extra.append((t,v.index))
    if extra:ins[(a.index,b.index)]=[i for t,i in sorted(extra)];ins[(b.index,a.index)]=list(reversed(ins[(a.index,b.index)]))
vs=[v.co.copy() for v in bm.verts];fs=[]
for f in bm.faces:
    ids=[v.index for v in f.verts];expanded=[]
    for a,b in zip(ids,ids[1:]+ids[:1]):expanded.append(a);expanded.extend(ins.get((a,b),[]))
    fs.append(expanded)
bm.free();vs,fs=weld(vs,fs,.00003)
# Discard the tiny disconnected remnants of the old solidified rear cap.
adj=[set() for _ in vs]
for f in fs:
    for a,b in zip(f,f[1:]+f[:1]):adj[a].add(b);adj[b].add(a)
groups=[];visited=set()
for i in range(len(vs)):
    if i in visited:continue
    q=[i];g={i};visited.add(i)
    while q:
        k=q.pop()
        for j in adj[k]:
            if j not in visited:visited.add(j);g.add(j);q.append(j)
    groups.append(g)
keep=max(groups,key=len);kept=sorted(keep);remap={k:i for i,k in enumerate(kept)}
fs=[tuple(remap[k] for k in f) for f in fs if f[0] in keep];vs=[vs[k] for k in kept]
m.clear_geometry();m.from_pydata(vs,[],fs);m.validate();m.update()
# Preserve the upper-body normals and recalculate the newly modeled side bands.
normals=[]
for v in m.vertices:
    p=v.co;n=v.normal.copy()
    if not (X0+1e-5<p.x<X1-1e-5 and abs(p.y)>Y0+1e-5 and p.z>Z0+1e-5):
        q,qn,i,d=oldtree.find_nearest(p)
        if i is not None and d<.0001:
            a,b,c=[oldverts[k] for k in oldtris[i]]
            n=barycentric_transform(q,a,b,c,*oldtri_normals[i]).normalized()
    if abs(p.y)>.79 and n.y*p.y<0:n=-n
    normals.append(tuple(n))
for f in m.polygons:f.use_smooth=True
m.normals_split_custom_set_from_vertices(normals)
obj['rear_transition']='Connected side bands replace the folded rear-deck edge at the quarter-panel join.'
save()
result={'vertices':len(m.vertices),'faces':len(m.polygons),'removed_small_components':sorted(len(g) for g in groups if g is not keep),'side_patch_boundaries':[len(p) for s,p in boundaries]}
