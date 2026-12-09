from pathlib import Path
exec(Path(r'work/civic_v7_common.py').read_text(),globals())
scene=bpy.data.scenes['Civic - Exterior'];bpy.context.window.scene=scene
camera('Camera - Grille detail',(-3.70,-.58,1.07),(-2.17,0,.687),ortho=1.02)
camera('Camera - Mirror plan',(-.77,-.03,3.0),(-.77,-.03,.98),ortho=2.30)
camera('Camera - Driver mirror angle',(.07,-1.75,1.55),(-.765,-.875,1.023),ortho=.52)
camera('Camera - Passenger mirror angle',(.07,1.75,1.55),(-.765,.875,1.023),ortho=.52)
source=Path(r'work/civic-v7-source.blend')
if not source.exists():bpy.data.libraries.write(str(source),set(root.children_recursive)|{root,bpy.data.objects['Reference body surface']},fake_user=True,compress=True)
save()
result={'file':bpy.data.filepath,'source':str(source)}
