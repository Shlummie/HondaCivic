from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
save()
root=bpy.data.objects['Civic 2004 EX - Vehicle']
root['revision']='Reference-based exterior rebuild, version 2'
for name in ['Body','Glazing','Trim','Lights','Construction']:
    col=bpy.data.collections.get('Civic.'+name)
    if col:
        for obj in list(col.objects):
            if obj!=root:bpy.data.objects.remove(obj,do_unlink=True)
lining=bpy.data.objects.get('Inner roof lining')
if lining:bpy.data.objects.remove(lining,do_unlink=True)
for label in ['FL','FR','RL','RR']:
    wheel=bpy.data.objects['Wheel '+label+' - 15 inch assembly'];wheel.location.x=XF if label[0]=='F' else XR

mat('Paint',(.43,.455,.48),.66,.24,coat=.38)
mat('Window glass',(.75,.86,.89),0,.026,1.0,.0)
mat('Black trim',(.006,.008,.009),0,.54)
mat('Lamp glass',(.97,.98,1.0),0,.017,1.0,.0)
material('Lamp glass').node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.49
mat('Red lens',(.39,.0015,.003),0,.06,.72,.25)
mat('Red backing',(.24,.002,.004),.58,.2)
mat('Red optic',(.20,.002,.004),.55,.17)
mat('Sunroof glass',(.026,.045,.052),0,.09,.12,.25)
mat('Chrome',(.52,.56,.60),.96,.20)
mat('Alloy',(.49,.515,.545),.80,.285,0,.24)

def section(x):
    w=width_at(x);zt=top_at(x)
    half=[(0,zt),(.27*w,zt-.001),(.48*w,zt-.006),(.65*w,zt-.013),(.79*w,zt-.028),(.895*w,zt-.047),(.957*w,zt-.076),(.986*w,zt-.107),(w,zt-.140),(.999*w,zt-.180),(.989*w,zt-.205),(.978*w,zt-.237),(.976*w,zt-.290),(.979*w,zt-.38),(.980*w,.335),(.964*w,.254),(.944*w,.215),(.905*w,.19),(.79*w,.17),(.45*w,.169),(0,.169)]
    return half+[(-y,z) for y,z in reversed(half[1:-1])]
nx=221;v=[];f=[]
for i in range(nx):
    x=lerp(-LENGTH/2,LENGTH/2,i/(nx-1))
    for y,z in section(x):
        xx=x+math.exp(-((x+LENGTH/2)/.39)**2)*front_shape(y,z)-math.exp(-((LENGTH/2-x)/.38)**2)*rear_shape(y,z)
        v.append((xx,y,z))
nr=len(section(0))
for i in range(nx-1):
    f.extend((i*nr+j,i*nr+(j+1)%nr,(i+1)*nr+(j+1)%nr,(i+1)*nr+j) for j in range(nr))
# Dense curved end surfaces give both bumpers a rounded cross-section.
for end in [0,1]:
    x=-LENGTH/2 if end==0 else LENGTH/2
    shape=front_shape if end==0 else rear_shape
    ring=section(x);previous=[(nx-1)*nr+j if end else j for j in range(nr)]
    for k in range(1,23):
        t=k/23;current=[]
        for y,z in ring:
            yy=y*(1-t);zz=lerp(z,.485,t)
            xx=x+shape(yy,zz) if end==0 else x-shape(yy,zz)
            current.append(len(v));v.append((xx,yy,zz))
        f.extend((previous[j],previous[(j+1)%nr],current[(j+1)%nr],current[j]) for j in range(nr))
        previous=current
    idx=len(v);v.append((x,.0,.485));f.extend((previous[j],previous[(j+1)%nr],idx) for j in range(nr))
body=mesh('Formed body shell',v,f)
for axle in [XF,XR]:
    for side in [-1,1]:
        boolean_difference(body,cylinder('Wheel arch cutting tool',(axle,side*.80,WZ),.350,.66,None,'Construction',vertices=160))
boolean_difference(body,cube('Cabin hollowing tool',(.19,0,1.18),(2.17,1.34,1.50),'Black trim',.06,'Construction'))
ref=bpy.data.objects.new('Reference body surface',body.data.copy());collection('Construction').objects.link(ref);ref.hide_render=True;ref.hide_set(True)

# A continuous crowned envelope forms both pillars and the roof; windows are real openings.
v=[];f=[];nx=151
for i in range(nx):
    x=lerp(-1.045,1.55,i/(nx-1));wb=width_at(x)*.939;base=body_top(x,wb)-.012;zt=max(base+.004,roof_height(x));d=zt-base
    cf=min(1,d/.16);wr=wb-.39*d
    half=[(0,zt),(.30*wr,zt-.002*cf),(.58*wr,zt-.008*cf),(.80*wr,zt-.016*cf),(wr-.026*cf,zt-.024*cf),(wr-.007*cf,zt-.032*cf),(wr+.010*cf,zt-.046*cf),(wr+.022*cf,zt-.068*cf),(lerp(wr,wb,.58),lerp(zt,base,.56)),(wb-.009*cf,base+.027*cf),(wb,base)]
    ring=[(-y,z) for y,z in reversed(half[1:])]+half
    for y,z in ring:v.append((x,y,z))
nr=len(ring)
for i in range(nx-1):
    f.extend((i*nr+j,(i+1)*nr+j,(i+1)*nr+j+1,i*nr+j+1) for j in range(nr-1))
roof=mesh('Continuous roof and A B C pillar shell',v,f)
bm=bmesh.new();bm.from_mesh(roof.data)
if sum(face.normal.z for face in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
bm.to_mesh(roof.data);bm.free()
refroof=bpy.data.objects.new('Reference roof envelope',roof.data.copy());collection('Construction').objects.link(refroof);refroof.hide_render=True;refroof.hide_set(True)
applied_solidify(roof,.010)

main=[(-.881,.942),(-.715,1.059),(-.334,1.287),(-.131,1.337),(.122,1.344),(.428,1.326),(.481,1.301),(.520,.975),(.12,.965),(-.42,.948)]
quarter=[(.600,.980),(.555,1.301),(.670,1.274),(.881,1.169),(1.181,1.009),(1.139,.996)]
for name,outline in [('Door side glass',main),('Coupe rear quarter glass',quarter)]:
    smooth=smooth_points([(x,0,z) for x,z in outline],8,True)
    xz=[(p[0],p[2]) for p in smooth]
    boolean_difference(roof,prism_y('Side window aperture',xz,-1.2,1.2))
    for side in [-1,1]:
        boundary=[cabin_project(x,z,side) for x,z in xz]
        glass=patch(name+' '+str(side),boundary,'Window glass','Glazing',rings=14)
        for vertex in glass.data.vertices:vertex.co=cabin_project(vertex.co.x,vertex.co.z,side)
        glass.data.update();applied_solidify(glass,.002)
        curve(name+' bonded black reveal '+str(side),boundary,.0042,'Black trim','Glazing',True)

def windshield_xy(u,t,rear=False):
    if rear:
        return (lerp(.612,1.447,t)+.025*(1-u*u)*sin(pi*t),u*lerp(.579,.714,t))
    return (lerp(-.973,-.212,t)+.062*u*u*(1-t)+.008*u*u*t,u*lerp(.726,.579,t))
for rear,name in [(False,'Front windshield'),(True,'Rear heated glass')]:
    boundary=[windshield_xy(lerp(-1,1,i/64),0,rear) for i in range(65)]
    boundary += [windshield_xy(1,i/48,rear) for i in range(1,49)]
    boundary += [windshield_xy(lerp(1,-1,i/64),1,rear) for i in range(1,65)]
    boundary += [windshield_xy(-1,lerp(1,0,i/48),rear) for i in range(1,48)]
    boolean_difference(roof,prism_z('Windshield roof aperture',boundary,.75,1.7))
    v=[];f=[];nu=65;nv=49
    for i in range(nv):
        for j in range(nu):v.append(roof_project(*windshield_xy(lerp(-1,1,j/(nu-1)),i/(nv-1),rear),.0005))
    for i in range(nv-1):
        for j in range(nu-1):a=i*nu+j;f.append((a,a+nu,a+nu+1,a+1))
    glass=mesh(name,v,f,'Window glass','Glazing');applied_solidify(glass,.002)
    curve(name+' bonded black perimeter',[roof_project(x,y,.0005) for x,y in boundary],.0043,'Black trim','Glazing',True)
    if rear:
        paths=[[roof_project(*windshield_xy(lerp(-.92,.92,j/65),t,True),-.0003) for j in range(66)] for t in [.18+i*.050 for i in range(15)]]
        multi_curve('Rear demister and embedded antenna',paths,.00035,'Alloy recess','Glazing')

sunxy=[(-.03,-.350),(.04,-.386),(.440,-.382),(.502,-.326),(.502,.326),(.440,.382),(.04,.386),(-.03,.350)]
sunboundary=smooth_points([(x,y,0) for x,y in sunxy],10,True)
boolean_difference(roof,prism_z('Moonroof aperture',[(x,y) for x,y,z in sunboundary],1.21,1.65))
sun=patch('EX glass moonroof',[roof_project(x,y) for x,y,z in sunboundary],'Sunroof glass','Glazing',rings=16)
for vertex in sun.data.vertices:vertex.co=roof_project(vertex.co.x,vertex.co.y,.0004)
sun.data.update();applied_solidify(sun,.003)
curve('Moonroof seal',[roof_project(x,y,.0004) for x,y,z in sunboundary],.0034,'Black trim','Glazing',True)
bevel(roof,.0017,2)
for side in [-1,1]:
    boutline=[(.517,.976),(.481,1.318),(.552,1.315),(.600,.980)]
    boundary=[cabin_project(x,z,side,.002) for x,z in boutline]
    bp=patch('Satin black B pillar '+str(side),boundary,'Black trim','Trim',rings=10)
    for vertex in bp.data.vertices:vertex.co=cabin_project(vertex.co.x,vertex.co.z,side,.002)
    bp.data.update()

for obj in list(collection('Underbody').objects):
    if 'wheelhouse' in obj.name.lower():bpy.data.objects.remove(obj,do_unlink=True)
for label,axle in [('Front',XF),('Rear',XR)]:
    for side in [-1,1]:
        points=[]
        for k in range(121):
            a=math.radians(-24+228*k/120);x=axle+.352*cos(a);z=WZ+.352*sin(a)
            points.append(face_project((x,side*.84,z),'side',.0005))
        curve(label+' stamped arch lip '+str(side),points,.0026,'Paint','Body')
        v=[];f=[]
        for k in range(101):
            a=math.radians(-22+224*k/100)
            for y in [side*.58,side*.805]:v.append((axle+.358*cos(a),y,WZ+.358*sin(a)))
        f=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(100)]
        mesh(label+' wheelhouse liner '+str(side),v,f,'Rubber','Underbody')

scene=bpy.context.scene;scene.cycles.samples=64
scene.camera=bpy.data.objects['Camera - Front three quarter']
scene.render.resolution_x=1500;scene.render.resolution_y=1000
save()
result={'stage':'v2 continuous body and greenhouse','objects':len(scene.objects),'reference_dimensions_m':[LENGTH,WIDTH,HEIGHT],'axles':[XF,XR]}
