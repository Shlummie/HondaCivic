import bpy,json
from pathlib import Path
work=Path(r'work')
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=64;scene.cycles.use_denoising=True
jobs=json.loads((work/'civic-optimize-render-jobs.json').read_text(encoding='utf-8-sig'))
done=[]
for cam,filename,w,h in jobs:
    scene.camera=bpy.data.objects[cam];scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(work/filename);bpy.ops.render.render(write_still=True);done.append(scene.render.filepath)
    (work/'civic-optimize-render-progress.json').write_text(json.dumps(done))
result={'renders':done}
