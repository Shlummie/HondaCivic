from pathlib import Path
exec(Path(r'work/civic_v4_common.py').read_text(),globals())

for obj in list(collection('Underbody').objects):
    if 'wheelhouse liner' not in obj.name:bpy.data.objects.remove(obj,do_unlink=True)
mat('Underbody e-coat',(.044,.050,.052),.15,.68)
mat('Chassis steel',(.023,.028,.031),.55,.44)
mat('Cast aluminium',(.27,.29,.30),.72,.42)
mat('Exhaust stainless',(.32,.30,.25),.80,.33)
mat('Heat shield aluminium',(.45,.46,.43),.76,.37)
mat('Fuel tank coated steel',(.10,.105,.105),.4,.60)
mat('Fastener zinc',(.34,.36,.37),.85,.26)

# The exterior skin originally closed the whole underside as a flat slab.
body=bpy.data.objects['Formed body shell'];bm=bmesh.new();bm.from_mesh(body.data)
bottom=[f for f in bm.faces if f.calc_center_median().z<.223 and f.normal.z<-.25 and abs(f.calc_center_median().y)<.76]
bmesh.ops.delete(bm,geom=bottom,context='FACES');bm.to_mesh(body.data);bm.free()

def floor_z(x,y):
    z=interp([(-1.04,.42),(-.93,.29),(-.70,.257),(.12,.26),(.37,.285),(.51,.46),(1.36,.47),(1.55,.37),(1.99,.38)],x)
    tunnel=.072*math.exp(-(y/.125)**4)*(1 if x<.46 else .18)
    side=.045*(abs(y)/.67)**8
    return z+tunnel+side
verts=[];faces=[];nx=151;ny=65
for i in range(nx):
    x=lerp(-1.04,1.98,i/(nx-1))
    for j in range(ny):
        y=lerp(-.67,.67,j/(ny-1));verts.append((x,y,floor_z(x,y)))
for i in range(nx-1):
    for j in range(ny-1):
        a=i*ny+j;faces.append((a,a+1,a+ny+1,a+ny))
floor=mesh('Stamped floorpan with tunnel and rear-seat rise',verts,faces,'Underbody e-coat','Underbody')
sol=floor.modifiers.new('Floor sheet thickness','SOLIDIFY');sol.thickness=.003;sol.offset=1
# Stamped beads, perimeter flange and factory-style floor plugs.
for side in [-1,1]:
    for k,y in enumerate([.25,.34,.44,.54]):
        pts=[(x,side*y,floor_z(x,side*y)-.003) for x in [lerp(-.77,.28,i/70) for i in range(71)]]
        curve('Floorpan pressed stiffening bead '+str(side)+' '+str(k),pts,.006,'Underbody e-coat','Underbody')
    pts=[(x,side*.68,.241) for x in [lerp(-.99,.89,i/80) for i in range(81)]]
    curve('Inner sill weld flange '+str(side),pts,.008,'Chassis steel','Underbody')
    for k,x in enumerate([-.63,-.22,.22]):
        cylinder('Floor drainage plug '+str(side)+' '+str(k),(x,side*.49,floor_z(x,side*.49)-.006),.022,.005,'Rubber','Underbody',axis=(0,0,1),vertices=32)
    for k,x in enumerate([-.83,.71]):
        cube('Reinforced jacking point '+str(side)+' '+str(k),(x,side*.705,.216),(.115,.045,.024),'Chassis steel',.004,'Underbody')

def beam(name,a,b,width,height,mt='Chassis steel'):
    a=Vector(a);b=Vector(b);obj=cube(name,tuple((a+b)/2),(width,height,(b-a).length),mt,min(width,height)*.20,'Underbody')
    obj.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return obj
def rod(name,a,b,r,mt='Chassis steel'):
    a=Vector(a);b=Vector(b);return cylinder(name,tuple((a+b)/2),r,(b-a).length,mt,'Underbody',tuple(b-a),48)
def bolt(name,p,r=.008,axis=(0,0,1)):
    return cylinder(name,p,r,.010,'Fastener zinc','Underbody',axis,6)
def tube(name,pts,r=.023,mt='Exhaust stainless'):
    return curve(name,smooth_points(pts,12),r,mt,'Underbody')
def ribbed_boot(name,a,b,r=.034):
    a=Vector(a);b=Vector(b);axis=(b-a).normalized();depth=(b-a).length
    cylinder(name+' core',tuple((a+b)/2),r*.78,depth,'Rubber','Underbody',tuple(axis),40)
    for j in range(7):cylinder(name+' fold '+str(j),tuple(a.lerp(b,(j+.5)/7)),r*(.90+.1*sin(j*pi/6)),depth/12,'Rubber','Underbody',tuple(axis),40)

# Longitudinal floor rails and transverse stamped seat supports.
for side in [-1,1]:
    tube('Boxed floor longitudinal rail '+str(side),[(-1.03,side*.47,.30),(-.81,side*.47,.248),(.31,side*.47,.250),(.62,side*.46,.394),(1.35,side*.43,.411),(1.91,side*.44,.334)],.034,'Chassis steel')
    for k,x in enumerate([-.58,.29]):beam('Seat crossmember '+str(side)+' '+str(k),(x,side*.13,.266),(x,side*.63,.266),.055,.034)
    for k,x in enumerate([-.97,.85]):bolt('Rail anchor '+str(side)+' '+str(k),(x,side*.48,.224))

# Transverse D-series powertrain underside: sump, gearbox bell housing and cooling ribs.
sump=smooth_mesh(cube('Engine lower oil sump',(-1.47,.20,.335),(.46,.40,.18),'Chassis steel',.055,'Underbody'))
for j in range(6):cube('Sump pressed rib '+str(j),(-1.47,.065+j*.055,.240),(.30,.012,.008),'Chassis steel',.003,'Underbody')
bolt('Engine oil drain plug',(-1.39,.39,.281),.011,axis=(0,1,0))
gear=smooth_mesh(cube('Transaxle cast lower case',(-1.40,-.30,.358),(.43,.43,.25),'Cast aluminium',.073,'Underbody'))
cylinder('Transmission bell housing',(-1.405,-.076,.396),.182,.175,'Cast aluminium','Underbody',axis=(0,1,0),vertices=80)
for j in range(6):
    curve('Gearbox cast strengthening web '+str(j),[(-1.54,-.12-j*.061,.297),(-1.45,-.12-j*.061,.236),(-1.24,-.12-j*.061,.295)],.008,'Cast aluminium','Underbody')
bolt('Gearbox oil drain plug',(-1.39,-.45,.251),.011)
cube('Radiator lower support',(-1.95,0,.36),(.073,1.11,.075),'Chassis steel',.011,'Underbody')
cube('Radiator lower tank',(-1.88,0,.43),(.065,.99,.09),'Black trim',.018,'Underbody')
for side in [-1,1]:
    beam('Front subframe side arm '+str(side),(-1.62,side*.41,.255),(-.92,side*.43,.255),.076,.064)
    bolt('Front subframe mounting bolt A '+str(side),(-1.60,side*.42,.216),.011)
    bolt('Front subframe mounting bolt B '+str(side),(-.91,side*.43,.216),.011)
beam('Front subframe rear crossmember',(-.96,-.44,.248),(-.96,.44,.248),.085,.071)
beam('Front subframe nose crossmember',(-1.72,-.43,.269),(-1.72,.43,.269),.055,.055)
rod('Steering rack housing',(-1.14,-.39,.326),(-1.14,.39,.326),.029,'Cast aluminium')
for side in [-1,1]:
    a=(XF-.13,side*.40,.263);b=(XF+.29,side*.42,.247);tip=(XF,side*.648,.284)
    beam('Front lower control arm forward leg '+str(side),a,tip,.045,.029)
    beam('Front lower control arm rear leg '+str(side),b,tip,.047,.029)
    cylinder('Front control arm chassis bushing '+str(side),b,.039,.055,'Rubber','Underbody',axis=(0,1,0))
    bolt('Front lower ball joint '+str(side),(XF,side*.648,.267),.012)
    rod('Front halfshaft '+str(side),(XF,side*.20,.323),(XF,side*.642,.314),.015,'Chassis steel')
    ribbed_boot('Front outer CV boot '+str(side),(XF,side*.553,.315),(XF,side*.643,.314),.037)
    ribbed_boot('Front inner CV boot '+str(side),(XF,side*.24,.322),(XF,side*.33,.32),.039)
    rod('Steering tie rod '+str(side),(-1.14,side*.37,.327),(-1.30,side*.648,.339),.010,'Fastener zinc')
    rod('Front damper body '+str(side),(XF,side*.625,.355),(XF+.025,side*.596,.604),.026)
    coil=[]
    for k in range(201):
        t=k/200;a=2*pi*5.2*t;coil.append((XF+.025+.053*cos(a),side*.593+.053*sin(a),.467+.175*t))
    curve('Front coil spring '+str(side),coil,.007,'Chassis steel','Underbody')
tube('Front anti-roll bar',[(-1.37,-.62,.344),(-1.08,-.47,.304),(-1.06,-.26,.292),(-1.06,.26,.292),(-1.08,.47,.304),(-1.37,.62,.344)],.011,'Chassis steel')

# Rear-seat fuel tank has shallow stamped bowls, twin retention straps and a filler neck.
tank=smooth_mesh(cube('Shaped fuel tank under rear seat',(.72,.015,.380),(.62,1.08,.174),'Fuel tank coated steel',.065,'Underbody'))
for side in [-1,1]:
    curve('Fuel tank retaining strap '+str(side),[(.43,side*.34,.423),(.43,side*.34,.344),(.48,side*.34,.289),(.96,side*.34,.289),(1.02,side*.34,.344),(1.02,side*.34,.423)],.015,'Chassis steel','Underbody')
    for j in range(4):cube('Tank underside emboss '+str(side)+' '+str(j),(.58+j*.075,side*.23,.290),(.034,.25,.008),'Fuel tank coated steel',.004,'Underbody')
tube('Fuel filler neck',[(.86,-.49,.40),(1.05,-.56,.49),(1.27,-.62,.62),(1.51,-.68,.80)],.020,'Chassis steel')

# Independent rear arms connect the hubs to the rear crossmember; there is no rear drivetrain.
beam('Rear suspension crossmember',(XR,-.46,.320),(XR,.46,.320),.073,.058)
for side in [-1,1]:
    beam('Rear trailing arm '+str(side),(.78,side*.60,.272),(XR,side*.644,.295),.058,.039)
    cylinder('Rear trailing arm pivot bush '+str(side),(.79,side*.60,.281),.035,.060,'Rubber','Underbody',axis=(0,1,0))
    for k,dx in enumerate([-.105,.125]):
        beam('Rear lower lateral control link '+str(side)+' '+str(k),(XR+dx,side*.30,.291),(XR+dx*.32,side*.650,.287),.033,.028)
        bolt('Rear link mounting bolt '+str(side)+' '+str(k),(XR+dx,side*.31,.267),.009)
    beam('Rear upper camber link '+str(side),(XR+.06,side*.38,.477),(XR+.03,side*.624,.425),.026,.026)
    rod('Rear damper '+str(side),(XR+.02,side*.623,.322),(XR+.063,side*.590,.598),.023)
    coil=[]
    for k in range(181):
        t=k/180;a=2*pi*5*t;coil.append((XR+.067+.056*cos(a),side*.583+.056*sin(a),.420+.205*t))
    curve('Rear coil spring '+str(side),coil,.007,'Chassis steel','Underbody')
    bolt('Rear lower shock bolt '+str(side),(XR+.02,side*.623,.314),.010,axis=(0,1,0))
tube('Rear stabilizer bar',[(XR+.06,-.61,.35),(XR-.17,-.46,.336),(XR-.21,-.26,.324),(XR-.21,.26,.324),(XR-.17,.46,.336),(XR+.06,.61,.35)],.009,'Chassis steel')

# Factory-style single exhaust: front converter, centre pipe/resonator, rear silencer.
tube('Exhaust front downpipe',[(-1.80,.10,.57),(-1.82,.10,.38),(-1.69,.10,.251),(-1.32,.095,.236)],.023)
converter=smooth_mesh(cube('Catalytic converter lower shell',(-1.04,.08,.240),(.37,.135,.105),'Exhaust stainless',.046,'Underbody'))
for j in range(7):cube('Converter shield louvre '+str(j),(-1.18+j*.044,.08,.183),(.015,.081,.006),'Heat shield aluminium',.003,'Underbody')
tube('Centre exhaust pipe',[(-1.25,.09,.234),(-.83,.07,.230),(-.54,.01,.229),(.04,-.025,.230),(.39,-.04,.235),(.99,-.045,.239),(1.22,-.16,.243),(1.40,-.45,.245),(1.51,-.48,.252)],.023)
rod('Centre exhaust resonator',(-.36,.005,.231),(.02,-.022,.231),.052,'Exhaust stainless')
muffler=smooth_mesh(cube('Rear oval muffler shell',(1.72,-.47,.291),(.47,.285,.196),'Exhaust stainless',.085,'Underbody'))
for x in [1.493,1.947]:
    pts=[(x,-.47+.128*cos(a),.291+.080*sin(a)) for a in [2*pi*k/96 for k in range(96)]]
    curve('Muffler rolled seam '+str(x),pts,.003,'Exhaust stainless','Underbody',True)
tube('Exhaust tailpipe',[(1.93,-.47,.282),(2.04,-.49,.247),(2.192,-.51,.225)],.026)
rod('Tailpipe dark inner bore',(2.184,-.510,.225),(2.197,-.510,.224),.021,'Black trim')
for k,(x,y,z) in enumerate([(-.71,.045,.23),(.10,-.03,.23),(1.34,-.37,.25),(1.83,-.48,.29)]):
    rod('Exhaust hanger pin '+str(k),(x,y,z),(x,y+.073,z+.050),.006,'Exhaust stainless')
    cube('Exhaust rubber hanger '+str(k),(x,y+.082,z+.070),(.033,.025,.051),'Rubber',.01,'Underbody')
for k,x in enumerate([-.73,.075,1.385]):
    cylinder('Exhaust joint flange '+str(k),(x,.025 if x<1 else -.45,.231 if x<1 else .247),.038,.014,'Exhaust stainless','Underbody',axis=(1,0,0),vertices=48)

# Corrugated heat shields are above the exhaust and under the fuel tank.
for name,xa,xb,yy,width,z in [('Centre tunnel heat shield',-.66,.44,0,.25,.304),('Fuel tank exhaust heat shield',.44,1.04,-.015,.32,.278),('Rear muffler heat shield',1.44,1.99,-.47,.36,.403)]:
    v=[];f=[];nn=80
    for i in range(nn):
        x=lerp(xa,xb,i/(nn-1));zz=z+.003*cos(i*pi)
        for y in [yy-width/2,yy-width*.37,yy+width*.37,yy+width/2]:v.append((x,y,zz+(0 if abs(y-yy)<width*.45 else .018)))
    for i in range(nn-1):
        for j in range(3):a=i*4+j;f.append((a,a+4,a+5,a+1))
    shield=mesh(name,v,f,'Heat shield aluminium','Underbody',False)
    sol=shield.modifiers.new('Shield sheet thickness','SOLIDIFY');sol.thickness=.001

# Brake/fuel hard lines and clips run on the protected driver-side floor edge.
for k in range(3):
    pts=[(-1.0,-.555-k*.016,.309),(-.80,-.555-k*.016,.273),(.32,-.555-k*.016,.274),(.56,-.555-k*.016,.454),(.97,-.555-k*.016,.458)]
    tube('Underfloor hydraulic and fuel hard line '+str(k),pts,.003,'Fastener zinc')
for j,x in enumerate([-.7,-.34,.05,.34]):cube('Underfloor line retaining clip '+str(j),(x,-.573,.270),(.022,.072,.014),'Black trim',.003,'Underbody')

# Trunk spare-wheel well is pressed steel visible from below, with drain and ribs.
well=uv_sphere('Pressed spare-wheel well',(1.67,.12,.400),(.335,.333,.158),'Underbody e-coat','Underbody')
cylinder('Spare well drain plug',(1.67,.12,.241),.021,.007,'Rubber','Underbody',axis=(0,0,1),vertices=32)
for j in range(8):
    a=2*pi*j/8
    pts=[]
    for k in range(20):
        r=lerp(.08,.29,k/19);pts.append((1.67+r*cos(a),.12+r*sin(a),.400-.158*sqrt(max(0,1-(r/.335)**2))-.002))
    curve('Spare well radial emboss '+str(j),pts,.006,'Underbody e-coat','Underbody')

root['underbody_note']='Photo and OEM-diagram based mechanical reconstruction: transverse powertrain, front halfshafts, independent suspension, stamped floorpan, tank and single exhaust. Internal dimensions are approximate.'
save()
result={'removed_occluding_bottom_faces':len(bottom),'underbody_parts':len(collection('Underbody').objects),'saved':bpy.data.filepath}
