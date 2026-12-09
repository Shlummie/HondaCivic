from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())

scene=bpy.data.scenes.get('2004 Honda Civic Coupe')
if scene is None:
    scene=bpy.data.scenes.new('2004 Honda Civic Coupe')
bpy.context.window.scene=scene
for col in list(bpy.data.collections):
    if col.name.startswith('Civic.'):
        for obj in list(col.objects):bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(col)
old=bpy.data.objects.get('Civic 2004 EX - Vehicle')
if old:bpy.data.objects.remove(old,do_unlink=True)
scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='METERS';scene.unit_settings.scale_length=1
root=bpy.data.objects.new('Civic 2004 EX - Vehicle',None);collection('Body').objects.link(root)
root['year']=2004;root['make']='Honda';root['model']='Civic EX Coupe, US market, EM2 facelift'
root['reference_length_m']=LENGTH;root['reference_width_without_mirrors_m']=WIDTH;root['reference_height_m']=HEIGHT;root['wheelbase_m']=WHEELBASE;root['track_m']=TRACK
root['tires']='P195/60 R15';root['body_color']='Satin Silver Metallic, NH-623M (visual approximation)'
root['modeling_note']='Factory overall dimensions; exterior panel forms reconstructed from photographs, not factory CAD. Simplified cabin and underbody.'
root['source']='2004 American Honda Civic Coupe factsheet; stock coupe front, side and rear photographs.'

mat('Paint',(.30,.325,.35),.72,.285,coat=.35)
mat('Rubber',(.017,.019,.021),0,.76)
mat('Tread grooves',(.007,.009,.010),0,.95)
mat('Black trim',(.011,.014,.017),0,.34)
mat('Panel gaps',(.009,.011,.013),0,.57)
mat('Window glass',(.32,.44,.47),0,.065,.95,.0)
mat('Sunroof glass',(.013,.023,.030),.18,.11,.04,.18)
mat('Lamp glass',(.80,.88,.92),0,.075,.88,.5)
mat('Red lens',(.26,.003,.005),.05,.20,0,.40)
mat('Amber lens',(.68,.135,.006),.08,.2,0,.35)
mat('Chrome',(.66,.71,.75),.97,.17)
mat('Reflector',(.76,.78,.79),.93,.13)
mat('Alloy',(.55,.58,.61),.83,.24,.0,.3)
mat('Alloy recess',(.14,.16,.18),.78,.29)
mat('Brake steel',(.24,.25,.26),.85,.44)
mat('Cabin charcoal',(.032,.037,.042),0,.75)
mat('Seat fabric',(.12,.135,.145),0,.87)
mat('Seat piping',(.075,.081,.090),0,.76)
mat('Lens white',(.79,.84,.85),.18,.22,.35,.5)
mat('Plate white',(.78,.80,.76),.1,.4)
mat('Plate ink',(.022,.042,.065),.1,.36)
mat('Floor',(.24,.25,.265),.1,.36)

# Dense longitudinal loft: a continuous cambered hood, shoulder and sill.
verts=[];faces=[];nx=181
for i in range(nx):
    x=lerp(-LENGTH/2,LENGTH/2,i/(nx-1));w=width_at(x);zt=top_at(x)
    half=[(0,zt),(.35*w,zt-.002),(.60*w,zt-.007),(.77*w,zt-.014),(.88*w,zt-.027),(.95*w,zt-.048),(.983*w,zt-.084),(w,zt-.132),(w,zt-.205),(.994*w,zt-.285),(.983*w,zt-.365),(.970*w,.335),(.951*w,.233),(.915*w,.183),(.82*w,.167),(.45*w,.164),(0,.164)]
    ring=half+[(-y,z) for y,z in reversed(half[1:-1])]
    nr=len(ring)
    for y,z in ring:
        end_front=math.exp(-((x+LENGTH/2)/.30)**2)
        end_rear=math.exp(-((LENGTH/2-x)/.30)**2)
        xx=x+end_front*.17*(abs(y)/.847)**2-end_rear*.20*(abs(y)/.847)**2
        verts.append((xx,y,z))
for i in range(nx-1):
    for j in range(nr):faces.append((i*nr+j,i*nr+(j+1)%nr,(i+1)*nr+(j+1)%nr,(i+1)*nr+j))
verts.extend([(-LENGTH/2,0,.49),(LENGTH/2,0,.51)])
for j in range(nr):
    faces.append((len(verts)-2,(j+1)%nr,j))
    base=(nx-1)*nr;faces.append((len(verts)-1,base+j,base+(j+1)%nr))
body=mesh('Formed body shell',verts,faces)
for axle,x in [('front',XF),('rear',XR)]:
    for side in [-1,1]:
        cutter=cylinder('Arch tool',(x,side*.81,WZ),.348,.62,None,'Construction',vertices=128)
        boolean_difference(body,cutter)
cavity=cube('Passenger compartment tool',(.275,0,1.015),(2.15,1.32,1.33),'Black trim',.09,'Construction')
boolean_difference(body,cavity)

reference=bpy.data.objects.new('Reference body surface',body.data.copy())
collection('Construction').objects.link(reference)
reference.hide_render=True;reference.hide_set(True)
reference['purpose']='Hidden modeling reference for projecting lamps and panel seams onto the actual body skin.'

# Form actual front fascia apertures before adding their lamps and grilles.
head_yz=[(.365,.612),(.405,.707),(.510,.741),(.755,.794),(.811,.748),(.807,.654),(.72,.630),(.48,.610)]
for side in [-1,1]:
    boolean_difference(body,prism_x('Headlamp pocket',[(side*y,z) for y,z in head_yz],-2.40,-1.81))
grille_yz=[(-.397,.765),(.397,.765),(.367,.671),(.310,.625),(-.310,.625),(-.367,.671)]
boolean_difference(body,prism_x('Upper grille opening',grille_yz,-2.40,-1.97))
intake_yz=[(-.697,.415),(.697,.415),(.652,.291),(.561,.236),(-.561,.236),(-.652,.291)]
boolean_difference(body,prism_x('Lower grille opening',intake_yz,-2.40,-1.91))
# Rear license recess is formed in the trunk pressing, not painted onto a flat face.
plate_yz=[(-.205,.777),(.205,.777),(.224,.724),(.218,.515),(.181,.480),(-.181,.480),(-.218,.515),(-.224,.724)]
boolean_difference(body,prism_x('Rear plate pocket',plate_yz,2.075,2.5))
bevel(body,.004,3)

# Front and rear fender return lips hug the genuine open arches.
for label,x in [('Front',XF),('Rear',XR)]:
    for side in [-1,1]:
        pts=[];inner=[]
        for k in range(113):
            a=math.radians(-24+228*k/112)
            px=x+.350*cos(a);pz=WZ+.350*sin(a)
            pp=body_side(px,pz,side);pts.append(pp)
            inner.append((px,pp[1]-side*.008,pz-.003))
        curve(f'{label} wheel arch rolled lip {side}',pts,.0033,'Paint','Body')
        curve(f'{label} wheelhouse dark edge {side}',inner,.003,'Black trim','Trim')
        # Deep wheelhouse liner inside each arch.
        v=[];f=[]
        for k in range(65):
            a=math.radians(-18+216*k/64)
            for yy in [side*.58,side*.799]:v.append((x+.356*cos(a),yy,WZ+.356*sin(a)))
        for k in range(64):f.append((2*k,2*k+1,2*k+3,2*k+2))
        mesh(f'{label} wheelhouse liner {side}',v,f,'Rubber','Underbody')

# Roof crown and glass share edge positions, keeping the greenhouse continuous.
roof_keys=[(-.25,1.357),(-.04,1.391),(.22,HEIGHT),(.41,1.395),(.60,1.381),(.76,1.361)]
def roof_point(x,u,offset=0):
    z=min(HEIGHT,interp(roof_keys,x));w=interp([(-.25,.604),(.2,.594),(.76,.613)],x)
    return (x,u*w,z-.035*u*u+offset)
v=[];f=[];rx=43;ry=33
for i in range(rx):
    x=lerp(-.25,.76,i/(rx-1))
    for j in range(ry):v.append(roof_point(x,lerp(-1,1,j/(ry-1))))
for i in range(rx-1):
    for j in range(ry-1):a=i*ry+j;f.append((a,a+1,a+1+ry,a+ry))
roof=mesh('Double-curved roof panel',v,f)
solid=roof.modifiers.new('Roof panel thickness','SOLIDIFY');solid.thickness=.012

def windscreen_point(u,t,rear=False,offset=0):
    if not rear:
        x=lerp(-.94,-.25,t)-.027*(1-u*u)*sin(pi*t)
        y=u*lerp(.728,.604,t);z=lerp(.884,1.322,t)+lerp(.027,.035,t)*(1-u*u)
        return (x-offset,y,z)
    x=lerp(.76,1.49,t)+.017*(1-u*u)*sin(pi*t)
    y=u*lerp(.613,.739,t);z=lerp(1.326,.930,t)+lerp(.035,.029,t)*(1-u*u)
    return (x+offset,y,z)

for rear,name in [(False,'Front windshield'),(True,'Rear heated glass')]:
    v=[];f=[];nu=49;nv=31
    for i in range(nv):
        for j in range(nu):v.append(windscreen_point(lerp(-1,1,j/(nu-1)),i/(nv-1),rear))
    for i in range(nv-1):
        for j in range(nu-1):a=i*nu+j;f.append((a,a+1,a+1+nu,a+nu))
    window=mesh(name,v,f,'Window glass','Glazing')
    sol=window.modifiers.new('Laminated glass','SOLIDIFY');sol.thickness=.004
    border=[windscreen_point(lerp(-1,1,j/48),0,rear) for j in range(49)]
    border += [windscreen_point(1,i/30,rear) for i in range(1,31)]
    border += [windscreen_point(lerp(1,-1,j/48),1,rear) for j in range(1,49)]
    border += [windscreen_point(-1,lerp(1,0,i/30),rear) for i in range(1,30)]
    curve(name+' bonded black perimeter',border,.010,'Black trim','Glazing',True)
    if rear:
        lines=[]
        for t in [.18+i*.052 for i in range(14)]:
            lines.append([windscreen_point(u,t,True,.0025) for u in [lerp(-.94,.94,j/45) for j in range(46)]])
        multi_curve('Rear demister and embedded antenna',lines,.00062,'Alloy recess','Glazing')

# Side glass: a long coupe door, narrow B-pillar and tapered rear quarter window.
main_outline=[(-.832,.902),(-.662,1.033),(-.267,1.283),(-.100,1.324),(.110,1.344),(.478,1.337),(.527,1.319),(.556,.922),(.220,.915),(-.390,.906)]
quarter_outline=[(.632,.925),(.610,1.317),(.746,1.277),(.905,1.169),(1.301,.952),(1.235,.945)]
for side in [-1,1]:
    for name,outline in [('Door side glass',main_outline),('Coupe rear quarter glass',quarter_outline)]:
        outline3=[cabin_side(x,z,side) for x,z in outline]
        boundary=smooth_points(outline3,6,True)
        patch(name+' '+str(side),boundary,'Window glass','Glazing',bulge=(0,side*.005,0),rings=7)
        curve(name+' rubber surround '+str(side),boundary,.008,'Black trim','Glazing',True)
    # Pillars are modeled as surfaces connecting the windows, roof and shoulder.
    a_outer=[(-.960,.879),(-.698,1.081),(-.270,1.329),(-.173,1.347)]
    a_inner=[(-.822,.907),(-.639,1.047),(-.254,1.280),(-.112,1.322)]
    strip('A pillar '+str(side),smooth_points([cabin_side(x,z,side,.002) for x,z in a_outer],14),smooth_points([cabin_side(x,z,side,.002) for x,z in a_inner],14),'Paint')
    top_inner=[(-.112,1.328),(.115,1.350),(.479,1.344),(.626,1.320),(.758,1.278)]
    top_outer=[(-.172,1.347),(.115,1.363),(.479,1.354),(.650,1.335),(.802,1.308)]
    strip('Roof side rail '+str(side),smooth_points([cabin_side(x,z,side,.003) for x,z in top_inner],12),smooth_points([cabin_side(x,z,side) for x,z in top_outer],12),'Paint')
    patch('Black B pillar '+str(side),[cabin_side(x,z,side,.001) for x,z in [(.548,.916),(.521,1.331),(.615,1.325),(.640,.926)]],'Black trim','Trim')
    c_outline=[(.791,1.304),(.929,1.208),(1.541,.938),(1.389,.903),(1.291,.936),(1.020,1.102),(.775,1.285)]
    patch('Wide coupe C pillar '+str(side),smooth_points([cabin_side(x,z,side,.003) for x,z in c_outline],6,True),'Paint','Body',rings=7)
    lower=[(-.941,.879),(-.75,.900),(.0,.915),(.64,.926),(1.34,.946),(1.54,.938)]
    upper=[(-.941,.879),(-.75,.916),(.0,.931),(.64,.942),(1.34,.960),(1.54,.938)]
    strip('Glazing lower body rail '+str(side),smooth_points([cabin_side(x,z,side,.002) for x,z in lower],12),smooth_points([cabin_side(x,z,side,.002) for x,z in upper],12),'Paint')
    # Join the A-pillar to the forward-facing windshield edge.
    edge=[windscreen_point(side,i/30,False) for i in range(31)]
    outer=[cabin_side(lerp(-.96,-.25,i/30),lerp(.879,1.325,i/30),side) for i in range(31)]
    strip('A pillar windshield return '+str(side),edge,outer,'Paint')
    edge=[windscreen_point(side,i/30,True) for i in range(31)]
    outer=[cabin_side(lerp(.76,1.54,i/30),lerp(1.326,.938,i/30),side) for i in range(31)]
    strip('C pillar rear glass return '+str(side),edge,outer,'Paint')

# EX closed glass moonroof and perimeter seal, following the roof crown.
sun=[]
for x,y in [(-.07,-.39),(.05,-.424),(.47,-.42),(.54,-.36),(.54,.36),(.47,.42),(.05,.424),(-.07,.39)]:
    w=interp([(-.25,.604),(.2,.594),(.76,.613)],x);sun.append(roof_point(x,y/w,.002))
sun=smooth_points(sun,7,True)
patch('EX glass moonroof',sun,'Window glass','Glazing',bulge=(0,0,.002),rings=8)
curve('Moonroof seal',sun,.005,'Black trim','Glazing',True)

# Door, hood and trunk shut lines, following body curvature.
for side in [-1,1]:
    door=[(-.87,.878),(-.816,.794),(-.798,.526),(-.736,.251),(-.665,.199),(.465,.207),(.568,.263),(.585,.537),(.554,.902)]
    points=smooth_points([body_side(x,z,side) for x,z in door],14)
    curve('Long coupe door shut line '+str(side),points,.0019,'Panel gaps')
    crease=[]
    for i in range(120):
        x=lerp(-1.84,1.91,i/119);z=lerp(.716,.812,i/119)
        # Fine stamped character line, body-colored, rather than a black side molding.
        crease.append(body_side(x,z,side))
    curve('Side pressed character line '+str(side),crease,.0015,'Paint')
    sill=[body_side(lerp(-.925,.91,i/63),.205,side) for i in range(64)]
    curve('Rolled rocker edge '+str(side),sill,.010,'Paint')
    seam=[body_side(x,z,side) for x,z in [(-1.815,.625),(-1.90,.57),(-2.07,.551)]]
    curve('Front bumper to fender join '+str(side),smooth_points(seam,18),.0017,'Panel gaps')
    seam=[body_side(x,z,side) for x,z in [(1.617,.500),(1.80,.487),(2.05,.497)]]
    curve('Rear bumper to quarter join '+str(side),smooth_points(seam,18),.0017,'Panel gaps')
    hood=[]
    for i in range(75):
        t=i/74;x=lerp(-.963,-2.045,t);y=side*lerp(.698,.438,t)
        hood.append((x,y,body_top(x,y)+.002))
    curve('Hood panel gap '+str(side),hood,.0018,'Panel gaps')
    hoodcrease=[]
    for i in range(60):
        t=i/59;x=lerp(-.975,-1.98,t);y=side*lerp(.559,.427,t)
        hoodcrease.append((x,y,body_top(x,y)+.001))
    curve('Hood pressed ridge '+str(side),hoodcrease,.0016,'Paint')
    trunk=[(1.475,side*.70,body_top(1.475,side*.70)+.001),(1.75,side*.68,body_top(1.75,side*.68)+.001),(2.03,side*.56,.929),(2.158,side*.451,.888),(2.170,side*.438,.670),(2.172,side*.370,.530)]
    curve('Trunk lid side gap '+str(side),smooth_points(trunk,14),.002,'Panel gaps')
curve('Trunk lid lower gap',[(rear_x(y,.529)+.002,y,.529) for y in [lerp(-.370,.370,i/70) for i in range(71)]],.002,'Panel gaps')
curve('Rear glass parcel shelf shut line',[(1.50,y,body_top(1.50,y)+.002) for y in [lerp(-.70,.70,i/80) for i in range(81)]],.0017,'Panel gaps')

cube('Interior floor',(.22,0,.356),(2.09,1.28,.055),'Cabin charcoal',.035,'Interior')
cube('Undertray',(-.16,0,.151),(3.80,1.26,.035),'Black trim',.05,'Underbody')

# Make the current work immediately inspectable from the driver-side front.
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.shading.type='MATERIAL';space.clip_end=100
        space.region_3d.view_distance=6.1;space.region_3d.view_location=(0,0,.74)
        space.region_3d.view_rotation=Vector((-6,-6,3.0)).to_track_quat('Z','Y')
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'body and glazing','objects':len(scene.objects),'body_vertices':len(body.data.vertices),'factory_dimensions_m':[LENGTH,WIDTH,HEIGHT],'wheelbase_m':WHEELBASE,'saved':str(OUT/'2004_Honda_Civic_EX_Coupe.blend')}
