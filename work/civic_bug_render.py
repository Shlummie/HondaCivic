import bpy,json
from pathlib import Path
WORK=Path(r'work')
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
jobs=[('Camera - Front elevation','Civic_Audit_Front.png',1300,800),('Camera - Rear elevation','Civic_Audit_Rear.png',1300,800),('Camera - Passenger side inspection','Civic_Audit_Passenger.png',1400,900),('Camera - Underbody','Civic_Audit_Underbody.png',1400,950),('Camera - Window joint','Civic_Audit_Window_Joint.png',1200,900)]
done=[]
for camera,file,w,h in jobs:
    scene.camera=bpy.data.objects[camera];scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.cycles.samples=48;scene.cycles.use_denoising=True
    scene.render.filepath=str(WORK/file);bpy.ops.render.render(write_still=True);done.append(str(WORK/file))
    (WORK/'civic-bug-render-progress.json').write_text(json.dumps(done))
scene.camera=bpy.data.objects['Camera - Front three quarter']
result={'renders':done}
