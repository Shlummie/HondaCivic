from pathlib import Path
exec(Path(r'work/civic_v6_common.py').read_text(),globals())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import delaunay_2d_cdt, barycentric_transform
from bisect import bisect_right
import numpy as np
import time
import faulthandler
trace_file=open(r'work/civic-v6-python-trace.txt','w')
faulthandler.dump_traceback_later(35,repeat=True,file=trace_file)
started=time.time()
def stage(name,**details):
    Path(r'work/civic-v6-stage.json').write_text(json.dumps({'stage':name,'elapsed_s':time.time()-started,**details}))
stage('starting')
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior']
body_names=['Formed body shell','Rear quarter and bumper formed skin','Rear deck and trunk crown','Headlamp aperture correction skin -1','Headlamp aperture correction skin 1']
roof_name='Continuous roof and A B C pillar shell'
XA=-1.16;XB=1.77;CUT=.800;YB=.800

# This source is made before the first edit, so subsequent refinement remains reproducible.
src=Path(r'work/civic-v6-edit-source.blend')
if not src.exists():
    bpy.data.libraries.write(str(src),set(root.children_recursive)|{root,bpy.data.objects['Reference roof envelope'],bpy.data.objects['Reference body surface']},fake_user=True,compress=True)
else:
    # Restore only geometry changed by this builder; unrelated scene work is retained.
    changing_prefixes=('Door side glass','Coupe rear quarter glass','Front windshield','Rear heated glass','Rear demister','Satin black B pillar','B pillar door-frame','Mirror sail panel','Parked wiper','Quarter glass inner belt')
    trim_names=[o.name for o in root.children_recursive if o.name.startswith(changing_prefixes)]
    restore_names=body_names+[roof_name]+trim_names
    previous={n:bpy.data.objects.get(n) for n in restore_names}
    if bpy.data.objects.get('Continuous exterior body shell'):
        bpy.data.objects.remove(bpy.data.objects['Continuous exterior body shell'],do_unlink=True)
    with bpy.data.libraries.load(str(src),link=False) as (a,b):b.objects=list(restore_names)
    for name,loaded in zip(restore_names,b.objects):
        current=previous[name]
        if current:
            current.data=loaded.data
            if name in body_names+[roof_name]:current.modifiers.clear()
            bpy.data.objects.remove(loaded,do_unlink=True)
        else:
            loaded.name=name;loaded.parent=root;collection('Body').objects.link(loaded)

def make_tree(obj):
    obj.data.calc_loop_triangles()
    return BVHTree.FromPolygons([v.co.copy() for v in obj.data.vertices],[tuple(t.vertices) for t in obj.data.loop_triangles],all_triangles=True)
base_trees=[make_tree(bpy.data.objects[n]) for n in body_names[:3]]
stage('source restored')
roofref=bpy.data.objects['Reference roof envelope'];roof_tree=make_tree(roofref)
bodyref=bpy.data.objects['Reference body surface'];body_tree=make_tree(bodyref)
bodyref.data.calc_loop_triangles();reftris=[tuple(t.vertices) for t in bodyref.data.loop_triangles]

def base_z(x,y):
    best=None
    for tree in base_trees:
        p,n,i,d=tree.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),3)
        if p is not None and (best is None or p.z>best):best=p.z
    return best if best is not None and best>.75 else body_top(x,y)

class Pchip:
    def __init__(self,x,y):
        self.x=np.asarray(x);self.y=np.asarray(y);h=np.diff(self.x);d=np.diff(self.y)/h;m=np.zeros(len(x))
        m[0]=d[0];m[-1]=d[-1]
        for i in range(1,len(x)-1):
            if d[i-1]*d[i]>0:
                w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
        self.m=m
    def __call__(self,x):
        if x<=self.x[0]:return float(self.y[0]+self.m[0]*(x-self.x[0]))
        if x>=self.x[-1]:return float(self.y[-1]+self.m[-1]*(x-self.x[-1]))
        i=bisect_right(self.x,x)-1;h=self.x[i+1]-self.x[i];t=(x-self.x[i])/h
        return float((2*t**3-3*t*t+1)*self.y[i]+(t**3-2*t*t+t)*h*self.m[i]+(-2*t**3+3*t*t)*self.y[i+1]+(t**3-t*t)*h*self.m[i+1])

rows={}
for v in roofref.data.vertices:
    if v.co.y>=-1e-7:rows.setdefault(round(v.co.x,7),[]).append((max(0,float(v.co.y)),float(v.co.z)))
roof_x=sorted(rows);profiles=[]
for x in roof_x:
    ps=sorted(set(rows[x]));profiles.append(Pchip([p[0] for p in ps],[p[1] for p in ps]))
def roof_z(x,y):
    i=max(0,min(len(roof_x)-2,bisect_right(roof_x,x)-1));t=(x-roof_x[i])/(roof_x[i+1]-roof_x[i])
    return lerp(profiles[i](abs(y)),profiles[i+1](abs(y)),t)
def smoothstep(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def height(x,y):
    b=base_z(x,y);r=roof_z(x,y);k=.025;d=r-b
    raised=max(0,d) if abs(d)>=k else (d+k)**2/(4*k)
    w=smoothstep((x-XA)/.115)*(1-smoothstep((x-1.47)/.24))
    return b+w*raised

# Remove solidify backing skins from the outer deck and rear body.
parts=[]
for name in body_names:
    obj=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(obj.data);bm.normal_update()
    discard=[]
    if name=='Rear quarter and bumper formed skin':
        discard=[f for f in bm.faces if f.normal.dot(Vector((max(0,f.calc_center_median().x-1.595),f.calc_center_median().y,0)))<.00001]
    elif name=='Rear deck and trunk crown':discard=[f for f in bm.faces if f.normal.z<.2]
    elif name.startswith('Headlamp aperture correction'):
        for f in bm.faces:
            p=f.calc_center_median();q,n,i,d=body_tree.find_nearest(p)
            if d>.00005 or f.normal.dot(n)<.8:discard.append(f)
    if discard:bmesh.ops.delete(bm,geom=discard,context='FACES')
    # Exact cut boundaries are reused as the new patch perimeter.
    if not name.startswith('Headlamp'):
        for co,no in [((XA,0,0),(1,0,0)),((XB,0,0),(1,0,0)),((0,YB,0),(0,1,0)),((0,-YB,0),(0,1,0)),((0,0,CUT),(0,0,1))]:
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=2e-7,plane_co=co,plane_no=no)
        dead=[f for f in bm.faces if XA-1e-7<f.calc_center_median().x<XB+1e-7 and abs(f.calc_center_median().y)<YB+1e-7 and f.calc_center_median().z>CUT+1e-7]
        bmesh.ops.delete(bm,geom=dead,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    parts.append((name,[v.co.copy() for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]))
    bm.free()

stage('old overlap stripped')

perimeter=[]
for name,verts,faces in parts:
    if name.startswith('Headlamp'):continue
    for p in verts:
        if abs(abs(p.y)-YB)<2e-6 and XA-2e-6<=p.x<=XB+2e-6 and p.z>CUT+2e-6:perimeter.append(p)
        elif (abs(p.x-XA)<2e-6 or abs(p.x-XB)<2e-6) and abs(p.y)<=YB+2e-6 and p.z>CUT+2e-6:perimeter.append(p)
front=sorted([p for p in perimeter if abs(p.x-XA)<2e-6],key=lambda p:p.y)
right=sorted([p for p in perimeter if abs(p.y-YB)<2e-6 and XA+2e-6<p.x<XB-2e-6],key=lambda p:p.x)
rear=sorted([p for p in perimeter if abs(p.x-XB)<2e-6],key=lambda p:-p.y)
left=sorted([p for p in perimeter if abs(p.y+YB)<2e-6 and XA+2e-6<p.x<XB-2e-6],key=lambda p:-p.x)
boundary=[]
for p in front+right+rear+left:
    if not boundary or (p-boundary[-1]).length>1e-6:boundary.append(p)
if (boundary[0]-boundary[-1]).length<1e-6:boundary.pop()
assert len(boundary)>100 and len(front)>5 and len(rear)>5,(len(boundary),len(front),len(rear))
outer=[Vector((p.x,p.y)) for p in boundary]
_polygon_cache={}
def inside(p,poly):
    key=id(poly)
    if key not in _polygon_cache:
        a=np.array(poly,dtype=float);b=np.roll(a,-1,axis=0);_polygon_cache[key]=(a[:,0],a[:,1],b[:,0],b[:,1])
    ax,ay,bx,by=_polygon_cache[key];x,y=p;m=(ay>y)!=(by>y)
    return bool(np.count_nonzero(x<ax[m]+(bx[m]-ax[m])*(y-ay[m])/(by[m]-ay[m]))%2)
hole_names=['Front windshield bonded black perimeter','Rear heated glass bonded black perimeter']+[n+' '+str(s) for s in [-1,1] for n in ['Door side glass bonded black reveal','Coupe rear quarter glass bonded black reveal']]
holes=[]
for name in hole_names:
    pts=[p.co for p in bpy.data.objects[name].data.splines[0].points]
    holes.append([Vector((p.x,p.y)) for p in pts])
coords=[];edges=[]
for loop in [outer]+holes:
    start=len(coords);coords.extend(loop);edges.extend((start+i,start+(i+1)%len(loop)) for i in range(len(loop)))
for x in np.arange(XA+.004,XB-.003,.011):
    for y in np.arange(-.843,.844,.009):
        p=Vector((float(x),float(y)))
        if inside(p,outer) and not any(inside(p,h) for h in holes):coords.append(p)
stage('triangulating',coordinates=len(coords),constraints=len(edges),perimeter=len(boundary))
cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,2e-7,False)
stage('triangulated',vertices=len(cv),faces=len(cf))
faces=[]
for f in cf:
    p=sum((cv[k] for k in f),Vector((0,0)))/len(f)
    if inside(p,outer) and not any(inside(p,h) for h in holes):faces.append(f)
used=sorted({k for f in faces for k in f});indices={k:i for i,k in enumerate(used)}
edge_kd=KDTree(len(boundary))
for i,p in enumerate(boundary):edge_kd.insert((p.x,p.y,0),i)
edge_kd.balance()
patchverts=[]
for k in used:
    x,y=cv[k];_,idx,d=edge_kd.find((x,y,0))
    z=boundary[idx].z if d<2e-6 else height(x,y)
    patchverts.append(Vector((x,y,z)))
parts.append(('new continuous upper body',patchverts,[tuple(indices[k] for k in f) for f in faces]))
stage('new surface projected',vertices=len(patchverts))

allverts=[];allfaces=[]
for name,verts,faces in parts:
    n=len(allverts);allverts.extend(verts);allfaces.extend(tuple(n+i for i in f) for f in faces)
data=bpy.data.meshes.new('Welded body with continuous roof and quarter transitions');data.from_pydata(allverts,[],allfaces);data.update()
bm=bmesh.new();bm.from_mesh(data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000012)
bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(data);bm.free()

# Make the old and new boundary sampling agree before welding all skin pieces.
bm=bmesh.new();bm.from_mesh(data);bm.verts.ensure_lookup_table();bm.verts.index_update()
bverts=list({v for e in bm.edges if e.is_boundary for v in e.verts});kd=KDTree(len(bverts))
for i,v in enumerate(bverts):kd.insert(v.co,i)
kd.balance();insertions={}
for e in bm.edges:
    if not e.is_boundary:continue
    a,b=e.verts;ab=b.co-a.co;length=ab.length
    if length<.00002:continue
    added=[]
    for co,idx,dist in kd.find_range((a.co+b.co)*.5,length*.5+.000025):
        v=bverts[idx]
        if v==a or v==b:continue
        t=(co-a.co).dot(ab)/(length*length)
        if 1e-5<t<1-1e-5 and (a.co+ab*t-co).length<.000025:added.append((t,v.index))
    if added:
        insertions[(a.index,b.index)]=[k for t,k in sorted(added)]
        insertions[(b.index,a.index)]=list(reversed(insertions[(a.index,b.index)]))
vs=[v.co.copy() for v in bm.verts];fs=[]
for f in bm.faces:
    ids=[v.index for v in f.verts];expanded=[]
    for a,b in zip(ids,ids[1:]+ids[:1]):expanded.append(a);expanded.extend(insertions.get((a,b),[]))
    fs.append(tuple(expanded))
bm.free()
stage('boundary samples conformed',edge_insertions=len(insertions)//2)
# Map shared boundary coordinates directly; preserve the already oriented faces.
# Re-running BMesh normal propagation on the inserted collinear border vertices
# stalls in this Blender build, so the second weld is performed explicitly.
kd=KDTree(len(vs))
for i,p in enumerate(vs):kd.insert(p,i)
kd.balance();representatives=list(range(len(vs)))
for i,p in enumerate(vs):
    for co,j,d in kd.find_range(p,.00003):
        if j<i:representatives[i]=min(representatives[i],representatives[j])
unique=sorted(set(representatives));remap={k:i for i,k in enumerate(unique)}
welded_faces=[]
for f in fs:
    mapped=list(dict.fromkeys(remap[representatives[k]] for k in f))
    if len(mapped)>=3:welded_faces.append(mapped)
data.clear_geometry();data.from_pydata([vs[k] for k in unique],[],welded_faces);data.validate();data.update()
stage('boundary welding completed',welded_vertices=len(vs)-len(unique))

for name in body_names+[roof_name]:
    obj=bpy.data.objects.get(name)
    if obj:bpy.data.objects.remove(obj,do_unlink=True)
obj=bpy.data.objects.new('Continuous exterior body shell',data);collection('Body').objects.link(obj);obj.parent=root;data.materials.append(material('Paint'))
for p in data.polygons:p.use_smooth=True
stage('unified body linked')

# Fit existing glazing and trim to the smooth envelope while retaining their original recess.
adjusted=[]
prefixes=('Door side glass','Coupe rear quarter glass','Front windshield','Rear heated glass','Rear demister','Satin black B pillar','B pillar door-frame','Mirror sail panel','Parked wiper','Quarter glass inner belt')
for o in list(root.children_recursive):
    if not o.name.startswith(prefixes):continue
    stage('fitting glazing',object=o.name)
    def move(co):
        p,n,i,d=roof_tree.ray_cast(Vector((co.x,co.y,3)),Vector((0,0,-1)),3)
        if p is not None and XA<co.x<XB and co.z>.88:
            co.z+=height(co.x,co.y)-p.z
    if o.type=='MESH':
        if 'v6_baseline' not in o:
            o['v6_baseline']=True
            o.data=o.data.copy()
        for v in o.data.vertices:move(v.co)
        o.data.update()
    elif o.type=='CURVE':
        for spl in o.data.splines:
            for p in spl.points:
                co=Vector(p.co[:3]);move(co);p.co=(*co,1)
    adjusted.append(o.name)

# Transfer the original body's smooth normals below the new patch, blending into the new surface.
stage('glazing fitted')
normals=[]
for v in data.vertices:
    co=v.co;nn=v.normal.copy()
    if co.z>CUT+.0001 and XA+.0001<co.x<XB-.0001 and abs(co.y)<YB+.00001:
        h=.006
        dx=(height(co.x+h,co.y)-height(co.x-h,co.y))/(2*h)
        dy=(height(co.x,co.y+h)-height(co.x,co.y-h))/(2*h)
        nn=Vector((-dx,-dy,1)).normalized()
    elif co.x<1.59:
        p,n,idx,d=body_tree.find_nearest(co)
        if idx is not None and d<.002:
            a,b,c=[bodyref.data.vertices[k] for k in reftris[idx]]
            nn=barycentric_transform(p,a.co,b.co,c.co,a.normal,b.normal,c.normal).normalized()
    normals.append(tuple(nn))
data.normals_split_custom_set_from_vertices(normals)
stage('normals completed')
obj['construction']='Connected upper body surface replaces overlapping roof and quarter skins; cut boundaries are shared and welded.'
root['revision']='6 - continuous welded exterior body'
root['accuracy']='Photo reconstruction at full scale; component contours remain approximate.'
save()
report={'source_parts_replaced':body_names+[roof_name],'body_vertices':len(data.vertices),'body_faces':len(data.polygons),'patch_vertices':len(patchverts),'patch_faces':len(faces),'boundary_samples':len(boundary),'perimeter_loop':[tuple(p) for p in boundary],'conformed_boundary_edges':len(insertions)//2,'adjusted_glazing_trim':adjusted,'elapsed_s':time.time()-started}
Path(r'work/civic-v6-build-report.json').write_text(json.dumps(report,indent=2))
result={k:v for k,v in report.items() if k!='perimeter_loop'}
faulthandler.cancel_dump_traceback_later()
trace_file.close()
