import bpy,json,math,struct,zlib
from pathlib import Path
work=Path(r'work')
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized');OUT.mkdir(exist_ok=True)
texdir=OUT/'Textures';texdir.mkdir(exist_ok=True)
root=bpy.data.objects['Civic 2004 - Optimized LOD0']
objects=[o for o in root.children_recursive if o.type=='MESH']
materials=sorted({m for o in objects for m in o.data.materials if m},key=lambda m:m.name)
palette=[]
for mt in materials:
    bs=mt.node_tree.nodes.get('Principled BSDF')
    def get(k):return bs.inputs[k].default_value
    palette.append({'material':mt.name,'base':list(get('Base Color')),'metallic':get('Metallic'),'roughness':get('Roughness'),'transmission':get('Transmission Weight'),'coat':get('Coat Weight'),'coat_roughness':get('Coat Roughness'),'specular':get('Specular IOR Level'),'ior':get('IOR')})
lookup={p['material']:i for i,p in enumerate(palette)}
side=8;size=512;cell=size//side
def srgb(x):return 12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055
def byte(x):return max(0,min(255,round(x*255)))
def png(path,mode):
    rows=[]
    for y in range(size):
        row=bytearray()
        for x in range(size):
            i=(side-1-y//cell)*side+x//cell;p=palette[min(i,len(palette)-1)]
            if mode=='base':v=[srgb(c) for c in p['base'][:3]]
            elif mode=='orm':v=[1,p['roughness'],p['metallic']]
            else:v=[p['coat'],p['coat_roughness'],p['transmission']]
            row.extend(byte(c) for c in v)
        rows.append(b'\x00'+bytes(row))
    def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows),9))+chunk(b'IEND',b''))
images={}
for key,filename in [('base','Civic_BaseColor.png'),('orm','Civic_ORM.png'),('coat','Civic_Coat_Transmission.png')]:
    path=texdir/filename;png(path,key);im=bpy.data.images.load(str(path),check_existing=True)
    im.colorspace_settings.name='sRGB' if key=='base' else 'Non-Color';im.pack();images[key]=im
masters={}
for key in ['Opaque','Transmissive']:
    mt=bpy.data.materials.new('Civic Game / '+key);mt.use_nodes=True
    nodes=mt.node_tree.nodes;links=mt.node_tree.links;bs=nodes.get('Principled BSDF')
    uv=nodes.new('ShaderNodeUVMap');uv.uv_map='MaterialPaletteUV';uv.location=(-650,50)
    tex={}
    for j,k in enumerate(['base','orm','coat']):
        t=nodes.new('ShaderNodeTexImage');t.name='Civic '+k;t.image=images[k];t.interpolation='Closest';t.location=(-450,250-j*240);links.new(uv.outputs['UV'],t.inputs['Vector']);tex[k]=t
    links.new(tex['base'].outputs['Color'],bs.inputs['Base Color'])
    sep=nodes.new('ShaderNodeSeparateColor');sep.mode='RGB';sep.location=(-200,10);links.new(tex['orm'].outputs['Color'],sep.inputs['Color'])
    links.new(sep.outputs['Green'],bs.inputs['Roughness']);links.new(sep.outputs['Blue'],bs.inputs['Metallic'])
    cp=nodes.new('ShaderNodeSeparateColor');cp.mode='RGB';cp.location=(-200,-200);links.new(tex['coat'].outputs['Color'],cp.inputs['Color'])
    links.new(cp.outputs['Red'],bs.inputs['Coat Weight']);links.new(cp.outputs['Green'],bs.inputs['Coat Roughness'])
    if key=='Transmissive':links.new(cp.outputs['Blue'],bs.inputs['Transmission Weight'])
    bs.inputs['IOR'].default_value=1.5
    mt.diffuse_color=(.24,.002,.004,1) if key=='Opaque' else (.6,.74,.77,1)
    masters[key]=mt
for obj in objects:
    data=obj.data;old=list(data.materials)
    uv=data.uv_layers.get('MaterialPaletteUV') or data.uv_layers.new(name='MaterialPaletteUV')
    kinds=[]
    for f in data.polygons:
        entry=palette[lookup[old[f.material_index].name]];i=lookup[entry['material']]
        tx=i%side;ty=i//side
        for j,li in enumerate(f.loop_indices):
            a=2*math.pi*j/len(f.loop_indices)
            uv.data[li].uv=((tx+.5+.20*math.cos(a))/side,(ty+.5+.20*math.sin(a))/side)
        kinds.append(entry['transmission']>.001)
    data.materials.clear();data.materials.append(masters['Opaque']);data.materials.append(masters['Transmissive'])
    for f,tr in zip(data.polygons,kinds):f.material_index=1 if tr else 0
    obj['uses_transmission']=any(kinds)
front=bpy.data.objects['LOD0 | Front windshield'];front.data.normals_split_custom_set([(0,0,0)]*len(front.data.loops))
for f in front.data.polygons:f.use_smooth=True
(OUT/'MATERIAL_PALETTE.json').write_text(json.dumps({'entries':palette,'encoding':'8x8 palette; sRGB base color; linear ORM and coat/transmission maps','uv_layer':'MaterialPaletteUV'},indent=2))
result={'source_materials':len(materials),'optimized_materials':2,'texture_resolution':size,'textures':[str(p) for p in texdir.glob('*.png')]}
