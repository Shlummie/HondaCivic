import bpy
bpy.context.window.scene=bpy.data.scenes['Civic - Underbody inspection']
result={'scene':bpy.context.scene.name,'objects':len(bpy.context.scene.objects),'has_floor':'Studio ground' in bpy.context.scene.objects,'camera':bpy.context.scene.camera.name}
