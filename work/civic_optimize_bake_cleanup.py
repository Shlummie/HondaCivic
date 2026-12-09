import bpy,numpy as np,json
from pathlib import Path
image=bpy.data.images['Civic Body Normal'];a=np.empty(len(image.pixels),dtype=np.float32);image.pixels.foreach_get(a);a=a.reshape((-1,4))
bad=(a[:,2]<.86)|(~np.isfinite(a).all(axis=1))
a[bad,:3]=(.5,.5,1);image.pixels.foreach_set(a.ravel());image.update();image.save();image.pack()
body=bpy.data.objects['LOD0 | Continuous exterior body shell']
# The normal bake is useful on the broad painted panels; retain the source
# corner normals on deep intake returns where cage rays cross the cavity.
uv=body.data.uv_layers['BodyNormalUV'];flat=body.data.uv_layers['MaterialPaletteUV']
# Reserve a neutral texel block outside the UV packing.
pixels=a.reshape((2048,2048,4));pixels[:8,:8,:3]=(.5,.5,1)
image.pixels.foreach_set(pixels.ravel());image.update();image.save();image.pack()
neutral=0
for f in body.data.polygons:
    if f.center.z<.56 or f.center.z>.98 and abs(f.center.y)<.0001:
        for li in f.loop_indices:uv.data[li].uv=(.0015,.0015)
        neutral+=1
result={'invalid_or_excessive_normal_pixels_replaced':int(bad.sum()),'deep_return_faces_using_authored_vertex_normals':neutral}
