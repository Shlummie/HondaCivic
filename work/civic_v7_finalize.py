from pathlib import Path
work=Path(r'work')
exec((work/'civic_v7_audit.py').read_text(),globals())
assert report['front_body']['unexpected_boundary_edges']==0,report['front_body']
assert report['topology']['nonmanifold_edges_excluding_openings']==0,report['topology']
assert len(report['topology']['connected_components'])==1,report['topology']['connected_components']
assert not report['body_intersections'],report['body_intersections']
assert not report['empty_meshes'] and not report['non_finite_meshes']
(OUT/'BODY_AUDIT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
exec((work/'civic_v7_export.py').read_text(),globals())
