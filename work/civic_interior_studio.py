from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())

for side in [-1,1]:
    y=side*.342
    cube('Front cloth seat cushion '+str(side),(.085,y,.492),(.510,.439,.128),'Seat fabric',.052,'Interior')
    cube('Front seat cushion inset '+str(side),(.065,y,.557),(.373,.272,.020),'Seat fabric',.010,'Interior')
    for offset in [-.184,.184]:
        uv_sphere('Seat cushion side bolster '+str(side)+' '+str(offset),(.078,y+offset,.555),(.241,.045,.054),'Seat piping','Interior')
    back=cube('Front seat backrest '+str(side),(.392,y,.840),(.141,.434,.573),'Seat fabric',.055,'Interior',rotation=(0,.15,0))
    for offset in [-.182,.182]:
        bolster=uv_sphere('Seat back side bolster '+str(side)+' '+str(offset),(.328,y+offset,.854),(.075,.046,.249),'Seat piping','Interior')
        bolster.rotation_euler[1]=.15
    for offset in [-.073,.073]:
        cylinder('Headrest post '+str(side)+' '+str(offset),(.447,y+offset,1.161),.008,.10,'Chrome','Interior',axis=(0,0,1),vertices=16)
    cube('Front head restraint '+str(side),(.467,y,1.220),(.153,.244,.160),'Seat fabric',.035,'Interior',rotation=(0,.15,0))
    seams=[]
    for yy in [y-.137,y+.137]:
        seams.append([(.319+lerp(-.033,.035,k/25),yy,lerp(.647,1.095,k/25)) for k in range(26)])
    multi_curve('Front seat stitch seams '+str(side),seams,.0012,'Seat piping','Interior')
    cube('Seat runner '+str(side),(.16,y,.401),(.54,.29,.055),'Black trim',.008,'Interior')
    cube('Door interior panel '+str(side),(-.018,side*.650,.647),(1.165,.048,.417),'Cabin charcoal',.047,'Interior')
    cube('Door armrest '+str(side),(.031,side*.607,.716),(.384,.085,.062),'Seat piping',.021,'Interior')
    cube('Interior door pull '+str(side),(-.166,side*.594,.771),(.091,.016,.022),'Alloy',.006,'Interior')
    curve('Shoulder belt '+str(side),[(.568,side*.592,1.22),(.534,side*.538,.984),(.444,side*.520,.60)],.014,'Cabin charcoal','Interior')

cube('Rear bench seat cushion',(.984,0,.527),(.463,1.171,.128),'Seat fabric',.053,'Interior')
cube('Rear bench backrest',(1.224,0,.760),(.140,1.162,.440),'Seat fabric',.049,'Interior',rotation=(0,.20,0))
for side in [-1,1]:
    cube('Rear head restraint '+str(side),(1.282,side*.364,1.025),(.127,.240,.112),'Seat fabric',.032,'Interior')
curve('Rear bench split seam',[(1.152,.10,.587),(1.164,.10,.792),(1.196,.10,.939)],.002,'Seat piping','Interior')
cube('Rear parcel shelf',(1.382,0,.930),(.335,1.199,.025),'Cabin charcoal',.023,'Interior')
cube('Dashboard main casting',(-.638,0,.770),(.461,1.302,.191),'Cabin charcoal',.060,'Interior')
dashverts=[(-.924,-.66,.872),(-.924,.66,.872),(-.513,.64,.827),(-.513,-.64,.827),(-.469,-.61,.733),(-.469,.61,.733)]
mesh('Dashboard top and front roll',dashverts,[(0,1,2,3),(3,2,5,4)],'Cabin charcoal','Interior')
cube('Instrument binnacle',(-.600,-.338,.860),(.213,.392,.115),'Cabin charcoal',.039,'Interior')
for yy,r in [(-.429,.031),(-.341,.045),(-.245,.029)]:
    cylinder('Analog gauge bezel '+str(yy),(-.485,yy,.854),r+.004,.008,'Black trim','Interior',axis=(1,0,.05))
    cylinder('Analog gauge face '+str(yy),(-.480,yy,.854),r,.002,'Cabin charcoal','Interior',axis=(1,0,.05))
    curve('Analog gauge needle '+str(yy),[(-.477,yy,.854),(-.477,yy-r*.45,.854+r*.55)],.0011,'Plate white','Interior')

# Three-spoke steering wheel and steering column.
c=Vector((-.379,-.342,.872));normal=Vector((.938,0,.347));right=Vector((0,1,0));up=normal.cross(right)
ring=[tuple(c+.166*(right*cos(a)+up*sin(a))) for a in [2*pi*k/96 for k in range(96)]]
curve('Stock steering wheel rim',ring,.013,'Cabin charcoal','Interior',True)
for a in [0,pi,3*pi/2]:
    curve('Steering wheel spoke '+str(a),[tuple(c),tuple(c+.137*(right*cos(a)+up*sin(a)))],.019,'Cabin charcoal','Interior')
hub=cube('Steering airbag hub',tuple(c),(.062,.143,.112),'Cabin charcoal',.027,'Interior',rotation=(0,.30,0))
emblem('Steering wheel Honda H',tuple(c+normal*.036),.019,.022,tuple(normal),(0,1,0),'Interior')
cylinder('Steering column',tuple(c-normal*.14),.037,.27,'Black trim','Interior',axis=tuple(normal))
cube('Centre dashboard fascia',(-.464,.13,.757),(.018,.231,.238),'Seat piping',.023,'Interior')
cube('Factory radio face',(-.451,.13,.794),(.010,.191,.056),'Black trim',.005,'Interior')
cube('Radio display',(-.444,.12,.808),(.003,.102,.014),'Alloy recess',.002,'Interior')
for yy in [.048,.131,.214]:
    cylinder('Climate control dial '+str(yy),(-.444,yy,.727),.020,.009,'Black trim','Interior',axis=(1,0,0),vertices=32)
for side in [-1,1]:
    cube('Outer dash vent '+str(side),(-.492,side*.541,.802),(.015,.137,.060),'Black trim',.011,'Interior')
cube('Centre floor console',(.050,0,.438),(.801,.219,.168),'Cabin charcoal',.035,'Interior')
cube('Gearshift boot',(-.13,0,.530),(.14,.146,.073),'Rubber',.030,'Interior')
cylinder('Manual gear lever',(-.146,0,.585),.009,.14,'Chrome','Interior',axis=(-.15,0,1),vertices=24)
uv_sphere('Manual shift knob',(-.155,0,.662),(.026,.026,.029),'Black trim','Interior')
cube('Console armrest',(.35,0,.555),(.283,.195,.080),'Seat piping',.025,'Interior')
cube('Inner roof lining',(.265,0,1.354),(.713,1.032,.012),'Seat fabric',.026,'Interior')
uv_sphere('Interior rearview mirror',(-.660,0,1.199),(.027,.108,.041),'Black trim','Interior')
curve('Interior mirror stalk',[(-.701,0,1.263),(-.676,0,1.218)],.006,'Black trim','Interior')

# Neutral studio, kept outside the vehicle hierarchy for clean export.
floor=cube('Studio ground',(0,0,-.044),(200,200,.08),'Floor',0,'Studio');floor.parent=None
world=bpy.data.worlds.new('Civic studio environment') if not bpy.data.worlds.get('Civic studio environment') else bpy.data.worlds['Civic studio environment']
bpy.context.scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.29,.32,.36,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.32

def area_light(name,loc,power,size,shape='DISK',size_y=None):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape=shape;data.size=size
    if size_y is not None:data.size_y=size_y
    obj=bpy.data.objects.new(name,data);collection('Studio').objects.link(obj);obj.location=loc;aim(obj,(0,0,.65))
    return obj
area_light('Studio key softbox',(-3.8,-4.0,5.5),1900,4.8,'RECTANGLE',3.0)
area_light('Studio right fill',(1.2,3.1,3.9),1550,4.4,'RECTANGLE',3.0)
area_light('Studio roof strip',(.4,-.4,5.6),1600,5.2,'RECTANGLE',1.8)
area_light('Studio rear rim',(3.7,-1.4,3.4),1450,3.0,'RECTANGLE',2.0)
area_light('Studio front fascia fill',(-4.1,.7,2.1),650,2.5)

def camera(name,loc,at,ortho=None,lens=57):
    data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);collection('Studio').objects.link(obj)
    obj.location=loc;aim(obj,at);data.lens=lens;data.clip_start=.05;data.clip_end=300
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    return obj
front=camera('Camera - Front three quarter',(-6.45,-6.65,3.0),(0,0,.73),lens=58)
camera('Camera - Rear three quarter',(6.5,-6.3,2.8),(0,0,.73),lens=58)
camera('Camera - Side elevation',(0,-9,.70),(0,0,.70),ortho=5.16)
camera('Camera - Front elevation',(-9,0,.71),(0,0,.71),ortho=2.24)
camera('Camera - Rear elevation',(9,0,.71),(0,0,.71),ortho=2.24)
scene=bpy.context.scene;scene.camera=front
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=True
device_info=[]
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for dev in prefs.devices:
        dev.use=dev.type=='OPTIX'
        device_info.append({'name':dev.name,'type':dev.type,'use':dev.use})
    scene.cycles.device='GPU'
except Exception as error:
    scene.cycles.device='CPU';device_info.append({'fallback':str(error)})
scene.render.resolution_x=1400;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except:pass
scene.view_settings.exposure=-.4
scene.render.filepath=str(OUT/'Civic_2004_front.png')
scene.render.fps=24
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.shading.type='MATERIAL';space.region_3d.view_perspective='CAMERA'
        space.overlay.show_overlays=False
bpy.ops.object.select_all(action='DESELECT')
root=bpy.data.objects['Civic 2004 EX - Vehicle'];root.select_set(True);bpy.context.view_layer.objects.active=root
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'interior and studio','objects':len(scene.objects),'render_device':device_info,'active_camera':scene.camera.name}
