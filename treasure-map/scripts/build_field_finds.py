"""Rebuild visually selected starting points and small overview cutouts.
Coordinates below are in the level-11 overview; no catalog cross-match implied.
"""
from pathlib import Path
import json,math
from PIL import Image
BASE=Path(__file__).resolve().parents[1]
# title, overview x/y, overview width, description, question
POINTS={
'carina':[
 ('The blue hollow',650,550,360,'A pale blue opening sits between brighter curved boundaries. The colors belong to the processed Roman image.','Trace the rim. Where does the texture change most abruptly?'),
 ('A jagged boundary',835,503,240,'A dark, irregular band cuts across the transition between blue and warmer-colored structure.','Do the darkest edges stay continuous when you zoom in?'),
 ('A branching silhouette',357,550,210,'Branch-like dark shapes stand out against a brighter patch on the left.','Compare the narrow branches with the surrounding bright points.')],
'fornax':[
 ('The luminous core',885,570,320,'A concentrated central glow spreads into a much broader, softer envelope.','How does the brightness and texture change away from the center?'),
 ('The smaller neighboring glow',694,470,180,'A smaller rounded object, with a bright center and faint surrounding structure, lies to the upper left of the main glow.','Compare its outline with the much larger galaxy beside it.'),
 ('Faint outer structure',1080,410,450,'Very low-contrast, extended structures appear around the upper-right side of the central galaxy.','Follow the faint boundaries outward; which survive close inspection?')],
'abell':[
 ('A crowded gathering',1000,428,240,'Several rounded, extended patches sit close together near the center of the field.','Compare their shapes and look for overlapping light.'),
 ('An elongated island',1123,296,190,'An elongated luminous patch contrasts with nearby point-like sources.','Can you distinguish a smooth halo from a compact center?'),
 ('Different shapes, same field',780,685,210,'Extended, oval patches share the field with small sharp points. Appearance alone does not establish distance.','Which objects are resolved, and which remain point-like?')],
'milky-way':[
 ('The golden concentration',600,1050,380,'A warm-colored concentration glows among dark structures and a crowded field of stars.','Follow the narrow features around the brightest part.'),
 ('A branching dark network',880,640,330,'A branching, dark pattern stands out against a dense background of light.','Where are the boundaries sharp, and where do they become diffuse?'),
 ('Dark lanes through starlight',1240,1100,300,'Irregular dark lanes divide the dense stellar texture into neighboring patches.','Compare the apparent star density on either side of a lane.')],
'orion':[
 ('The brilliant central glow',885,897,400,'The brightest region fans outward into blue-white and lavender structure.','Find the small-scale ridges within the bright surrounding glow.'),
 ('A blue northern pocket',1180,350,350,'A blue-violet pocket contains several bright points above the main nebula.','Compare the interior with the warmer-colored boundary around it.'),
 ('A chain of warm knots',1080,550,300,'Small orange-red concentrations form an irregular chain between larger structures.','Does each knot look like a point, an extended patch, or a mixture?')]
}
if __name__=='__main__':
 for p in json.loads((BASE/'dist/images.json').read_text()):
  if p['id'] not in POINTS:continue
  im=Image.open(BASE/'dist'/p['overview']);scale=2**(math.ceil(math.log2(max(p['width'],p['height'])))-11);finds=[]
  for i,(title,x,y,size,description,question) in enumerate(POINTS[p['id']],1):
   ident=p['id']+'-'+str(i);image='assets/fields/'+ident+'.jpg'
   im.crop((x-size//2,y-size//2,x+size//2,y+size//2)).save(BASE/'dist'/image,quality=93)
   finds.append(dict(id=ident,title=title,object='Visual landmark · not catalog-matched',kind='Visual feature',status='Visual feature',x=x*scale,y=y*scale,size=size*scale,description=description,question=question,image=image,source=p['source']))
  dest=BASE/'dist'/p['finds'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(finds,indent=2)+'\n')
