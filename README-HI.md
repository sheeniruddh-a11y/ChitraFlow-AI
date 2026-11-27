# ChitraFlow AI

Live frontend: https://sheeniruddh-a11y.github.io/ChitraFlow-AI/

## उपलब्ध
Hindi-first PWA, Text-to-Video/Image-to-Video interface, backend health check, ComfyUI image upload + generation queue bridge + status polling + video streaming, local prompt library/gallery और external AI tool directory.

## मुफ्त GPU से सीधे जनरेशन (नया)
वेबसाइट के Generate बटन में अब Hugging Face के सार्वजनिक LTX Video ZeroGPU Space का direct fallback जोड़ा गया है। Backend URL खाली रहने पर Text-to-Video और Image-to-Video अनुरोध सीधे इस साझा Space पर भेजे जाते हैं। Space का API/लोड बदलने, कतार लंबी होने या मुफ्त quota समाप्त होने पर अनुरोध विफल हो सकता है। UI में 10 सेकंड विकल्प होने पर भी LTX Space की अधिकतम सीमा 8.5 सेकंड है। यह निजी/गारंटीड GPU सेवा नहीं है।

वास्तविक जनरेशन के लिए जरूरी
GitHub Pages केवल static website host करता है, GPU या Python API नहीं। Backend code ComfyUI bridge देता है, लेकिन repository का workflow JSON placeholder template है, runnable AI model graph नहीं। आपको GPU host, ComfyUI, compatible video model/custom nodes और उसी model का API-format workflow चाहिए। कोई universal workflow नहीं होता। GPU hosting और free/unlimited usage की गारंटी नहीं।

ComfyUI में अपना video workflow खोलें, API format में export करें और positive prompt field में __PROMPT__, image loader में __IMAGE__, width/height में __WIDTH__/__HEIGHT__, frame count में __FRAMES__ placeholders लगाकर backend/workflows/video_api.json में रखें। Video node को ComfyUI history में gifs या videos output देना चाहिए। फिर environment में COMFYUI_ENABLED=true, COMFYUI_URL और CORS_ORIGINS सेट करें। Backend पर Python 3.11+, requirements install करके uvicorn app:app --host 0.0.0.0 --port 8000 चलाएँ। Website के Engine Connection में backend HTTPS URL डालें।

## सुरक्षा
इस starter में user authentication, per-user quotas, persistent queue या persistent storage नहीं है। इसे बिना सुरक्षा public internet पर expose न करें। Production से पहले authentication, rate limits, HTTPS, exact CORS, job cleanup, persistent storage और monitoring लगाएँ। API keys frontend में न रखें।
