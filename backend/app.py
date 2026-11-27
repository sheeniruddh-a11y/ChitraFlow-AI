import json
import os
import uuid
from pathlib import Path
from typing import Optional
import httpx
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

BASE = Path(__file__).parent
COMFY_URL = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
ENABLED = os.getenv("COMFYUI_ENABLED", "false").lower() == "true"
WORKFLOW = BASE / os.getenv("COMFYUI_WORKFLOW", "workflows/video_api.json")

app = FastAPI(title="ChitraFlow AI API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
async def health():
    return {"ok": True, "service": "ChitraFlow AI API", "engine_enabled": ENABLED}

@app.post("/api/generate")
async def generate(prompt: str = Form(...), duration: str = Form("5 सेकंड"),
                   ratio: str = Form("16:9"), image: Optional[UploadFile] = File(None)):
    if not prompt.strip():
        raise HTTPException(400, "Prompt is required")
    if not ENABLED:
        raise HTTPException(503, "GPU engine is not configured yet. Set COMFYUI_ENABLED=true and configure a valid ComfyUI API workflow.")
    if not WORKFLOW.exists():
        raise HTTPException(500, "ComfyUI workflow file is missing")
    try:
        workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    except Exception:
        raise HTTPException(500, "Workflow JSON is invalid")
    if "__PROMPT__" not in json.dumps(workflow):
        raise HTTPException(500, "Workflow must contain a __PROMPT__ placeholder; map it to your model's positive prompt node.")
    workflow = json.loads(json.dumps(workflow).replace("__PROMPT__", prompt))
    client_id = str(uuid.uuid4())
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(f"{COMFY_URL}/prompt", json={"prompt": workflow, "client_id": client_id})
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise HTTPException(502, f"Could not reach ComfyUI: {exc}")
    return {"ok": True, "message": "Workflow queued in ComfyUI", "prompt_id": result.get("prompt_id"), "note": "Poll ComfyUI history endpoint for completion and retrieve the output video."}