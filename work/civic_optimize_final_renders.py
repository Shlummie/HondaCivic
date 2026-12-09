import bpy,json
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
work=OUT.parent.parent/'work'
jobs=[(0,'Camera - Front three quarter','Civic_Optimized_Front.png',1600,1022),
      (0,'Camera - Rear three quarter','Civic_Optimized_Rear.png',1600,1022),
      (0,'Camera - Grille detail','Civic_Optimized_Grille.png',1400,1000),
      (1,'Camera - Front three quarter','Civic_Optimized_LOD1.png',1000,639),
      (2,'Camera - Front three quarter','Civic_Optimized_LOD2.png',800,511)]
done=[]
available=[o.name for o in bpy.data.objects if o.type=='CAMERA']
assert all(camera in available for _,camera,_,_,_ in jobs),available
for level,camera,filename,width,height in jobs:
    scene=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=scene
    scene.camera=bpy.data.objects[camera]
    scene.render.engine='CYCLES';scene.cycles.device='GPU';scene.cycles.samples=64;scene.cycles.use_denoising=True
    scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(OUT/filename)
    bpy.ops.render.render(write_still=True);done.append(scene.render.filepath)
    (work/'civic-optimize-final-render-progress.json').write_text(json.dumps(done))
scene=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=scene
scene.camera=bpy.data.objects['Camera - Front three quarter'];scene.render.filepath=str(OUT/'Civic_Optimized_Front.png');scene.render.resolution_x=1600;scene.render.resolution_y=1022
result={'renders':done}
