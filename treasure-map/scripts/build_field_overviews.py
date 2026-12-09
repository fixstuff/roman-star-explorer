"""Rebuild small local overviews from public STScI Deep Zoom tiles."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import json,math,urllib.request
from PIL import Image
BASE=Path(__file__).resolve().parents[1]
profiles=json.loads((BASE/'dist/images.json').read_text())
def overview(profile):
    level=11
    shrink=2**(math.ceil(math.log2(max(profile['width'],profile['height'])))-level)
    width=math.ceil(profile['width']/shrink);height=math.ceil(profile['height']/shrink)
    tile=profile['tile_size'];overlap=profile['overlap'];out=Image.new('RGB',(width,height))
    def get(pos):
        x,y=pos;url=f"{profile['tiles']}{level}/{x}_{y}.{profile['format']}"
        with urllib.request.urlopen(url,timeout=60) as response:im=Image.open(BytesIO(response.read())).convert('RGB')
        left=overlap if x else 0;top=overlap if y else 0
        return x,y,im.crop((left,top,left+min(tile,width-x*tile),top+min(tile,height-y*tile)))
    coords=[(x,y) for y in range(math.ceil(height/tile)) for x in range(math.ceil(width/tile))]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for x,y,im in pool.map(get,coords):out.paste(im,(x*tile,y*tile))
    path=BASE/'dist'/profile['overview'];path.parent.mkdir(parents=True,exist_ok=True);out.save(path,quality=94)
    print(profile['id'],out.size,flush=True)
if __name__=='__main__':
    for p in profiles:
        if p['id']!='lmc':overview(p)
