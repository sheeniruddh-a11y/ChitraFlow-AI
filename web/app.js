const API_BASE = ""; // उदाहरण: https://your-api.example.com
let mode = "text", selectedImage = null;
const $ = id => document.getElementById(id);
document.querySelectorAll(".tab").forEach(btn => btn.addEventListener("click", () => {
  mode = btn.dataset.mode;
  document.querySelectorAll(".tab").forEach(b => b.classList.toggle("selected", b===btn));
  $("uploadBox").style.display = mode === "image" ? "flex" : "none";
}));
$("chooseImage").onclick = () => $("imageInput").click();
$("imageInput").onchange = e => {
  const file = e.target.files[0]; if(!file) return;
  selectedImage = file; $("imagePreview").src = URL.createObjectURL(file);
  $("previewWrap").hidden = false; $("uploadBox").style.display = "none";
};
$("removeImage").onclick = () => { selectedImage=null; $("imageInput").value=""; $("previewWrap").hidden=true; $("uploadBox").style.display=mode==="image"?"flex":"none"; };
function notify(msg){ $("notice").textContent=msg; }
$("savePrompt").onclick = () => {
  const p=$("prompt").value.trim(); if(!p) return notify("पहले प्रॉम्प्ट लिखें।");
  const list=JSON.parse(localStorage.getItem("chitraflow_prompts")||"[]"); list.unshift(p);
  localStorage.setItem("chitraflow_prompts",JSON.stringify(list.slice(0,30))); renderPrompts(); notify("प्रॉम्प्ट इस ब्राउज़र में सेव हो गया।");
};
function renderPrompts(){
 const list=JSON.parse(localStorage.getItem("chitraflow_prompts")||"[]");
 $("savedPrompts").innerHTML=list.length?list.map((p,i)=>`<button class="saved-item" data-i="${i}">${escapeHtml(p.slice(0,150))}</button>`).join(""):'<p class="muted">अभी कोई प्रॉम्प्ट सेव नहीं है।</p>';
 document.querySelectorAll(".saved-item").forEach(b=>b.onclick=()=>{$("prompt").value=list[+b.dataset.i];window.location.hash="create";});
}
function escapeHtml(s){return s.replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
$("generate").onclick = async () => {
 const prompt=$("prompt").value.trim(), model=$("model").value;
 if(!prompt) return notify("कृपया पहले प्रॉम्प्ट लिखें।");
 if(model!=="comfyui"){ const urls={veo:"https://labs.google/fx/tools/flow",kling:"https://klingai.com/",pixverse:"https://pixverse.ai/",hailuo:"https://hailuoai.video/",huggingface:"https://huggingface.co/spaces"}; notify("इस सेवा का आधिकारिक जनरेटर नए टैब में खोलें। उसकी मुफ्त सीमा और लॉगिन शर्तें लागू होंगी।"); window.open(urls[model],"_blank","noopener"); return; }
 if(!API_BASE){notify("अपना GPU इंजन चलाने के लिए पहले backend सेट करें। निर्देश README-HI.md में हैं। यह UI अभी अकेले वीडियो render नहीं करता।");return;}
 const fd=new FormData(); fd.append("prompt",prompt); fd.append("duration",$("duration").value); fd.append("ratio",$("ratio").value);
 if(selectedImage) fd.append("image",selectedImage);
 try{const r=await fetch(`${API_BASE}/api/generate`,{method:"POST",body:fd});const data=await r.json();notify(data.message||JSON.stringify(data));}
 catch(e){notify("Backend से संपर्क नहीं हो पाया। API URL और सर्वर की स्थिति जाँचें।");}
};
$("videoInput").onchange=e=>{
 const files=[...e.target.files]; if(!files.length)return;
 $("videoGallery").innerHTML="";
 files.forEach(f=>{const v=document.createElement("video");v.controls=true;v.src=URL.createObjectURL(f);$("videoGallery").appendChild(v);});
};
renderPrompts();
if("serviceWorker" in navigator && location.protocol.startsWith("http")) navigator.serviceWorker.register("./sw.js").catch(()=>{});