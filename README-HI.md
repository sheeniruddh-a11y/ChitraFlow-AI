# ChitraFlow AI

ChitraFlow AI एक responsive web app / PWA starter है। इसमें Text-to-Video और Image-to-Video UI, external AI tools directory, prompt library, local video preview gallery और FastAPI backend scaffold शामिल हैं।

## जरूरी सच्चाई
यह ZIP अपने-आप मुफ्त/unlimited AI वीडियो नहीं बनाता। वास्तविक जनरेशन के लिए किसी समर्थित provider की API या अपने GPU पर ComfyUI server चाहिए। बाहरी वेबसाइटों की free limits अलग-अलग हैं। API keys केवल backend `.env` में रखें।

## Android टैबलेट पर preview
ZIP extract करें और `web/index.html` ब्राउज़र में खोलें। Backend के लिए Python 3.11+ और अलग server चाहिए। GitHub Pages केवल frontend होस्ट करेगा; Python backend या GPU inference नहीं।

## संरचना
- `web/`: responsive frontend + PWA
- `backend/`: FastAPI API scaffold
- `backend/workflows/`: ComfyUI workflow placeholder
- `.github/workflows/`: GitHub Pages deployment
- `docs/`: architecture notes

पहले frontend deploy करें, फिर backend/GPU host और provider जोड़ें।