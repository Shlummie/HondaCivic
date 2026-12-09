import bpy,json
from pathlib import Path
from mathutils import Vector
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
WORK=OUT.parent.parent/'work'
jobs=[(0,'Camera - Driver mirror angle','Civic_Audit_Driver_Mirror.png',1200,800),
      (0,'Camera - Passenger mirror angle','Civic_Audit_Passenger_Mirror.png',1200,800),
      (0,'Camera - Window joint','Civic_Audit_Window_Joint.png',1200,900),
      (0,'Camera - Rear three quarter','Civic_Optimized_Rear.png',1600,1022),
      (0,'Camera - Front three quarter','Civic_Optimized_Front.png',1600,1022),
      (0,'Camera - Grille detail','Civic_Optimized_Grille.png',1400,1000),
      (1,'Camera - Front three quarter','Civic_Optimized_LOD1.png',1000,639),
      (2,'Camera - Front three quarter','Civic_Optimized_LOD2.png',800,511)]
done=[]
for level,cam,file,w,h in jobs:
    s=bpy.data.scenes['Civic - Optimized LOD'+str(level)];bpy.context.window.scene=s;s.camera=bpy.data.objects[cam]
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=64;s.cycles.use_denoising=True
    target=WORK if file.startswith('Civic_Audit') else OUT;s.render.filepath=str(target/file)
    bpy.ops.render.render(write_still=True);done.append(str(target/file));(WORK/'civic-bug-final-render-progress.json').write_text(json.dumps(done))
s=bpy.data.scenes['Civic - Optimized LOD0'];bpy.context.window.scene=s;s.camera=bpy.data.objects['Camera - Front three quarter'];s.render.resolution_x=1600;s.render.resolution_y=1022;s.render.filepath=str(OUT/'Civic_Optimized_Front.png')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active;space.camera=s.camera;space.use_local_camera=False;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
notes=bpy.data.texts.get('Civic Optimized Model Notes');notes.clear();notes.write((OUT/'README.md').read_text());notes.use_fake_user=True
purged=bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'2004_Honda_Civic_Coupe_Optimized.blend'),compress=True)
result={'renders':done,'unused_datablocks_removed':purged}
