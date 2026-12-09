from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
bpy.context.window.scene=bpy.data.scenes['Civic - Exterior'];scene=bpy.context.scene
scene.cycles.samples=96
root['revision']='5 - fitted headlamps and side mirrors; red solid-roof coupe'
root['accuracy']='Photo reconstruction at full vehicle scale. Components and optics are approximate, not factory CAD or a certified optical design.'
scene.camera=bpy.data.objects['Camera - Front three quarter']
scene.render.resolution_x=1800;scene.render.resolution_y=1150
scene.render.filepath=str(OUT/'Civic_Lights_Mirrors_Front.png')
save()
result={'file':bpy.data.filepath,'objects':len(root.children_recursive)+1,'inspection_scenes':[s.name for s in bpy.data.scenes]}
