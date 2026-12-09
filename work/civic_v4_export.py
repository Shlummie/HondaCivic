from pathlib import Path
code=Path(r'work/civic_red_export_audit.py').read_text()
code=code.replace('2004-Honda-Civic-Coupe-Red','2004-Honda-Civic-Coupe-Detail-Revision').replace('2004_Honda_Civic_Coupe_Red','2004_Honda_Civic_Coupe_Detailed').replace('Civic_Red_Front.png','Civic_Detailed_Front.png')
code=code.replace("body=bounds['Formed body shell']","body_parts=[bounds[n] for n in ['Formed body shell','Rear quarter and bumper formed skin','Rear deck and trunk crown']]\nbody={'min':np.min([b['min'] for b in body_parts],axis=0).tolist(),'max':np.max([b['max'] for b in body_parts],axis=0).tolist()}")
code=code.replace('detail cleanup revision 3','window, rear and underbody detail revision 4')
code=code.replace('Simplified cabin and underbody; no engine, opening-panel rig, collision setup, UV unwrap or game-ready topology.','Mechanical underbody is a visual reconstruction, not factory engineering CAD. Cabin remains simplified. No opening-panel rig, collision setup, UV unwrap or game-ready topology.')
code=code.replace("shading.type='MATERIAL'","shading.type='RENDERED'")
exec(code,globals())
