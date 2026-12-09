from pathlib import Path
code=Path(r'work/civic_red_verify_import.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Red','2004-Honda-Civic-Coupe-Detail-Revision').replace('2004_Honda_Civic_Coupe_Red','2004_Honda_Civic_Coupe_Detailed')
code=code.replace("space.shading.type='MATERIAL'","space.shading.type='RENDERED'")
exec(code,globals())
