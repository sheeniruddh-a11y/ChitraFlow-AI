# Architecture

Browser/PWA (GitHub Pages) -> FastAPI backend (separate host) -> ComfyUI on GPU host.
External tools are linked from the UI. Direct API integrations should be implemented only against documented official APIs and must keep secrets on the backend.

## Production checklist
- Restrict CORS to your actual frontend domain.
- Add authentication and per-user quotas before public launch.
- Add object storage for uploaded images and generated videos.
- Add job queue, progress polling, cancellation, moderation and retention policy.
- Configure ComfyUI workflow and test with a small prompt.
- Never expose GPU host or provider API keys in browser code.