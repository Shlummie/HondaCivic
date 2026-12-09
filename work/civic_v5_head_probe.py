from pathlib import Path
exec(Path(r'work/civic_v5_common.py').read_text(),globals())
head=[(.384,.625),(.413,.699),(.515,.761),(.658,.829),(.697,.822),(.759,.786),(.793,.717),(.802,.662),(.727,.637),(.507,.620)]
result={'boundary':[face_project((0,-y,z),'front',0) for y,z in head], 'parts':[(o.name,len(o.data.vertices)) for o in collection('Lights').objects if o.type=='MESH' and any(n in o.name.lower() for n in ['headlight','reflector','indicator'])]}
