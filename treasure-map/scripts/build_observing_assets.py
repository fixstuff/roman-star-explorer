"""Create full-resolution local viewing crops; leave science TIFF unchanged."""
from pathlib import Path
import json,zlib
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
base=Path(__file__).resolve().parents[1]
source=base.parent/'Roman_Large_Magellanic_Cloud_Bar.tif'
out=base/'dist/assets/observing';out.mkdir(parents=True,exist_ok=True)
items=json.loads((base/'dist/finds.json').read_text())
with Image.open(source) as im:
 t=im.tag_v2;w,h=im.size;offsets=t[273];counts=t[279];rows=t[278]
 assert t[259]==8 and t[317]==2 and t[277]==3 and t[284]==1 and t[274]==1
 assert tuple(t[258])==(8,8,8)
with source.open('rb') as f:
 for a in items:
  if a['id'] not in ('snow-globe','background','s-nebula'):continue
  size=a['size'];x=a['origin']['x'];y=a['origin']['y']
  crop=np.empty((size,size,3),dtype=np.uint8)
  for i in range(y//rows,(y+size-1)//rows+1):
   sy=i*rows;n=min(rows,h-sy);f.seek(offsets[i]);raw=zlib.decompress(f.read(counts[i]))
   strip=np.frombuffer(raw,dtype=np.uint8).reshape(n,w,3)
   start=max(y,sy);end=min(y+size,sy+n)
   decoded=np.cumsum(strip[start-sy:end-sy,:x+size,:],axis=1,dtype=np.uint8)
   crop[start-y:end-y]=decoded[:,x:x+size]
  Image.fromarray(crop).save(out/(a['id']+'.jpg'),quality=95,subsampling=0)
  print(a['id'],size,flush=True)
