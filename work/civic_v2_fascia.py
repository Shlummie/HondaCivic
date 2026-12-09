from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
body=bpy.data.objects['Formed body shell']
mat('Grille matte',(.003,.004,.005),0,.76)
mat('Amber lens',(.80,.16,.003),.03,.11,.35,.3)
mat('Lens white',(.70,.76,.79),.10,.16,.5,.2)

def plane_patch(name,boundary,axis,offset,mt,group='Lights',rings=16):
    projected=[face_project(p,axis,offset) for p in boundary]
    obj=patch(name,projected,mt,group,rings=rings)
    for v in obj.data.vertices:v.co=face_project(v.co,axis,offset)
    obj.data.update();return obj

def front_opening(name,yz,back_offset=.065):
    smooth=smooth_points([(0,y,z) for y,z in yz],8,True)
    yz=[(y,z) for x,y,z in smooth]
    boolean_difference(body,prism_x(name+' cutting tool',yz,-2.5,-1.50))
    plane_patch(name+' deep shadow',[(0,y,z) for y,z in yz],'front',-back_offset,'Grille matte','Trim')
    return [(0,y,z) for y,z in yz]

# Rounded U-shaped upper grille, with OEM honeycomb rather than rectangular slats.
grille=[(-.403,.753),(-.377,.676),(-.330,.625),(-.247,.611),(0,.610),(.247,.611),(.330,.625),(.377,.676),(.403,.753),(.12,.748),(-.12,.748)]
grilleboundary=front_opening('OEM upper grille',grille,.072)
curve('Upper grille fine edge',[face_project(p,'front',.0004) for p in grilleboundary],.0025,'Black trim','Trim',True)
hexpaths=[];r=.015
for row in range(6):
    z=.632+row*.0230
    for col in range(-13,14):
        y=col*.026+(row%2)*.013
        limit=.290+.6*(z-.635)
        if abs(y)+r>limit:continue
        coords=[face_project((0,y+r*cos(pi/6+k*pi/3),z+r*sin(pi/6+k*pi/3)),'front',-.038) for k in range(7)]
        hexpaths.append(coords)
multi_curve('OEM upper grille honeycomb cells',hexpaths,.00105,'Black trim','Trim')
emblem('Front Honda emblem',face_project((0,0,.682),'front',.006),.076,.081,(-1,0,0),(0,-1,0))

# Separate openings retain curved, substantial painted dividers in the bumper itself.
centre=[(-.421,.384),(-.400,.402),(.400,.402),(.421,.384),(.453,.271),(.406,.247),(-.406,.247),(-.453,.271)]
front_opening('Central lower air intake',centre,.100)
for side in [-1,1]:
    yz=[(side*y,z) for y,z in [(.492,.398),(.687,.425),(.709,.403),(.678,.313),(.628,.282),(.491,.267),(.474,.290)]]
    front_opening('Rounded side bumper opening '+str(side),yz,.087)
    for z in [.287,.328,.369]:
        curve('Lower radiator vanes '+str(side)+' '+str(z),[face_project((0,side*y,z),'front',-.075) for y in [lerp(.025,.38,i/55) for i in range(56)]],.0024,'Grille matte','Trim')

head=[(.384,.625),(.413,.699),(.512,.749),(.717,.787),(.760,.770),(.793,.717),(.802,.662),(.727,.637),(.507,.620)]
def reflector(name,yc,zc,r):
    v=[];f=[];n=96;nr=12
    for j in range(nr+1):
        t=j/nr;rad=r*t
        for k in range(n):
            a=2*pi*k/n;y=yc+rad*cos(a);z=zc+rad*sin(a)
            surface=Vector(face_project((0,y,z),'front',0))
            # A deeply concave, faceted halogen reflector, flush at its outer rim.
            depth=.008+.043*(1-t*t)
            v.append((surface.x+depth,y,z))
    for j in range(nr):
        f.extend((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n))
    mesh(name,v,f,'Reflector','Lights',False)
    curve(name+' rim',[face_project((0,yc+r*cos(a),zc+r*sin(a)),'front',-.006) for a in [2*pi*k/96 for k in range(96)]],.0018,'Chrome','Lights',True)
    p=Vector(face_project((0,yc,zc),'front',-.023))
    uv_sphere(name+' bulb',tuple(p),(.009,.006,.006),'Lamp glass','Lights')

for side in [-1,1]:
    outline=smooth_points([(0,side*y,z) for y,z in head],8,True)
    boolean_difference(body,prism_x('Shaped headlamp opening',[(y,z) for x,y,z in outline],-2.5,-1.50))
    plane_patch('Headlight inner black housing '+str(side),outline,'front',-.060,'Black trim')
    reflector('Main halogen reflector '+str(side),side*.638,.712,.064)
    reflector('Inner high beam reflector '+str(side),side*.466,.674,.044)
    amber=[(0,side*y,z) for y,z in [(.752,.750),(.781,.720),(.787,.680),(.759,.663),(.739,.690)]]
    plane_patch('Amber indicator optic '+str(side),amber,'front',-.007,'Amber lens',rings=10)
    paths=[]
    for y in [.747+i*.006 for i in range(6)]:
        paths.append([face_project((0,side*y,z),'front',-.004) for z in [.689,.704,.720]])
    multi_curve('Amber lens ribbing '+str(side),paths,.00065,'Amber lens','Lights')
    lens=plane_patch('Facelift molded clear headlight cover '+str(side),outline,'front',.0016,'Lamp glass',rings=25)
    applied_solidify(lens,.0012)
    curve('Headlight black edge seal '+str(side),[face_project(p,'front',.0005) for p in outline],.0023,'Panel gaps','Lights',True)

# OEM triangular rear lamp fits the rear corner; all layers follow the same surface.
ref=bpy.data.objects['Reference body surface']
def radial_surface(theta,z,offset=.004):
    radial=Vector((cos(theta),sin(theta),0));centre=Vector((1.10,0,z))
    ok,p,n,i=ref.ray_cast(centre+radial*4,-radial)
    if not ok:raise ValueError('Rear lamp projection missed')
    return tuple(p+radial*offset)

for side in [-1,1]:
    xyz=[(2.17,side*.443,.941),(2.05,side*.706,.880),(1.905,side*.828,.688),(2.025,side*.794,.662),(2.17,side*.535,.650),(2.19,side*.408,.674)]
    boundary=smooth_points([(math.atan2(y,x-1.1),z,0) for x,y,z in xyz],14,True)
    n=len(boundary)
    inner=[radial_surface(p[0],p[1],-.060) for p in boundary]
    outer=[radial_surface(p[0],p[1],.060) for p in boundary]
    cutter=mesh('Curved tail lamp cavity cutter',inner+outer,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],None,'Construction',False)
    boolean_difference(body,cutter)
    centre=sum((Vector(p) for p in boundary),Vector())/n
    for label,offset,mt in [('Tail lamp inner reflector',-.037,'Red backing'),('Tail lamp red outer cover',.005,'Red lens')]:
        v=[];f=[];rings=35
        for j in range(rings):
            t=j/rings
            for p in boundary:
                uv=Vector(p).lerp(centre,t);v.append(radial_surface(uv.x,uv.y,offset))
            if j:
                a=(j-1)*n;b=j*n;f.extend((a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n))
        v.append(radial_surface(centre.x,centre.y,offset));a=(rings-1)*n;c=len(v)-1
        f.extend((a+i,a+(i+1)%n,c) for i in range(n))
        mesh(label+' '+str(side),v,f,mt,'Lights')
    curve('Rear lamp fine perimeter seal '+str(side),[radial_surface(p[0],p[1],.002) for p in boundary],.002,'Panel gaps','Lights',True)
    for label,yc,zc,r,mt in [('Upper stop reflector',.535,.855,.052,'Red optic'),('Lower signal reflector',.650,.735,.043,'Red optic'),('Clear reverse lamp',.477,.741,.038,'Lens white')]:
        b=[face_project((0,side*yc+r*cos(a),zc+r*sin(a)),'rear',.008 if mt=='Lens white' else -.010) for a in [2*pi*k/96 for k in range(96)]]
        optic=patch(label+' '+str(side),b,mt,'Lights',rings=12)
        for v in optic.data.vertices:v.co=face_project(v.co,'rear',.008 if mt=='Lens white' else -.010)
        optic.data.update()
        for rr in [.76,.9]:
            curve(label+' refracting ring '+str(side)+' '+str(rr),[face_project((0,side*yc+r*rr*cos(a),zc+r*rr*sin(a)),'rear',.009 if mt=='Lens white' else -.008) for a in [2*pi*k/96 for k in range(96)]],.0008,'Chrome' if mt=='Lens white' else 'Red backing','Lights',True)
    flute=[]
    for z in [.676+i*.012 for i in range(7)]:
        flute.append([face_project((0,side*y,z),'rear',-.008) for y in [lerp(.555,.700,i/30) for i in range(31)]])
    multi_curve('Tail lamp optical ribbing '+str(side),flute,.00075,'Red backing','Lights')

plate=[(-.218,.812),(.218,.812),(.257,.767),(.238,.550),(.185,.505),(-.185,.505),(-.238,.550),(-.257,.767)]
plate=smooth_points([(0,y,z) for y,z in plate],6,True)
boolean_difference(body,prism_x('Rear plate recess',[(y,z) for x,y,z in plate],2.03,2.5))
plane_patch('Rear plate recess shadow',plate,'rear',-.090,'Black trim','Trim')
bevel(body,.004,3)

# True shut lines and stamped side creases follow the finished skin.
for side in [-1,1]:
    door=[(-.928,.953),(-.887,.861),(-.863,.600),(-.806,.277),(-.752,.228),(.423,.233),(.520,.270),(.547,.624),(.520,.976)]
    curve('Long coupe door shut line '+str(side),[face_project((x,side*.9,z),'side',.0004) for x,yy,z in smooth_points([(x,0,z) for x,z in door],15)],.00125,'Panel gaps','Trim')
    for name,xz in [('Front bumper fender seam',[(-1.915,.652),(-1.977,.585),(-2.107,.567)]),('Rear bumper quarter seam',[(1.604,.552),(1.846,.541),(2.096,.546)])]:
        curve(name+' '+str(side),[face_project((x,side*.9,z),'side',.0005) for x,yy,z in smooth_points([(x,0,z) for x,z in xz],25)],.0014,'Panel gaps','Trim')
    hood=[face_project((lerp(-.955,-2.10,i/90),side*lerp(.714,.405,i/90),0),'top',.0003) for i in range(91)]
    curve('Hood panel gap '+str(side),hood,.00125,'Panel gaps','Trim')
    crease=[face_project((lerp(-1.88,1.95,i/180),side*.9,top_at(lerp(-1.88,1.95,i/180))-.191),'side',.0001) for i in range(181)]
    curve('Stamped shoulder crease '+str(side),crease,.0009,'Paint','Body')
    sill=[face_project((lerp(-.97,.83,i/110),side*.9,.233),'side',.0003) for i in range(111)]
    curve('Rocker panel upper fold '+str(side),sill,.003,'Paint','Body')
    trunk=[face_project((x,side*y,z),'top' if x<2.03 else 'rear',.0005) for x,y,z in [(1.442,.719,0),(1.70,.711,0),(1.94,.562,0),(2.10,.443,.946),(2.12,.418,.815),(2.13,.371,.637),(2.13,.293,.551)]]
    curve('Trunk lid shut line '+str(side),smooth_points(trunk,12),.0015,'Panel gaps','Trim')
curve('Trunk lower shut line',[face_project((0,y,.551),'rear',.0005) for y in [lerp(-.293,.293,i/100) for i in range(101)]],.0015,'Panel gaps','Trim')

emblem('Rear Honda emblem',face_project((0,0,.924),'rear',.006),.060,.069,(1,0,0),(0,1,0))
text_obj('CIVIC rear badge','CIVIC',face_project((0,-.330,.866),'rear',.007),.026,'Chrome',(1,0,0),(0,1,0))
text_obj('EX rear badge','EX',face_project((0,.360,.622),'rear',.007),.027,'Chrome',(1,0,0),(0,1,0))
cube('Rear display plate backing',(2.097,0,.668),(.015,.323,.175),'Black trim',.007,'Trim')
cube('Rear display plate',(2.107,0,.668),(.003,.3048,.1524),'Plate white',.004,'Trim')
text_obj('Rear plate CIVIC','CIVIC',(2.110,0,.661),.051,'Plate ink',(1,0,0),(0,1,0))
text_obj('Rear plate year','HONDA  /  2004',(2.110,0,.724),.014,'Plate ink',(1,0,0),(0,1,0))
platex=face_project((0,0,.469),'front',.008)[0]
cube('Front plate bracket',(platex,0,.469),(.012,.323,.166),'Black trim',.008,'Trim')
cube('Front display plate',(platex-.008,0,.469),(.003,.3048,.1524),'Plate white',.005,'Trim')
text_obj('Front plate CIVIC','CIVIC',(platex-.011,0,.462),.051,'Plate ink',(-1,0,0),(0,-1,0))
text_obj('Front plate year','HONDA  /  2004',(platex-.011,0,.524),.014,'Plate ink',(-1,0,0),(0,-1,0))
for side in [-1,1]:
    cylinder('Front plate screw '+str(side),(platex-.012,side*.11,.531),.0032,.002,'Chrome','Trim',axis=(1,0,0),vertices=16)
    cylinder('Rear plate screw '+str(side),(2.111,side*.11,.732),.0032,.002,'Chrome','Trim',axis=(1,0,0),vertices=16)
save()
result={'stage':'reference shaped fascia and lamps','objects':len(bpy.context.scene.objects)}
