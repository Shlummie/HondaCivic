from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
from mathutils.geometry import delaunay_2d_cdt

def inside(pt,poly):
    x,y=pt;c=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c

outer=[(.199*cos(2*pi*k/160),.199*sin(2*pi*k/160)) for k in range(160)]
holes=[]
for k in range(5):
    a=pi/2+pi/5+2*pi*k/5
    outline=[(.076,0),(.094,-.26),(.148,-.52),(.176,-.49),(.185,-.27),(.185,0),(.185,.27),(.176,.49),(.148,.52),(.094,.26)]
    holes.append([(p[0],p[1]) for p in smooth_points([(r*cos(a+da),r*sin(a+da),0) for r,da in outline],8,True)])
coords=[];edges=[]
for poly in [outer]+holes:
    st=len(coords);coords.extend(Vector(p) for p in poly);edges.extend((st+i,st+(i+1)%len(poly)) for i in range(len(poly)))
for j in range(17):
    r=.02+j*.010
    for k in range(72):
        p=(r*cos(2*pi*k/72),r*sin(2*pi*k/72))
        if not any(inside(p,h) for h in holes):coords.append(Vector(p))
cv,ce,cf,*_=delaunay_2d_cdt(coords,edges,[],0,.0000005,False)
faces=[f for f in cf if inside(sum((cv[i] for i in f),Vector((0,0)))/len(f),outer) and not any(inside(sum((cv[i] for i in f),Vector((0,0)))/len(f),h) for h in holes)]
used=sorted({i for f in faces for i in f});remap={idx:i for i,idx in enumerate(used)}
for label in ['FL','FR','RL','RR']:
    wheel=bpy.data.objects['Wheel '+label+' - 15 inch assembly'];axle=wheel.location.x;side=-1 if label[1]=='L' else 1
    for obj in list(wheel.children_recursive):
        if any(obj.name.startswith(p) for p in ['Factory broad spoke','Wheel hub','Honda centre cap','Centre cap rubber edge','Wheel H','Four lug bolt','Lug recess','OEM curved five-spoke casting','Hub casting back','Cast lug well','OEM lug nut']):bpy.data.objects.remove(obj,do_unlink=True)
    before=set(bpy.data.objects)
    v=[]
    for idx in used:
        x,z=cv[idx];r=math.hypot(x,z);d=.052+.031*(r/.199)**.70
        v.append((axle+x,side*(TRACK/2+d),WZ+z))
    fs=[tuple(remap[i] for i in f) for f in faces]
    face=mesh('OEM curved five-spoke casting '+label,v,fs,'Alloy','Wheels')
    sol=face.modifiers.new('Cast alloy thickness','SOLIDIFY');sol.thickness=.021;sol.offset=-1
    bevel(face,.0021,3)
    cylinder('Hub casting back '+label,(axle,side*(TRACK/2+.040),WZ),.071,.038,'Alloy','Wheels',axis=(0,side,0))
    cylinder('Honda centre cap '+label,(axle,side*(TRACK/2+.066),WZ),.030,.005,'Alloy','Wheels',axis=(0,side,0))
    emblem('Wheel H '+label,(axle,side*(TRACK/2+.070),WZ),.026,.030,(0,side,0),(-side,0,0),'Wheels')
    for k in range(4):
        a=pi/4+k*pi/2;x=axle+.050*cos(a);z=WZ+.050*sin(a)
        cylinder('Cast lug well '+label+' '+str(k),(x,side*(TRACK/2+.065),z),.011,.003,'Alloy recess','Wheels',axis=(0,side,0))
        cylinder('OEM lug nut '+label+' '+str(k),(x,side*(TRACK/2+.068),z),.0065,.009,'Chrome','Wheels',axis=(0,side,0),vertices=6)
    bpy.context.view_layer.update()
    for obj in set(bpy.data.objects)-before:
        world=obj.matrix_world.copy();obj.parent=wheel;obj.matrix_world=world

for obj in collection('Wheels').objects:
    if obj.name.startswith('OEM curved five-spoke casting'):
        side=-1 if obj.name.endswith('L') else 1
        bm=bmesh.new();bm.from_mesh(obj.data)
        if sum(f.normal.y for f in bm.faces)*side<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data);bm.free()
save()
result={'stage':'OEM spoke opening contour refined'}
