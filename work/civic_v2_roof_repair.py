from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
from mathutils.geometry import delaunay_2d_cdt
ref=bpy.data.objects['Reference roof envelope']
roof=bpy.data.objects['Continuous roof and A B C pillar shell']
rows={}
for v in ref.data.vertices:rows.setdefault(round(v.co.x,7),[]).append(v.co.copy())
xs=sorted(rows)
lower=[(x,min(p.z for p in rows[x])) for x in xs]
upper=[(x,max(p.z for p in rows[x])) for x in reversed(xs)]
outer=lower+upper

def clip_positive_y(poly):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ina=a.y>=0;inb=b.y>=0
        if ina:out.append(a)
        if ina!=inb:
            t=-a.y/(b.y-a.y);p=a.lerp(b,t);out.append(Vector(roof_project(p.x,0,0)))
    dense=[]
    for a,b in zip(out,out[1:]+out[:1]):
        dense.append(a)
        if abs(a.y)<.00001 and abs(b.y)<.00001 and abs(a.x-b.x)>.012:
            for k in range(1,101):dense.append(Vector(roof_project(lerp(a.x,b.x,k/101),0,0)))
    return [(p.x,p.z) for p in dense]

holes=[]
for name in ['Door side glass bonded black reveal 1','Coupe rear quarter glass bonded black reveal 1']:
    poly=[Vector(p.co[:3]) for p in bpy.data.objects[name].data.splines[0].points]
    holes.append([(p.x,p.z) for p in poly])
for name in ['Front windshield bonded black perimeter','Rear heated glass bonded black perimeter','Moonroof seal']:
    points=[Vector(p.co[:3]) for p in bpy.data.objects[name].data.splines[0].points]
    points=[Vector(roof_project(p.x,p.y,0)) for p in points]
    holes.append(clip_positive_y(points))

def inside(pt,poly):
    x,y=pt;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c

coords=[];edges=[]
for poly in [outer]+holes:
    start=len(coords);coords.extend(Vector(p) for p in poly)
    edges.extend((start+i,start+(i+1)%len(poly)) for i in range(len(poly)))
for i in range(180):
    x=lerp(xs[0]+.0001,xs[-1]-.0001,i/179)
    for j in range(51):
        z=lerp(.875,1.400,j/50)
        if inside((x,z),outer) and not any(inside((x,z),p) for p in holes):coords.append(Vector((x,z)))
cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,.000002,False)
faces=[]
for face in cf:
    centre=sum((cv[i] for i in face),Vector((0,0)))/len(face)
    if inside(centre,outer) and not any(inside(centre,p) for p in holes):faces.append(face)
used=sorted({i for f in faces for i in f});indices={idx:i for i,idx in enumerate(used)}
verts=[];misses=[]
for side in [-1,1]:
    for idx in used:
        x,z=cv[idx];x=max(xs[0]+.0000002,min(xs[-1]-.0000002,x))
        top=Vector(roof_project(x,0,0)).z
        if abs(z-top)<.000006:verts.append((x,0,top));continue
        ok,p,n,i=ref.ray_cast(Vector((x,side*3,z)),Vector((0,-side,0)))
        if not ok:
            ok,p,n,i=ref.ray_cast(Vector((x,side*3,z+.000008)),Vector((0,-side,0)))
        if not ok:misses.append((x,z));raise ValueError('Roof CDT projection failed '+str((x,z)))
        verts.append(tuple(p))
n=len(used)
mapped=[[indices[i] for i in f] for f in faces]
newfaces=mapped+[tuple(n+i for i in reversed(f)) for f in mapped]
data=bpy.data.meshes.new('Window-bounded continuous roof mesh');data.from_pydata(verts,[],newfaces);data.update()
bm=bmesh.new();bm.from_mesh(data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free()
roof.data=data;roof.modifiers.clear();data.materials.append(material('Paint'))
for p in data.polygons:p.use_smooth=True
normals=roof.modifiers.new('Envelope surface normals','DATA_TRANSFER')
normals.object=ref;normals.use_loop_data=True;normals.data_types_loops={'CUSTOM_NORMAL'};normals.loop_mapping='POLYINTERP_NEAREST'
sol=roof.modifiers.new('Pressed roof sheet metal','SOLIDIFY');sol.thickness=.004;sol.offset=-1
assert len(data.polygons)>1000
save()
result={'stage':'roof restored with constrained triangulation','roof_vertices':len(data.vertices),'roof_faces':len(data.polygons),'projection_misses':len(misses)}
