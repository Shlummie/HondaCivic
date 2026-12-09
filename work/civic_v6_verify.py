from pathlib import Path
code=Path(r'work/civic_red_verify_import.py').read_text().replace('2004-Honda-Civic-Coupe-Red','2004-Honda-Civic-Coupe-Continuous-Body').replace('2004_Honda_Civic_Coupe_Red','2004_Honda_Civic_Coupe_Continuous_Body').replace("space.shading.type='MATERIAL'","space.shading.type='RENDERED'")
exec(code,globals())
