import json,os,uuid
from pathlib import Path
from typing import Optional
import httpx
from fastapi import FastAPI,UploadFile,File,Form,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
BASE=Path(__file__).parent;COMFY=os.getenv("COMFYUI_URL","http://127.0.0.1:8188").rstrip("/");ENABLED=os.getenv("COMFYUI_ENABLED","false").lower()=="true";WF=BASE/os.getenv("COMFYUI_WORKFLOW","workflows/video_api.json");jobs={}
app=FastAPI(title="ChitraFlow AI API",version="1.0")
origins=[x.strip() for x in os.getenv("CORS_ORIGINS","").split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins or ["*"],allow_methods=["GET","POST"],allow_headers=["*"])
@app.get("/api/health")
async def health():
 reachable=False
 if ENABLED:
  try:
   async with httpx.AsyncClient(timeout=3) as c: reachable=(await c.get(COMFY+"/system_stats")).is_success
  except httpx.HTTPError: pass
 return {"ok":True,"engine_enabled":ENABLED,"comfyui_reachable":reachable,"workflow_exists":WF.exists()}
def subst(x,m):
 if isinstance(x,dict):return {k:subst(v,m) for k,v in x.items()}
 if isinstance(x,list):return [subst(v,m) for v in x]
 if isinstance(x,str):
  for k,v in m.items():x=x.replace(k,str(v))
 return x
@app.post("/api/generate")
async def generate(prompt:str=Form(...),duration:int=Form(5),ratio:str=Form("16:9"),mode:str=Form("text"),image:Optional[UploadFile]=File(None)):
 if not prompt.strip():raise HTTPException(400,"Prompt required")
 if duration not in (5,8,10) or ratio not in ("16:9","9:16","1:1") or mode not in ("text","image"):raise HTTPException(400,"Invalid settings")
 if mode=="image" and not image:raise HTTPException(400,"Image-to-Video requires an image")
 data=None
 if image:
  if image.content_type not in ("image/jpeg","image/png","image/webp"):raise HTTPException(415,"JPG, PNG or WEBP only")
  data=await image.read()
  if len(data)>12*1024*1024:raise HTTPException(413,"Image max size is 12 MB")
 if not ENABLED:raise HTTPException(503,"GPU engine disabled. Configure a GPU-hosted ComfyUI and a valid API workflow first.")
 try:wf=json.loads(WF.read_text(encoding="utf-8"));raw=json.dumps(wf)
 except Exception:raise HTTPException(500,"Workflow JSON missing or invalid")
 if "__PROMPT__" not in raw:raise HTTPException(500,"Workflow prompt placeholder __PROMPT__ missing")
 dims={"16:9":(832,480),"9:16":(480,832),"1:1":(640,640)};w,h=dims[ratio];vals={"__PROMPT__":prompt,"__WIDTH__":w,"__HEIGHT__":h,"__FRAMES__":duration*16}
 try:
  async with httpx.AsyncClient(timeout=90) as c:
   if image:
    if "__IMAGE__" not in raw:raise HTTPException(500,"Workflow image placeholder __IMAGE__ missing")
    up=await c.post(COMFY+"/upload/image",files={"image":(image.filename or "input.png",data,image.content_type)},data={"type":"input","overwrite":"true"});up.raise_for_status();vals["__IMAGE__"]=up.json()["name"]
   wf=subst(wf,vals);r=await c.post(COMFY+"/prompt",json={"prompt":wf,"client_id":str(uuid.uuid4())});r.raise_for_status();pid=r.json()["prompt_id"]
 except HTTPException:raise
 except (httpx.HTTPError,KeyError) as e:raise HTTPException(502,"ComfyUI error: "+str(e))
 jobs[pid]={"status":"queued","message":"GPU queue में प्रतीक्षा…","progress":10,"video":None}
 return {"ok":True,"job_id":pid,"status":"queued"}
@app.get("/api/jobs/{pid}")
async def job(pid:str):
 try:
  async with httpx.AsyncClient(timeout=15) as c:r=await c.get(COMFY+"/history/"+pid);r.raise_for_status();h=r.json()
 except httpx.HTTPError as e:raise HTTPException(502,"ComfyUI history error: "+str(e))
 entry=h.get(pid)
 if entry:
  vids=[]
  for n in entry.get("outputs",{}).values():vids+=n.get("gifs",[])+n.get("videos",[])
  if vids:jobs[pid]={"status":"completed","message":"वीडियो तैयार है।","progress":100,"video":vids[0]}
  elif entry.get("status",{}).get("completed"):jobs[pid]={"status":"failed","message":"Workflow पूरा हुआ पर video output नहीं मिला।","progress":100,"video":None}
  else:jobs[pid]={"status":"running","message":"GPU पर रेंडर जारी…","progress":70,"video":None}
 j=jobs.get(pid,{"status":"queued","message":"Queue में प्रतीक्षा…","progress":10,"video":None})
 return {"job_id":pid,"status":j["status"],"message":j["message"],"progress":j["progress"],"video_url":"/api/jobs/"+pid+"/video" if j.get("video") else None}
@app.get("/api/jobs/{pid}/video")
async def video(pid:str):
 j=jobs.get(pid)
 if not j or not j.get("video"):raise HTTPException(404,"Video not ready")
 f=j["video"]
 try:
  async with httpx.AsyncClient(timeout=None) as c:
   r=await c.get(COMFY+"/view",params={"filename":f["filename"],"subfolder":f.get("subfolder",""),"type":f.get("type","output")});r.raise_for_status()
   return StreamingResponse(r.aiter_bytes(),media_type="video/mp4")
 except httpx.HTTPError as e:raise HTTPException(502,"Video retrieval failed: "+str(e))
