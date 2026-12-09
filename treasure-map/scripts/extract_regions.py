"""Read relevant TIFF strips and create JPEG viewing cutouts."""
from pathlib import Path
import json, zlib
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
base=Path(__file__).resolve().parents[1]
source=base.parent/'Roman_Large_Magellanic_Cloud_Bar.tif'
page='https://science.nasa.gov/asset/roman/large-magellanic-cloud/'
# Centers visually located in NASA's 2000px overview; pixel coordinates are approximate.
items=[
 dict(id='s-nebula',title='The violet S',object='LHA 120-N 119',kind='Nebula',status='Known object',ox=1370,oy=850,size=6200,description='Trace the curved, violet-emitting gas and the darker spaces between its arcs. NASA identifies this S-shaped feature as a star-forming emission nebula.',question='Which edges are sharp, and which dissolve into the surrounding star field?'),
 dict(id='snow-globe',title='A stellar snow globe',object='NGC 1916',kind='Cluster',status='Known object',ox=1162,oy=878,size=2000,description='A compact concentration of stars just left of the S-shaped nebula. NASA identifies this cluster as NGC 1916.',question='Watch the star density increase toward the center. Can you still distinguish individual points?'),
 dict(id='background',title='Beyond the star field',object='Background galaxy pair',kind='Galaxies',status='Known object',ox=599,oy=778,size=2300,description='Two extended galaxies sit behind the LMC stars. NASA identifies this pair as ESO 56-104 and LEDA 3696977. Their soft, extended shapes stand out from the foreground points.',question='Compare the smooth galaxy light with the sharp stars scattered across it.'),
 dict(id='blue-knot',title='A blue-white knot',object='Visual candidate · identification pending',kind='Candidate',status='Visual candidate',ox=524,oy=210,size=1800,description='A compact blue-white patch caught our eye in the overview. Its appearance makes it worth inspecting, but this map does not assign it a catalog identity or physical interpretation.',question='Is the patch made of distinct stars, diffuse light, or a mixture?'),
 dict(id='compact-knot',title='A crowded little island',object='Visual candidate · identification pending',kind='Candidate',status='Visual candidate',ox=448,oy=665,size=1800,description='This localized concentration looks different from the surrounding field. It is a visual lead selected by inspection, not a new discovery or a confirmed cluster.',question='Look at its boundary and compare the concentration with a nearby region.'),
 dict(id='gold-star',title='Spikes in the starlight',object='Bright star · optical pattern',kind='Star field',status='Visual feature',ox=321,oy=383,size=2200,description='A bright golden point with a striking pattern of spikes. Diffraction spikes are produced by the telescope optics; they are not jets coming out of the star.',question='Compare the spike directions with those around other bright stars.')
]
with Image.open(source) as im:
 t=im.tag_v2; w,h=im.size; offsets=t[273]; counts=t[279]; rows=t[278]
 assert t[259]==8 and t[317]==2 and t[277]==3 and t[284]==1 and t[274]==1
 assert tuple(t[258])==(8,8,8)
with source.open('rb') as f:
 for a in items:
  a['x']=round(a.pop('ox')/2000*w);a['y']=round(a.pop('oy')/1194*h)
  size=a['size'];x=a['x']-size//2;y=a['y']-size//2
  crop=np.empty((size,size,3),dtype=np.uint8)
  for i in range(y//rows,(y+size-1)//rows+1):
   sy=i*rows;n=min(rows,h-sy);f.seek(offsets[i]);raw=zlib.decompress(f.read(counts[i]))
   strip=np.frombuffer(raw,dtype=np.uint8).reshape(n,w,3)
   start=max(y,sy);end=min(y+size,sy+n)
   decoded=np.cumsum(strip[start-sy:end-sy,:x+size,:],axis=1,dtype=np.uint8)
   crop[start-y:end-y]=decoded[:,x:x+size]
  image=Image.fromarray(crop)
  # JPEG is a viewing derivative; source TIFF is unchanged.
  image.thumbnail((1200,1200),Image.Resampling.LANCZOS)
  image.save(base/'dist/assets'/f"{a['id']}.jpg",quality=92)
  a['image']=f"assets/{a['id']}.jpg";a['source']=page
  a['origin']={'x':x,'y':y,'width':size,'height':size}
  print(a['title'],a['x'],a['y'],flush=True)
(base/'dist/finds.json').write_text(json.dumps(items,indent=2))
