# Full Video Intelligence

Evidence-led video understanding for YouTube, Facebook, Instagram, and TikTok, with an optional self-hosted media-processing backend.

<p align="center"><img src="assets/full-video-intelligence-logo.svg" alt="Full Video Intelligence" width="180"></p>
<p align="center"><strong>Understand videos beyond watching.</strong></p>
<p align="center"><a href="https://Full-Video-Intelligence.igniix.com">Website</a> · <a href="https://github.com/amtanvirrr/full-video-intelligence">GitHub</a> · <a href="https://chatgpt.com/plugins/plugins_6b1d3c86a2608191b4512298458daaf3">ChatGPT plugin</a></p>

## Project components

1. **ChatGPT skill package** — evidence-first instructions for analyzing video media actually accessible to the AI environment.
2. **Backend (beta)** — Dockerized FastAPI service and persistent Hatchable queue worker that can retrieve eligible public URLs, decode media with FFmpeg, transcribe speech with faster-whisper, and sample frames every 15 seconds.
3. **MCP bridge (beta)** — exposes `analyze_video_url` for AI clients that support remote MCP after the backend is deployed and connected.

## Supported platform URL families

- YouTube videos and Shorts
- Facebook videos and Reels
- Instagram Reels and video posts
- TikTok videos

**A supported URL is not a guarantee of retrieval.** Public posts may still be unavailable because of platform policy, login/age/region restrictions, anti-bot controls, deleted content, format changes, or lack of permission to download. The backend does not use cookies, account credentials, DRM workarounds, or private-content bypasses. Use the upload API for media you own or are authorized to process.

## Backend quick start

Requirements: Docker + Docker Compose.

```bash
cd backend
cp .env.example .env
# Set a strong FVI_API_KEY in .env before exposing the service.
docker compose up --build
```

- Health: `http://localhost:8080/healthz`
- API docs: `http://localhost:8080/docs`
- URL processing: `POST /v1/analyze/url`
- File upload: `POST /v1/analyze/upload`

Full instructions and limitations: [backend/README.md](backend/README.md). The Hatchable queue worker runs as a separate persistent Docker service and requires the worker webhook secret.

The backend currently returns timestamped speech transcription and sparse visual-sampling metadata. It does **not** claim continuous visual inspection or a complete semantic video report. A connected multimodal AI client must inspect returned evidence and report sampling gaps.

## ChatGPT plugin

Open the [ChatGPT plugin page](https://chatgpt.com/plugins/plugins_6b1d3c86a2608191b4512298458daaf3) and follow the access instructions shown there. The plugin is a skill package; it does not automatically provision a hosted backend or connect to a separately deployed MCP server. To use the backend from an MCP-capable AI client, deploy and connect the MCP endpoint separately.

The current plugin is user-scoped/private. A public GitHub repository does not automatically make the ChatGPT plugin publicly installable.

## Evidence-first principles

- Never claim full inspection unless the full media was retrieved and inspected.
- Distinguish transcript, audio, visual frames, OCR, metadata, and external sources.
- Disclose sparse sampling intervals and inaccessible ranges.
- Use timestamps only when supported by the source timeline.
- Never invent scenes, dialogue, transcript text, or findings.

## Contributing

Bug reports, docs improvements, and focused pull requests are welcome. Do not submit credentials, private media, session cookies, or personal information.

## License

MIT. See [LICENSE](LICENSE).

**Maintainer:** [@amtanvirrr](https://github.com/amtanvirrr) · **Publisher:** IGNIiX
