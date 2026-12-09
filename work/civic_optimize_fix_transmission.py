import bpy,json,struct,zlib
from pathlib import Path
OUT=Path(r'outputs/2004-Honda-Civic-Coupe-Optimized')
palette=json.loads((OUT/'MATERIAL_PALETTE.json').read_text())
entries=palette['entries'];size=512;side=8;cell=size//side
rows=[]
for y in range(size):
    row=bytearray()
    for x in range(size):
        idx=(side-1-y//cell)*side+x//cell
        value=max(0,min(255,round(entries[min(idx,len(entries)-1)]['transmission']*255)))
        row.extend([value,value,value])
    rows.append(b'\x00'+bytes(row))
def chunk(tag,data):return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
path=OUT/'Textures'/'Civic_Transmission.png'
path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows),9))+chunk(b'IEND',b''))
im=bpy.data.images.load(str(path),check_existing=True);im.colorspace_settings.name='Non-Color';im.pack()
mat=bpy.data.materials['Civic Game / Transmissive'];nodes=mat.node_tree.nodes;links=mat.node_tree.links
uv=next(n for n in nodes if n.type=='UVMAP' and n.uv_map=='MaterialPaletteUV')
tex=nodes.get('Civic transmission') or nodes.new('ShaderNodeTexImage');tex.name='Civic transmission';tex.image=im;tex.interpolation='Closest';tex.location=(-450,-500)
links.new(uv.outputs['UV'],tex.inputs['Vector'])
sep=nodes.get('Transmission red channel') or nodes.new('ShaderNodeSeparateColor');sep.name='Transmission red channel';sep.mode='RGB';sep.location=(-200,-500)
links.new(tex.outputs['Color'],sep.inputs['Color']);bs=nodes.get('Principled BSDF');links.new(sep.outputs['Red'],bs.inputs['Transmission Weight'])
palette['transmission_export']='Civic_Transmission.png provides transmission in R to match the glTF standard. The blue channel in Civic_Coat_Transmission.png is retained as source data but is not used by the export.'
(OUT/'MATERIAL_PALETTE.json').write_text(json.dumps(palette,indent=2))
readme=(OUT/'README.md').read_text().replace('The four source PNG textures','The five source PNG textures');(OUT/'README.md').write_text(readme)
result={'transmission_texture':str(path),'size_bytes':path.stat().st_size}
