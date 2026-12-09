from pathlib import Path
exec(Path(r'work/civic_common.py').read_text(),globals())

def lathe_wheel(name, axle, side, profile, material_name, segments=128):
    v=[];f=[]
    for d,r in profile:
        for k in range(segments):
            a=2*pi*k/segments
            v.append((axle+r*cos(a),side*(TRACK/2+d),max(.002,WZ+r*sin(a))))
    for j in range(len(profile)):
        nj=(j+1)%len(profile)
        for k in range(segments):
            nk=(k+1)%segments
            f.append((j*segments+k,j*segments+nk,nj*segments+nk,nj*segments+k))
    return mesh(name,v,f,material_name,'Wheels')

for axle_name,axle in [('F',XF),('R',XR)]:
    for side,side_name in [(-1,'L'),(1,'R')]:
        label=axle_name+side_name
        previous=set(bpy.data.objects)
        center=(axle,side*TRACK/2,WZ)
        wheel=bpy.data.objects.new('Wheel '+label+' - 15 inch assembly',None)
        collection('Wheels').objects.link(wheel);wheel.parent=bpy.data.objects['Civic 2004 EX - Vehicle'];wheel.location=center
        wheel['tire_width_m']=.195;wheel['rim_diameter_m']=.381;wheel['bolt_pattern']='4x100';wheel['tire_size']='195/60 R15'
        profile=[(-.080,.187),(-.092,.205),(-.0975,.241),(-.096,.270),(-.087,.291),(-.073,.304),(-.045,.3075),(0,.3075),(.045,.3075),(.073,.304),(.087,.291),(.096,.270),(.0975,.241),(.092,.205),(.080,.187),(.073,.184),(-.073,.184)]
        tire=lathe_wheel('195-60R15 tire '+label,axle,side,profile,'Rubber')
        rim_profile=[(-.078,.1905),(-.083,.1955),(-.078,.199),(-.070,.199),(-.062,.191),(-.060,.176),(.058,.176),(.070,.184),(.080,.191),(.084,.1985),(.078,.201),(.068,.200),(.062,.191),(-.060,.1905)]
        lathe_wheel('15x6 alloy rim barrel '+label,axle,side,rim_profile,'Alloy')
        lathe_wheel('Machined outer rim lip '+label,axle,side,[(.078,.191),(.084,.194),(.084,.199),(.077,.201),(.073,.198)],'Chrome')
        lathe_wheel('Wheel inner painted well '+label,axle,side,[(-.063,.171),(.060,.171),(.068,.177),(-.063,.179)],'Alloy recess')
        # The 2004 coupe EX wheel has five broad spokes and four lug nuts.
        for spoke in range(5):
            a=pi/2+2*pi*spoke/5
            outline=[(.054,-.37),(.102,-.27),(.182,-.155),(.191,-.075),(.184,.132),(.118,.24),(.063,.32)]
            points=[]
            for d in [.045,.081]:
                for r,da in outline:
                    points.append((axle+r*cos(a+da),side*(TRACK/2+d-.006*(r/.19)**2),WZ+r*sin(a+da)))
            n=len(outline)
            faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
            sp=mesh(f'Factory broad spoke {label} {spoke+1}',points,faces,'Alloy','Wheels')
            bevel(sp,.003,3)
        cylinder('Wheel hub '+label,(axle,side*(TRACK/2+.055),WZ),.073,.029,'Alloy','Wheels',axis=(0,side,0))
        cylinder('Centre cap rubber edge '+label,(axle,side*(TRACK/2+.083),WZ),.041,.004,'Alloy recess','Wheels',axis=(0,side,0))
        cylinder('Honda centre cap '+label,(axle,side*(TRACK/2+.085),WZ),.038,.004,'Alloy','Wheels',axis=(0,side,0))
        emblem('Wheel H '+label,(axle,side*(TRACK/2+.088),WZ),.032,.034,(0,side,0),(-side,0,0),'Wheels')
        for k in range(4):
            a=pi/4+pi/2*k;xx=axle+.05*cos(a);zz=WZ+.05*sin(a)
            cylinder(f'Lug recess {label} {k}',(xx,side*(TRACK/2+.086),zz),.0115,.003,'Alloy recess','Wheels',axis=(0,side,0))
            cylinder(f'Four lug bolt {label} {k}',(xx,side*(TRACK/2+.088),zz),.0075,.012,'Chrome','Wheels',axis=(0,side,0),vertices=6)
        a=math.radians(215)
        cylinder('Rubber valve stem '+label,(axle+.181*cos(a),side*(TRACK/2+.082),WZ+.181*sin(a)),.0038,.014,'Rubber','Wheels',axis=(0,side,0),vertices=12)
        # Front vented disc and caliper; the rear uses a drum as specified by Honda.
        if axle_name=='F':
            cylinder('10.3 inch ventilated front disc '+label,(axle,side*(TRACK/2+.014),WZ),.13081,.022,'Brake steel','Wheels',axis=(0,side,0),vertices=96)
            cylinder('Front rotor hat '+label,(axle,side*(TRACK/2+.028),WZ),.060,.014,'Alloy recess','Wheels',axis=(0,side,0))
            cube('Factory front brake caliper '+label,(axle+.101,side*(TRACK/2+.029),WZ+.011),(.060,.057,.114),'Brake steel',.012,'Wheels')
            for radius in [.085,.103,.121,.128]:
                curve(f'Rotor friction ring {label} {radius}',[(axle+radius*cos(t),side*(TRACK/2+.027),WZ+radius*sin(t)) for t in [2*pi*i/100 for i in range(100)]],.00055,'Alloy recess','Wheels',True)
        else:
            cylinder('7.8 inch rear drum '+label,(axle,side*(TRACK/2+.018),WZ),.09906,.041,'Alloy recess','Wheels',axis=(0,side,0),vertices=96)
            cylinder('Rear drum hub '+label,(axle,side*(TRACK/2+.043),WZ),.045,.015,'Brake steel','Wheels',axis=(0,side,0))
        # Tread channels and shallow diagonal sipes are modeled geometry.
        paths=[]
        for d in [-.054,-.019,.019,.054]:
            paths.append([(axle+.3078*cos(a),side*(TRACK/2+d),max(.002,WZ+.3078*sin(a))) for a in [2*pi*k/128 for k in range(129)]])
        for k in range(72):
            a=2*pi*k/72
            for lo,hi in [(-.074,-.056),(-.052,-.022),(-.015,.015),(.022,.052),(.056,.074)]:
                pts=[]
                for j in range(5):
                    d=lerp(lo,hi,j/4);aa=a+.095*j/4*(1 if d<0 else -1)
                    r=.3077-.003*max(0,(abs(d)-.05)/.024)
                    pts.append((axle+r*cos(aa),side*(TRACK/2+d),max(.002,WZ+r*sin(aa))))
                paths.append(pts)
        multi_curve('Circumferential tread and sipes '+label,paths,.0011,'Tread grooves','Wheels')
        for r in [.214,.277,.283]:
            curve(f'Molded sidewall ring {label} {r}',[(axle+r*cos(t),side*(TRACK/2+.095),WZ+r*sin(t)) for t in [2*pi*k/128 for k in range(128)]],.0008,'Rubber','Wheels',True)
        text_obj('Tire size embossing '+label,'195/60 R15',(axle,side*(TRACK/2+.098),WZ+.25),.012,'Rubber',(0,side,0),(-side,0,0),'Wheels')
        text_obj('Tire radial embossing '+label,'RADIAL TUBELESS',(axle,side*(TRACK/2+.098),WZ-.246),.010,'Rubber',(0,side,0),(-side,0,0),'Wheels')
        bpy.context.view_layer.update()
        for obj in set(bpy.data.objects)-previous:
            if obj==wheel:continue
            transform=obj.matrix_world.copy();obj.parent=wheel;obj.matrix_world=transform

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_EX_Coupe.blend'))
result={'stage':'stock wheels and brake hardware','wheel_centers_m':{'front_x':XF,'rear_x':XR,'track':TRACK},'objects':len(bpy.context.scene.objects)}
