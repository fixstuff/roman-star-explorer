"""Fetch and verify all curated Abell 3128 L2 GRISM images, WCS and previews.
Uses the saved MAST inventory. Resumable; one process owns the directory.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from urllib.parse import urlencode
from datetime import datetime, timezone
import csv, fcntl, hashlib, json, os, signal, threading, time, warnings
import requests, asdf
from astropy.table import Table
BASE=Path(__file__).resolve().parent
lock=(BASE/'.download.lock').open('a')
try: fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError: raise SystemExit('Another spectroscopy downloader owns this directory.')
for sig in (signal.SIGINT,signal.SIGTERM):
 signal.signal(sig,lambda signum,frame:os._exit(128+signum))
warnings.filterwarnings('ignore',module='asdf')
with (BASE/'visits_F.csv').open(encoding='utf-8-sig') as f:
 visits={r['visit_id'] for r in csv.DictReader(f) if 'GRISM' in r['filters'] and r['visit_id'].startswith('01061')}
products=Table.read(BASE/'grism_products.ecsv')
chosen={}
for r in products:
 name=str(r['filename'])
 if str(r['file_suffix']) in ('_cal','_wcs','_preview') and any(name.startswith('r'+v+'_') for v in visits):
  chosen[name]={'filename':name,'size_bytes':int(r['size']),'product_level':str(r['category']),'source_url':'https://mast.stsci.edu/search/roman/api/v0.1/retrieve_product?'+urlencode({'product_name':name})}
rows=sorted(chosen.values(),key=lambda r:r['filename'])
assert sum(r['filename'].endswith('_cal.asdf') for r in rows)==324
assert len(rows)==972,len(rows)
with (BASE/'full_selected_downloads.csv').open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
started=datetime.now(timezone.utc).isoformat()
expected_total=sum(r['size_bytes'] for r in rows)
active={};guard=threading.Lock();results=[];errors=[]

def save_status(state):
 with guard:inflight=sum(active.values())
 status={'state':state,'pid':os.getpid(),'started_utc':started,'updated_utc':datetime.now(timezone.utc).isoformat(),'target':'Abell 3128','program':1061,'optical_element':'GRISM','total_files':len(rows),'verified_files':len(results),'total_bytes':expected_total,'verified_bytes':sum(r['size_bytes'] for r in results),'in_progress_bytes':inflight,'errors':errors}
 tmp=BASE/'full_download_status.json.tmp';tmp.write_text(json.dumps(status,indent=2));tmp.replace(BASE/'full_download_status.json')
 tmp=BASE/'full_download_manifest.json.tmp';tmp.write_text(json.dumps({**status,'files':sorted(results,key=lambda r:r['filename'])},indent=2));tmp.replace(BASE/'full_download_manifest.json')
 print(f"{status['updated_utc']} {state}: {len(results)}/{len(rows)} verified; {(status['verified_bytes']+inflight)/1e9:.2f}/{expected_total/1e9:.2f} GB received",flush=True)

def validate(path,name):
 with path.open('rb') as f:
  magic=f.read(8)
  if name.endswith('.asdf') and not magic.startswith(b'#ASDF'):raise ValueError('Invalid ASDF signature')
  if name.endswith('.png') and magic!=b'\x89PNG\r\n\x1a\n':raise ValueError('Invalid PNG signature')
  f.seek(0);sha=hashlib.file_digest(f,'sha256').hexdigest()
 details={}
 if name.endswith('.asdf'):
  with asdf.open(path,ignore_missing_extensions=True,validate_checksums=True,lazy_load=False) as af:
   if name.endswith('_cal.asdf'):
    roman=af.tree['roman'];meta=roman['meta']
    assert meta['instrument']['optical_element']=='GRISM'
    assert int(meta['observation']['program'])==1061
    details={'detector':meta['instrument']['detector'],'data_shape':list(roman['data'].shape),'effective_exposure_seconds':float(meta['exposure']['effective_exposure_time']),'asdf_checksums_verified':True}
 return sha,details

def download(row):
 name=row['filename'];expected=row['size_bytes'];folder='previews' if name.endswith('.png') else 'calibrated'
 dest=BASE/folder/name;dest.parent.mkdir(exist_ok=True);part=dest.with_suffix(dest.suffix+'.part')
 for attempt in range(4):
  try:
   if not(dest.exists() and dest.stat().st_size==expected):
    offset=part.stat().st_size if part.exists() else 0
    if offset>expected:part.unlink();offset=0
    with guard:active[name]=offset
    if offset<expected:
     headers={'Cache-Control':'no-cache'}
     if offset:headers['Range']=f'bytes={offset}-'
     with requests.get(row['source_url'],headers=headers,stream=True,timeout=(30,120)) as response:
      response.raise_for_status()
      append=offset>0 and response.status_code==206
      if append and not response.headers.get('Content-Range','').startswith(f'bytes {offset}-'):raise ValueError('Incorrect resume range')
      if not append:offset=0
      with part.open('ab' if append else 'wb') as f:
       for chunk in response.iter_content(4*1024*1024):
        if chunk:
         f.write(chunk);offset+=len(chunk)
         with guard:active[name]=offset
    if part.stat().st_size!=expected:raise ValueError(f'Incomplete size: {part.stat().st_size} of {expected}')
    part.replace(dest)
   try:sha,details=validate(dest,name)
   except Exception:
    # Keep a failed file for diagnosis; never mistake it for verified data.
    bad=dest.with_suffix(dest.suffix+'.invalid')
    if bad.exists():bad.unlink()
    dest.replace(bad)
    raise
   with guard:active.pop(name,None)
   return {**row,'relative_path':str(dest.relative_to(BASE)),'sha256':sha,**details}
  except Exception as error:
   if attempt==3:
    with guard:active.pop(name,None)
    raise RuntimeError(f'{name}: {type(error).__name__}: {str(error)[:200]}') from error
   print(f'Retrying {name}: {type(error).__name__}',flush=True);time.sleep(2*(attempt+1))

save_status('running')
with ThreadPoolExecutor(max_workers=12) as pool:
 pending={pool.submit(download,row):row for row in rows}
 while pending:
  done,_=wait(pending,timeout=15,return_when=FIRST_COMPLETED)
  for job in done:
   row=pending.pop(job)
   try:results.append(job.result())
   except Exception as error:errors.append(str(error));print('ERROR',str(error),flush=True)
  save_status('running')
state='failed' if errors else 'complete'
save_status(state)
notes=f'''Full Abell 3128 GRISM download\n\nStatus: {state}\nProgram: 1061. Curated commissioning GRISM visits: {', '.join(sorted(visits))}.\nSelection: 324 calibrated L2 detector images, 324 WCS files, 324 previews.\nVerified files: {len(results)} / {len(rows)}. Total selected bytes: {expected_total}.\nCalibrated images contain dispersed detector data; they are not extracted 1-D spectra or redshifts.\nFile sizes, SHA-256 hashes and ASDF internal checksums were verified.\nfull_download_manifest.json records results; full_download_status.json records status.\nSee docs/DATA.md in the repository for source links and interpretation limits.\n\nSource documentation:\nhttps://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/image-mosaics-datasets\nhttps://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq\n'''
(BASE/'FULL_DATASET.txt').write_text(notes)
raise SystemExit(1 if errors else 0)
