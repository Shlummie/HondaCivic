import bpy,json
from pathlib import Path
base=Path(r'work')
s=bpy.data.scenes['Civic - Exterior'];bpy.context.window.scene=s
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=96;s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
completed=[]
for camera,name,width,height in json.loads((base/'civic-v6-render-jobs.json').read_text()):
    s.camera=bpy.data.objects[camera];s.render.resolution_x=width;s.render.resolution_y=height;s.render.filepath=str(base/name)
    bpy.ops.render.render(write_still=True)
    completed.append(s.render.filepath)
    (base/'civic-v6-render-progress.json').write_text(json.dumps(completed))
result={'renders':completed}
