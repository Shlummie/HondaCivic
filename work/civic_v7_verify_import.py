from pathlib import Path
code=Path(r'work/civic_red_verify_import.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Red','2004-Honda-Civic-Coupe-Grille-Mirrors').replace('2004_Honda_Civic_Coupe_Red','2004_Honda_Civic_Coupe_Grille_Mirrors')
code=code.replace("space.shading.type='MATERIAL'","space.shading.type='RENDERED'")
code=code.replace("bpy.ops.wm.save_as_mainfile", "original_scene.render.resolution_x=1600\noriginal_scene.render.resolution_y=1022\noriginal_scene.render.filepath=str(OUT/'Civic_Grille_Mirrors_Front.png')\nbpy.ops.wm.save_as_mainfile")
exec(code,globals())
