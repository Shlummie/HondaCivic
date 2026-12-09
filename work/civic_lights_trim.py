from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())

head_yz=[(.365,.612),(.405,.707),(.510,.741),(.755,.794),(.811,.748),(.807,.654),(.72,.630),(.48,.610)]
refbody=bpy.data.objects['Reference body surface']
front_fallback=front_x;rear_fallback=rear_x
def front_x(y,z=0):
    if z>.55:
        ok,p,n,i=refbody.ray_cast(Vector((-4,y,z)),Vector((1,0,0)))
        if ok:return p.x
    return front_fallback(y,z)
def rear_x(y,z=0):
    if z>.30:
        ok,p,n,i=refbody.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))
        if ok:return p.x
    return rear_fallback(y,z)

def reflector_bowl(name,yc,zc,r):
    v=[];f=[];n=64;nr=10
    for j in range(nr):
        rr=lerp(.008,r,j/(nr-1))
        for k in range(n):
            a=2*pi*k/n;y=yc+rr*cos(a);z=zc+rr*sin(a)
            x=front_x(y,z)+.072*(1-(rr/r)**2)+.002
            # Fine radial faceting of the halogen multi-reflector housing.
            x+=.0014*(1 if k%2 else -1)*(rr/r)
            v.append((x,y,z))
    for j in range(nr-1):
        for k in range(n):f.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    mesh(name,v,f,'Reflector','Lights',False)
    rim=[(front_x(yc+r*cos(a),zc+r*sin(a))-.001,yc+r*cos(a),zc+r*sin(a)) for a in [2*pi*k/96 for k in range(96)]]
    curve(name+' bezel',rim,.0025,'Chrome','Lights',True)
    uv_sphere(name+' halogen bulb',(front_x(yc,zc)+.034,yc,zc),(.006,.009,.009),'Lamp glass','Lights')

for side in [-1,1]:
    yz=[(side*y,z) for y,z in head_yz]
    boundary=[(front_x(y,z)-.004,y,z) for y,z in yz]
    boundary=smooth_points(boundary,5,True)
    patch('Headlamp graphite housing '+str(side),[(x+.039,y,z) for x,y,z in boundary],'Black trim','Lights',rings=6)
    curve('Headlight body gasket '+str(side),boundary,.004,'Black trim','Lights',True)
    reflector_bowl('Outer halogen reflector '+str(side),side*.669,.703,.061)
    reflector_bowl('Inner high-beam reflector '+str(side),side*.474,.657,.042)
    amber=[(front_x(side*y,z)-.003,side*y,z) for y,z in [(.754,.775),(.790,.750),(.789,.678),(.765,.664),(.747,.719)]]
    patch('Amber outer front marker '+str(side),amber,'Amber lens','Lights',bulge=(-.003,0,0))
    flutes=[]
    for y in [.754+i*.005 for i in range(7)]:
        flutes.append([(front_x(side*y,z)-.006,side*y,z) for z in [.690,.703,.716,.731,.743]])
    multi_curve('Amber marker optics '+str(side),flutes,.00065,'Amber lens','Lights')
    # A real clear, slightly convex outer cover encloses the reflector bowls.
    glass=patch('Clear 2004 facelift headlight lens '+str(side),boundary,'Lamp glass','Lights',bulge=(-.009,0,0),rings=10)
    sol=glass.modifiers.new('Molded lens thickness','SOLIDIFY');sol.thickness=.0016

# Recessed stock upper grille, subtle horizontal texture and chrome H emblem.
grille_yz=[(-.397,.765),(.397,.765),(.367,.671),(.310,.625),(-.310,.625),(-.367,.671)]
grille=[(front_x(y,z)+.038,y,z) for y,z in grille_yz]
patch('Black upper grille insert',smooth_points(grille,5,True),'Black trim','Trim',rings=6)
curve('Upper grille satin edge',smooth_points([(front_x(y,z)-.003,y,z) for y,z in grille_yz],6,True),.004,'Black trim','Trim',True)
paths=[]
for z in [.645,.661,.677,.693,.709,.725,.741]:
    maxy=.30+(z-.645)*.78
    paths.append([(front_x(y,z)+.028,y,z) for y in [lerp(-maxy,maxy,k/60) for k in range(61)]])
for y in [lerp(-.30,.30,i/30) for i in range(31)]:
    paths.append([(front_x(y,z)+.032,y,z) for z in [.644,.669,.694,.719,.744]])
multi_curve('Upper grille lattice',paths,.0018,'Black trim','Trim')
emblem('Front Honda emblem',(front_x(0)-.006,0,.691),.075,.080,(-1,0,0),(0,-1,0))

intake_yz=[(-.697,.415),(.697,.415),(.652,.291),(.561,.236),(-.561,.236),(-.652,.291)]
patch('Deep lower bumper intake',[(front_x(y,z)+.095,y,z) for y,z in intake_yz],'Black trim','Trim',rings=6)
for z in [.272,.312,.357,.398]:
    points=[(front_x(y,z)+.073,y,z) for y in [lerp(-.605,.605,k/80) for k in range(81)]]
    curve('Lower intake louver '+str(z),points,.007,'Black trim','Trim')
for side in [-1,1]:
    coords=[(side*.390,.416),(side*.423,.416),(side*.472,.245),(side*.409,.235)]
    patch('Body-colored intake dividing vane '+str(side),[(front_x(y,z)-.003,y,z) for y,z in coords],'Paint','Body',bulge=(-.008,0,0))
lip=[(front_x(y,.208)-.001,y,.204+.022*(abs(y)/.68)**3) for y in [lerp(-.69,.69,i/100) for i in range(101)]]
curve('Front bumper rolled lower lip',lip,.010,'Paint','Body')

# 2004 coupe triangular tail lamps and their wraparound lower points.
for side in [-1,1]:
    rear_yz=[(.434,.901),(.645,.876),(.786,.776),(.800,.686),(.713,.670),(.463,.679)]
    boundary=[(rear_x(side*y,z)+.009,side*y,z) for y,z in rear_yz]
    boundary=smooth_points(boundary,6,True)
    patch('Rear red reflector backing '+str(side),[(x-.003,y,z) for x,y,z in boundary],'Red lens','Lights',rings=7)
    curve('Tail lamp black gasket '+str(side),boundary,.0035,'Panel gaps','Lights',True)
    patch('Triangular rear red lens '+str(side),boundary,'Red lens','Lights',bulge=(.004,0,0),rings=9)
    wrap=[(rear_x(side*.786,.776)+.009,side*.786,.776),(1.901,side*.845,.746),(1.650,side*.844,.684),(1.922,side*.838,.669),(rear_x(side*.800,.686)+.009,side*.800,.686)]
    wrap=smooth_points(wrap,5,True)
    patch('Coupe tail lamp side wrap '+str(side),wrap,'Red lens','Lights',bulge=(0,side*.003,0),rings=7)
    curve('Tail lamp side wrap gasket '+str(side),wrap,.003,'Panel gaps','Lights',True)
    for name,y,z,r,mt in [('Brake light',.566,.848,.055,'Red lens'),('Clear reverse light',.518,.738,.038,'Lens white')]:
        xx=rear_x(side*y,z)+.016
        cylinder(name+' reflector rim '+str(side),(xx,side*y,z),r+.004,.004,'Red lens' if name=='Brake light' else 'Chrome','Lights',axis=(1,0,0),vertices=64)
        cylinder(name+' lens '+str(side),(xx+.004,side*y,z),r,.003,mt,'Lights',axis=(1,0,0),vertices=64)
        ring=[(xx+.008,side*y+r*.82*cos(a),z+r*.82*sin(a)) for a in [2*pi*k/72 for k in range(72)]]
        curve(name+' optical ring '+str(side),ring,.001,mt,'Lights',True)
    lines=[]
    for z in [.696+i*.011 for i in range(14)]:
        yymax=.760-(z-.696)*.41
        lines.append([(rear_x(side*y,z)+.015,side*y,z) for y in [lerp(.596,yymax,k/20) for k in range(21)]])
    multi_curve('Tail lens internal fluting '+str(side),lines,.0008,'Red lens','Lights')

# Emblems, trunk handle and neutral display plates.
emblem('Rear Honda emblem',(rear_x(0,.884)+.005,0,.879),.059,.064,(1,0,0),(0,1,0))
text_obj('CIVIC rear badge','CIVIC',(rear_x(-.351,.814)+.008,-.351,.814),.029,'Chrome',(1,0,0),(0,1,0))
text_obj('EX rear badge','EX',(rear_x(.352,.727)+.008,.352,.727),.028,'Chrome',(1,0,0),(0,1,0))
cube('Trunk plate garnish',(2.197,0,.783),(.023,.438,.032),'Paint',.014,'Trim')
cube('Rear plate black surround',(2.167,0,.625),(.010,.323,.173),'Black trim',.009,'Trim')
cube('Rear white display plate',(2.176,0,.625),(.004,.3048,.1524),'Plate white',.006,'Trim')
text_obj('Rear plate CIVIC','CIVIC',(2.180,0,.621),.055,'Plate ink',(1,0,0),(0,1,0))
text_obj('Rear plate header','HONDA  /  2004',(2.181,0,.679),.016,'Plate ink',(1,0,0),(0,1,0))
cube('Front plate bracket',(-LENGTH/2-.006,0,.486),(.018,.329,.169),'Black trim',.009,'Trim')
cube('Front white display plate',(-LENGTH/2-.017,0,.486),(.003,.3048,.1524),'Plate white',.006,'Trim')
text_obj('Front plate CIVIC','CIVIC',(-LENGTH/2-.020,0,.481),.054,'Plate ink',(-1,0,0),(0,-1,0))
text_obj('Front plate header','HONDA  /  2004',(-LENGTH/2-.021,0,.540),.016,'Plate ink',(-1,0,0),(0,-1,0))
for side in [-1,1]:
    for rear in [False,True]:
        xx=2.182 if rear else -LENGTH/2-.024
        cylinder(('Rear' if rear else 'Front')+' plate screw '+str(side),(xx,side*.109,.681 if rear else .542),.0035,.003,'Chrome','Trim',axis=(1,0,0),vertices=16)

# Flush body-colored coupe handles, key barrels and mirror assemblies.
for side in [-1,1]:
    x=.429;z=.841;y=body_side(x,z,side)[1]
    uv_sphere('Door handle finger recess '+str(side),(x,y+side*.001,z),(.086,.008,.024),'Panel gaps')
    uv_sphere('Body colored door handle '+str(side),(x-.009,y+side*.011,z+.009),(.077,.013,.018),'Paint')
    cylinder('Door handle key barrel '+str(side),(x+.057,y+side*.024,z+.009),.006,.002,'Chrome','Trim',axis=(0,side,0),vertices=24)
    # Sail panel and short triangular mount.
    sail=[cabin_side(x,z,side,.004) for x,z in [(-.844,.906),(-.670,1.036),(-.616,.910)]]
    patch('Mirror triangular sail '+str(side),sail,'Black trim','Trim')
    cube('Mirror support arm '+str(side),(-.758,side*.809,.970),(.11,.122,.048),'Black trim',.020,'Trim',rotation=(0,0,side*.12))
    housing=uv_sphere('Body colored mirror housing '+str(side),(-.762,side*.910,.997),(.134,.093,.065),'Paint')
    uv_sphere('Mirror lower black shell '+str(side),(-.758,side*.911,.979),(.129,.091,.035),'Black trim')
    mirror_outline=[]
    for k in range(72):
        a=2*pi*k/72;yy=side*.913+.073*cos(a);zz=.997+.047*sin(a)
        mirror_outline.append((-.653+.008*cos(a),yy,zz))
    patch('Mirror glass '+str(side),mirror_outline,'Chrome','Trim',bulge=(.004,0,0),rings=6)
    curve('Mirror glass gasket '+str(side),mirror_outline,.004,'Black trim','Trim',True)

# The fuel filler is on the driver-side rear quarter.
fuel=[]
for x,z in [(1.550,.815),(1.594,.835),(1.713,.835),(1.748,.806),(1.743,.715),(1.709,.698),(1.595,.702),(1.552,.731)]:
    fuel.append(body_side(x,z,-1))
curve('Fuel filler flap seam',smooth_points(fuel,7,True),.0018,'Panel gaps','Trim',True)

# Parked windshield wipers, washer nozzles, rear brake light and stock exhaust.
for side in [-1,1]:
    points=[(-.935,side*.11,.932),(-.885,side*.285,.959),(-.806,side*.468,1.007)]
    curve('Wiper arm '+str(side),smooth_points(points,10),.0045,'Black trim','Trim')
    blade=[(-.821+lerp(-.035,.035,i/36),side*lerp(.265,.626,i/36),lerp(.981,1.029,i/36)) for i in range(37)]
    curve('Wiper blade '+str(side),blade,.006,'Black trim','Trim')
    uv_sphere('Hood washer jet '+str(side),(-1.033,side*.338,body_top(-1.033,side*.338)+.007),(.016,.009,.007),'Black trim')
cube('High-mounted stop-light housing',(1.379,0,.958),(.126,.294,.040),'Cabin charcoal',.013,'Interior')
cube('High-mounted red stop lamp',(1.425,0,.966),(.012,.245,.027),'Red lens',.004,'Lights',rotation=(0,.47,0))
cylinder('Exhaust tailpipe',(2.105,-.515,.224),.027,.245,'Chrome','Underbody',axis=(1,0,0))
cylinder('Exhaust dark bore',(2.230,-.515,.224),.020,.002,'Black trim','Underbody',axis=(1,0,0))
cube('Rear silencer',(1.687,-.489,.261),(.441,.268,.150),'Brake steel',.065,'Underbody')
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'facelift lights, trim, mirrors, badges','objects':len(bpy.context.scene.objects),'saved':str(OUT/'2004_Honda_Civic_EX_Coupe.blend')}
