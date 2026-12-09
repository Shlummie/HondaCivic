from pathlib import Path
exec(Path(r'work/civic_v2_common.py').read_text(),globals())
obj=bpy.data.objects['Continuous roof and A B C pillar shell']
hits=[];tested=0
for rear in [False,True]:
    for t in [.15,.3,.5,.7,.85]:
        for u in [-.8,-.4,0,.4,.8]:
            if rear:x=lerp(.612,1.447,t)+.025*(1-u*u)*sin(pi*t);y=u*lerp(.579,.714,t)
            else:x=lerp(-.973,-.212,t)+.062*u*u*(1-t)+.008*u*u*t;y=u*lerp(.726,.579,t)
            glass=Vector(roof_project(x,y,0));ok,p,n,i=obj.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
            tested+=1
            if ok and abs(p.z-glass.z)<.01:hits.append({'rear':rear,'t':t,'u':u,'delta':p.z-glass.z})
result={'covered_window_samples':hits,'tested':tested,'roof_faces':len(obj.data.polygons)}
