import json,struct
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'outputs'/'2004-Honda-Civic-Coupe-Optimized'
rows=[]
for level in [0,1,2]:
    path=OUT/('2004_Honda_Civic_Coupe_LOD'+str(level)+'.glb');raw=path.read_bytes();n,kind=struct.unpack_from('<II',raw,12);doc=json.loads(raw[20:20+n]);bn,btype=struct.unpack_from('<II',raw,20+n);blob=raw[28+n:28+n+bn]
    assert not doc.get('animations') and not doc.get('skins') and len(doc['buffers'])==1
    removed=0
    for m in doc['meshes']:
        for p in m['primitives']:
            if 'normalTexture' not in doc['materials'][p['material']] and 'TANGENT' in p['attributes']:
                del p['attributes']['TANGENT'];removed+=1
    used=set()
    for m in doc['meshes']:
        for p in m['primitives']:
            used.update(p['attributes'].values())
            if 'indices' in p:used.add(p['indices'])
            for t in p.get('targets',[]):used.update(t.values())
    accessors=sorted(used);amap={old:i for i,old in enumerate(accessors)};doc['accessors']=[doc['accessors'][i] for i in accessors]
    for m in doc['meshes']:
        for p in m['primitives']:
            p['attributes']={k:amap[v] for k,v in p['attributes'].items()}
            if 'indices' in p:p['indices']=amap[p['indices']]
            for t in p.get('targets',[]):
                for k in t:t[k]=amap[t[k]]
    used_views={a['bufferView'] for a in doc['accessors'] if 'bufferView' in a}|{im['bufferView'] for im in doc['images'] if 'bufferView' in im}
    assert all('sparse' not in a for a in doc['accessors'])
    vmap={old:i for i,old in enumerate(sorted(used_views))};views=[];binary=bytearray()
    for i in sorted(used_views):
        view=doc['bufferViews'][i].copy();old=view.get('byteOffset',0);length=view['byteLength'];binary.extend(b'\0'*((-len(binary))%4));view['byteOffset']=len(binary);view['buffer']=0;binary.extend(blob[old:old+length]);views.append(view)
    for a in doc['accessors']:
        if 'bufferView' in a:a['bufferView']=vmap[a['bufferView']]
    for im in doc['images']:
        if 'bufferView' in im:im['bufferView']=vmap[im['bufferView']]
    doc['bufferViews']=views;doc['buffers']=[{'byteLength':len(binary)}]
    js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*((-len(js))%4);binary.extend(b'\0'*((-len(binary))%4))
    packed=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(binary))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(binary),0x004E4942)+binary
    path.write_bytes(packed);rows.append({'level':level,'unused_tangent_attributes_removed':removed,'bytes_before':len(raw),'bytes_after':len(packed)})
report=json.loads((OUT/'OPTIMIZATION_REPORT.json').read_text())
for r in rows:report['optimized']['levels'][r['level']]['bytes']=r['bytes_after']
report['export_tangent_cleanup']=rows
(OUT/'OPTIMIZATION_REPORT.json').write_text(json.dumps(report,indent=2))
print(json.dumps(rows,indent=2))
