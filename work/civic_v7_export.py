from pathlib import Path
code=Path(r'work/civic_red_export_audit.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Red','2004-Honda-Civic-Coupe-Grille-Mirrors').replace('2004_Honda_Civic_Coupe_Red','2004_Honda_Civic_Coupe_Grille_Mirrors').replace('Civic_Red_Front.png','Civic_Grille_Mirrors_Front.png')
code=code.replace("bounds['Formed body shell']","bounds['Continuous exterior body shell']").replace("['Continuous roof and A B C pillar shell']","['Continuous exterior body shell']")
code=code.replace('detail cleanup revision 3','grille and mirror revision 7').replace('Simplified cabin and underbody; no engine, opening-panel rig, collision setup, UV unwrap or game-ready topology.','Photo-based mechanical underbody and simplified cabin. No opening-panel rig, collision setup, production UV unwrap or game-ready topology.')
code=code.replace("shading.type='MATERIAL'","shading.type='RENDERED'")
exec(code,globals())
