'''Run actual backend and built frontend proxy in one process group; no browser required.'''
from pathlib import Path
import subprocess,sys,time,os
import httpx
root=Path(__file__).resolve().parents[2]
api_port=os.environ.get('GHAR_API_PORT','8000'); frontend_port=os.environ.get('GHAR_FRONTEND_PORT','4173')
back=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',api_port],cwd=root/'backend',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
front=subprocess.Popen(['npm','run','preview','--','--host','127.0.0.1','--strictPort','--port',frontend_port],cwd=root/'frontend',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
try:
 with httpx.Client(trust_env=False,timeout=4) as c:
  base='http://127.0.0.1:'+frontend_port
  for i in range(40):
   try:
    if c.get(base+'/api/health').status_code==200: break
   except httpx.HTTPError: pass
   time.sleep(.25)
  else: raise RuntimeError('Services did not start')
  h=c.get(base+'/'); print(h.status_code,'production HTML loaded'); assert h.status_code==200 and '/assets/index-' in h.text
  print('Health via preview proxy:',c.get(base+'/api/health').json());assert c.get(base+'/api/health').json()=={'status':'ok'}
  meta=c.get(base+'/api/metadata').json(); assert meta['data_source']=='synthetic' and meta['test_rows']==1011
  p={'location':'Sector 12, Delhi','carpet_area_sqft':1200,'floor_num':4,'bathroom':2,'balcony':1,'car_parking':1,'furnishing':'Furnished','transaction':'Resale','ownership':'Freehold','facing':'East','overlooking':'Garden/Park','status':'Ready to Move'}
  r=c.post(base+'/api/predict',json=p);print(r.status_code,r.json());assert r.status_code==200
  bad=c.post(base+'/api/predict',json=p|{'bathroom':1.5}); print('invalid count:',bad.status_code);assert bad.status_code==422
  assert r.json()['model_sha256']==meta['model_sha256']
  assert r.json()['test_mae_inr']==meta['test_metrics']['mae_inr']
  unsupported=c.post(base+'/api/predict',json=p|{'facing':'North-West'}); assert unsupported.status_code==422
  outside=c.post(base+'/api/predict',json=p|{'floor_num':200}); assert outside.status_code==422
  print('PASS: built Vite frontend + actual FastAPI server, proxy GET /health + GET /metadata + POST /predict + invalid-input rejection')
 if '--browser' in sys.argv:
  subprocess.run([sys.executable,'frontend/tests/browser_smoke.py'],cwd=root,env=os.environ|{'GHAR_DEMO_URL':'http://127.0.0.1:'+frontend_port},check=True)
finally:
 back.terminate();back.wait(timeout=10)
 try:
  import signal;os.killpg(front.pid,signal.SIGTERM)
 except ProcessLookupError: pass
 front.wait(timeout=10)
