import bpy,json
from pathlib import Path
from mathutils import Vector
WORK=Path(r'work')
s=bpy.context.scene
views=[]
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;r=sp.region_3d
        views.append({'width':area.width,'height':area.height,'view_matrix':[list(row) for row in r.view_matrix],'perspective':r.view_perspective,'lens':sp.lens,'shading':sp.shading.type,'view_location':list(r.view_location),'distance':r.view_distance})
result={'scene':s.name,'filepath':bpy.data.filepath,'camera':s.camera.name if s.camera else None,'views':views,'cameras':[{'name':o.name,'location':list(o.location),'rotation':list(o.rotation_euler),'type':o.data.type,'scale':o.data.ortho_scale,'lens':o.data.lens} for o in s.objects if o.type=='CAMERA']}
(WORK/'civic-windshield-context.json').write_text(json.dumps(result,indent=2))
