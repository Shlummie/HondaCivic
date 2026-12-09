import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
WORK=Path(r'work')
s=bpy.data.scenes['Civic - Optimized LOD0'];context=json.loads((WORK/'civic-windshield-context.json').read_text());v=Matrix(context['views'][0]['view_matrix']).inverted()
old={'scene':bpy.context.window.scene,'camera':s.camera,'engine':s.render.engine,'w':s.render.resolution_x,'h':s.render.resolution_y,'file':s.render.filepath,'world':s.world,'look':s.view_settings.view_transform}
camera_data=bpy.data.cameras.new('Temporary windshield inspection');camera=bpy.data.objects.new('Temporary windshield inspection',camera_data);s.collection.objects.link(camera)
camera.matrix_world=v;camera.location=Vector((-.54,.40,1.16))+v.to_3x3()@Vector((0,0,5));camera_data.type='ORTHO';camera_data.ortho_scale=1.8
objects=list(s.objects);colors={o:o.color[:] for o in objects};display={p:getattr(s.display.shading,p) for p in ['light','color_type','show_shadows','show_cavity','background_type','background_color']}
try:
    bpy.context.window.scene=s;s.camera=camera;s.render.resolution_x=1400;s.render.resolution_y=950
    s.render.filepath=str(WORK/'Civic_Windshield_Surface.png');bpy.ops.render.render(write_still=True)
    for o in objects:
        if o.name=='LOD0 - Body':o.color=(.7,.015,.02,1)
        elif o.name=='LOD0 - Windows':o.color=(.01,.7,.85,1)
        elif o.name=='LOD0 - Exterior details':o.color=(.08,.55,.1,1)
        else:o.color=(.3,.3,.3,1)
    s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='FLAT';sh.color_type='OBJECT';sh.show_shadows=False;sh.show_cavity=False;sh.background_type='VIEWPORT';sh.background_color=(1,0,1)
    s.view_settings.view_transform='Standard';s.render.filepath=str(WORK/'Civic_Windshield_Object_ID.png');bpy.ops.render.render(write_still=True)
    result={'renders':[str(WORK/'Civic_Windshield_Surface.png'),str(WORK/'Civic_Windshield_Object_ID.png')],'camera_matrix':[list(row) for row in camera.matrix_world],'ortho_scale':camera_data.ortho_scale}
    (WORK/'civic-windshield-diagnostic.json').write_text(json.dumps(result,indent=2))
finally:
    for o,c in colors.items():o.color=c
    for p,value in display.items():setattr(s.display.shading,p,value)
    s.camera=old['camera'];s.render.engine=old['engine'];s.render.resolution_x=old['w'];s.render.resolution_y=old['h'];s.render.filepath=old['file'];s.view_settings.view_transform=old['look'];bpy.context.window.scene=old['scene']
    bpy.data.objects.remove(camera,do_unlink=True);bpy.data.cameras.remove(camera_data)
