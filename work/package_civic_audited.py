import json,hashlib,zipfile,shutil,datetime
from pathlib import Path

root=Path(__file__).resolve().parents[1]
out=root/'outputs'/'2004-Honda-Civic-Coupe-Optimized'
work=root/'work'
validation=out/'Validation';validation.mkdir(exist_ok=True)
inspection=out/'Inspection';inspection.mkdir(exist_ok=True)
report=json.loads((out/'OPTIMIZATION_REPORT.json').read_text())
before=json.loads((work/'civic-bug-audit-before.json').read_text())
after=json.loads((work/'civic-bug-audit-after.json').read_text())
zero_fields=['nonfinite_coordinates','invalid_normals','zero_area_triangles','zero_area_faces','loose_vertices','loose_edges','duplicate_faces','nonmanifold_edges_gt2_faces','inconsistent_winding_edges','inward_closed_components','palette_tile_crossings','missing_material_slots']
levels=[]
for old,new in zip(before['levels'],after['levels']):
    level=new['level']
    assert len(new['objects'])==11
    sums={name:sum(o[name] for o in new['objects']) for name in zero_fields}
    assert not any(sums.values()),(level,sums)
    assert not any(o['mesh_validate_would_change'] or o['negative_transform'] or any(o['invalid_uv_values'].values()) for o in new['objects'])
    assert not new['body_contact_candidates'] and new['body_nonadjacent_overlap_candidates']==0
    triangles=sum(o['triangles'] for o in new['objects'])
    assert triangles==report['optimized']['levels'][level]['triangles']
    validator=json.loads((work/f'civic-gltf-validation-final-LOD{level}.json').read_text())
    issues=validator['issues']
    assert all(issues[k]==0 for k in ['numErrors','numWarnings','numInfos','numHints']) and not issues['truncated']
    path=out/f'2004_Honda_Civic_Coupe_LOD{level}.glb'
    shutil.copy2(work/f'civic-gltf-validation-final-LOD{level}.json',validation/f'LOD{level}_GLTF_VALIDATION.json')
    levels.append({'level':level,'triangles':triangles,'mesh_objects':len(new['objects']),'geometry_checks':sums,
                   'body_contact_candidates':0,'body_nonadjacent_overlap_candidates':0,
                   'before':{name:sum(o[name] for o in old['objects']) for name in zero_fields},
                   'gltf_validation':{'validator':validator['validatorVersion'],'validated_at':validator['validatedAt'],'errors':0,'warnings':0,'infos':0,'hints':0,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()},
                   'round_trip_import':report['round_trip_import'][level]})
    assert report['round_trip_import'][level]['status']=='passed'

repairs={name:json.loads((work/file).read_text()) for name,file in {
    'mesh_repair':'civic-bug-mesh-repairs.json',
    'clean_pillar_and_tail_lamp_parts':'civic-bug-repair-parts.json',
    'protected_LOD_apertures':'civic-bug-lod-aperture-repairs.json',
    'final_lamp_clearance':'civic-bug-lamp-clearance.json',
    'analytic_mirror_normals':'civic-bug-mirror-normal-repairs.json'}.items()}
repairs['unused_tangent_cleanup']=report['export_tangent_cleanup']
(validation/'REPAIRS.json').write_text(json.dumps(repairs,indent=2))
shutil.copy2(work/'civic-bug-audit-after.json',validation/'GEOMETRY_AUDIT.json')
shutil.copy2(work/'civic-bug-audit-before.json',validation/'GEOMETRY_AUDIT_BEFORE.json')

for file in ['Civic_Audit_Driver_Mirror.png','Civic_Audit_Passenger_Mirror.png','Civic_Audit_Window_Joint.png','Civic_Audit_Underbody.png','Civic_Optimized_GLB_Mirror_Check.png']:
    shutil.copy2(work/file,inspection/file)
shutil.copy2(work/'Civic_Optimized_GLB_Check.png',out/'Civic_Optimized_GLB_Verified.png')
views=['front three quarter','rear three quarter','grille detail','medium-distance LOD','far-distance LOD','driver mirror close-up','passenger mirror close-up','side-window and pillar joint','underbody','LOD0 GLB reimport front','LOD0 GLB reimport mirror close-up']
audit={'status':'passed_for_documented_checks','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'levels':levels,'visual_review':{'status':'passed','views':views},
       'repairs':['Removed degenerate faces and unused vertices.','Rebuilt B-pillar trims and tail-lamp outer covers with clean edges.','Corrected inward closed underbody components.','Protected body aperture boundaries across distance versions and retained full optical covers in LOD2.','Corrected mirror shading normals without changing the inward mirror angles.','Removed unused invalid tangent attributes from GLB exports.'],
       'scope':['All 33 vehicle meshes were checked for invalid data, degenerate faces, normals, UVs, material references, winding, branching edges, loose geometry and duplicate indexed faces.',
                'Body self-intersection checks exclude pairs sharing a vertex. Body contact checks cover windows, wheels, and outer lamp covers.',
                'Intentional boundary edges and mechanical assembly contacts are retained; this is not a watertight printing mesh.',
                'GLBs were validated with Khronos glTF Validator and reimported into Blender to check counts, bounds, textures, material counts and wheel pivots.',
                'The target game engine was not specified or tested. Configure transmission, LOD switching, collisions and vehicle control in that engine.']}
(out/'BUG_AUDIT.json').write_text(json.dumps(audit,indent=2))

report['render_validation']=audit['visual_review']
report['bug_audit']={'status':audit['status'],'report':'BUG_AUDIT.json','geometry_report':'Validation/GEOMETRY_AUDIT.json','levels':[{'level':r['level'],'triangles':r['triangles'],'gltf_errors':0,'gltf_warnings':0} for r in levels]}
report['body_validation']['scope_note']='Historical body deviation measurements from the optimization stage. See Validation/GEOMETRY_AUDIT.json for the current final geometry checks.'
report['final_fit_corrections']=json.loads((work/'civic-optimize-final-fit-corrections.json').read_text())
report['notes'].append('Distance LODs retain the LOD0 window meshes to preserve thin paired glass surfaces. LOD2 also retains the LOD0 optical covers.')
report['notes'].append('All three final LOD bodies were audited after batching and repair. Exact aperture boundary vertices are retained across all three LODs.')
report['blender_file']={'file':'2004_Honda_Civic_Coupe_Optimized.blend','bytes':(out/'2004_Honda_Civic_Coupe_Optimized.blend').stat().st_size,'packed_texture_count':5,'default_scene':'Civic - Optimized LOD0'}
report['optimized']['LOD0_glb_size_reduction_percent']=100*(1-report['optimized']['levels'][0]['bytes']/report['source']['glb_bytes'])
source=root/'outputs'/'2004-Honda-Civic-Coupe-Grille-Mirrors'/'2004_Honda_Civic_Coupe_Grille_Mirrors.blend'
report['source']['bytes']=source.stat().st_size
report['source']['last_modified_utc']=datetime.datetime.fromtimestamp(source.stat().st_mtime,datetime.timezone.utc).isoformat()
report['source']['sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
(out/'OPTIMIZATION_REPORT.json').write_text(json.dumps(report,indent=2))

backup=out/'2004_Honda_Civic_Coupe_Optimized.blend1'
if backup.exists():
    target=work/'civic-bug-audit-backup'/('pre-final-save-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.blend')
    assert target.parent.resolve()==(work/'civic-bug-audit-backup').resolve()
    backup.replace(target)
files=sorted(p for p in out.rglob('*') if p.is_file() and p.suffix not in ['.blend1','.zip'] and p.name!='FILE_MANIFEST.json')
assert sum(p.suffix=='.blend' for p in files)==1 and sum(p.suffix=='.glb' for p in files)==3
assert len(list((out/'Textures').glob('*.png')))==5
manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
manifest_file=out/'FILE_MANIFEST.json';manifest_file.write_text(json.dumps(manifest,indent=2));files.append(manifest_file)
package=root/'outputs'/'2004_Honda_Civic_Coupe_Optimized_Package.zip'
with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,arcname='2004-Honda-Civic-Coupe-Optimized/'+p.relative_to(out).as_posix())
with zipfile.ZipFile(package) as z:
    assert z.testzip() is None
    for rec in manifest:
        data=z.read('2004-Honda-Civic-Coupe-Optimized/'+rec['path'])
        assert hashlib.sha256(data).hexdigest()==rec['sha256']
print(json.dumps({'status':'passed','package':str(package),'package_bytes':package.stat().st_size,'files':len(files),'blend_bytes':report['blender_file']['bytes'],'triangles':[r['triangles'] for r in levels],'gltf_validation':[(r['gltf_validation']['errors'],r['gltf_validation']['warnings']) for r in levels],'source_last_modified_utc':report['source']['last_modified_utc']},indent=2))
