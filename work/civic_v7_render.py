import bpy,json
from pathlib import Path
work=Path(r'work')
s=bpy.data.scenes['Civic - Exterior'];bpy.context.window.scene=s
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=64;s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
completed=[]
for cam,file,w,h in json.loads((work/'civic-v7-render-jobs.json').read_text(encoding='utf-8-sig')):
    s.camera=bpy.data.objects[cam];s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(work/file)
    bpy.ops.render.render(write_still=True);completed.append(s.render.filepath)
    (work/'civic-v7-render-progress.json').write_text(json.dumps(completed))
result={'renders':completed}
