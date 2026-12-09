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
    outline=[(.080,0),(.097,-.24),(.149,-.44),(.173,-.40),(.181,-.24),(.181,0),(.181,.24),(.173,.40),(.149,.44),(.097,.24)]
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
        if any(obj.name.startswith(p) for p in ['Factory broad spoke','Wheel hub','Honda centre cap','Centre cap rubber edge','Wheel H','Four lug bolt','Lug recess']):bpy.data.objects.remove(obj,do_unlink=True)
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

for side in [-1,1]:
    sail=[cabin_project(x,z,side,.003) for x,z in [(-.870,.947),(-.722,1.056),(-.636,.952)]]
    patch('Mirror sail panel '+str(side),sail,'Black trim','Trim',rings=8)
    cube('Mirror mount '+str(side),(-.788,side*.806,.991),(.080,.132,.044),'Black trim',.016,'Trim')
    v=[];f=[];segments=64
    sections=[(.774,-.771,1.017,.039,.024),(.815,-.776,1.020,.112,.050),(.930,-.775,1.019,.128,.052),(.976,-.782,1.018,.101,.045),(.990,-.788,1.016,.055,.031),(.995,-.788,1.016,.004,.003)]
    for yy,xx,zz,rx,rz in sections:
        for k in range(segments):
            a=2*pi*k/segments
            v.append((xx+rx*math.copysign(abs(cos(a))**.8,cos(a)),side*yy,zz+rz*math.copysign(abs(sin(a))**.92,sin(a))))
    for j in range(len(sections)-1):f.extend((j*segments+k,j*segments+(k+1)%segments,(j+1)*segments+(k+1)%segments,(j+1)*segments+k) for k in range(segments))
    f.extend([tuple(range(segments-1,-1,-1)),tuple((len(sections)-1)*segments+k for k in range(segments))])
    housing=mesh('Stock mirror molded shell '+str(side),v,f,'Paint','Trim')
    housing.data.materials.append(material('Black trim'))
    for p in housing.data.polygons:
        if p.center.z<.985:p.material_index=1
    outline=[]
    yz=[(.824,.989),(.835,1.052),(.922,1.058),(.970,1.035),(.970,.994),(.901,.982)]
    def mirror_surface(y,z):return (-.644-.025*((abs(y)-.892)/.085)**2-.018*((z-1.021)/.052)**2,y,z)
    boundary=[mirror_surface(side*y,z) for x,y,z in smooth_points([(0,y,z) for y,z in yz],9,True)]
    glass=patch('Mirror reflective glass '+str(side),boundary,'Chrome','Trim',rings=14)
    for p in glass.data.vertices:p.co=mirror_surface(p.co.y,p.co.z)
    curve('Mirror glass gasket '+str(side),boundary,.0028,'Black trim','Trim',True)
    base=Vector(face_project((.400,side*.9,.881),'side',.003))
    uv_sphere('Door handle finger cup '+str(side),(base.x,base.y,base.z-.015),(.083,.006,.023),'Panel gaps','Trim')
    cube('Factory pull door handle '+str(side),(base.x,base.y+side*.012,base.z+.008),(.157,.022,.026),'Paint',.008,'Trim')
    if side==-1:cylinder('Driver door key cylinder',(.337,base.y-.027,.890),.0054,.002,'Chrome','Trim',axis=(0,-1,0),vertices=24)

fuel=smooth_points([(x,0,z) for x,z in [(1.455,.915),(1.485,.936),(1.602,.936),(1.640,.910),(1.640,.809),(1.605,.792),(1.482,.792),(1.451,.818)]],10,True)
curve('Fuel filler flap seam',[face_project((x,-.9,z),'side',.0006) for x,y,z in fuel],.0012,'Panel gaps','Trim',True)

def windshield(u,t):
    x=lerp(-.973,-.212,t)+.062*u*u*(1-t)+.008*u*u*t;y=u*lerp(.726,.579,t)
    return roof_project(x,y,.002)
for side in [-1,1]:
    t=.045 if side>0 else .085
    curve('Parked wiper arm '+str(side),[windshield(side*.12,.012),windshield(side*.30,t*.67),windshield(side*.52,t)],.0030,'Black trim','Trim')
    curve('Parked wiper blade '+str(side),[windshield(side*lerp(.14,.89,i/60),t) for i in range(61)],.0035,'Black trim','Trim')
    p=Vector(face_project((-1.055,side*.31,0),'top',.004));uv_sphere('Hood washer nozzle '+str(side),tuple(p),(.012,.007,.004),'Black trim','Trim')

# Move the mirror mount securely inside the steeper replacement windshield.
bpy.data.objects['Interior rearview mirror'].location=(-.440,0,1.225)
for spline in bpy.data.objects['Interior mirror stalk'].data.splines:
    for i,p in enumerate(spline.points):p.co=(*((-.385,0,1.284) if i==0 else (-.441,0,1.234)),1)
for light in collection('Studio').objects:
    if light.type=='LIGHT':light.visible_glossy=light.name not in ['Studio front fascia fill','Studio key softbox']
scene=bpy.context.scene;scene.view_settings.exposure=-.90
scene.camera=bpy.data.objects['Camera - Front three quarter']
save()
result={'stage':'curved OEM wheel castings and fitted trim','objects':len(scene.objects)}
