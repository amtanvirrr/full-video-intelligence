# Full Video Intelligence Backend

A self-hostable media-processing service for **videos you own or are authorized to process**. It can retrieve supported public video URLs when the platform permits downloading, decode media with FFmpeg, transcribe speech with faster-whisper, and sample visual frames.

## Important platform limitation

A platform being listed does not guarantee that a URL can be downloaded. Login walls, private posts, age/region restrictions, anti-bot controls, removed content, DRM, and platform terms can prevent retrieval. This service does not use browser cookies, account credentials, DRM circumvention, or private-content workarounds. Use the upload endpoint for a file you are authorized to process when URL retrieval is unavailable.

Do not use this service to violate platform terms, copyright, privacy, or other people's rights. The operator is responsible for confirming permission.

## Features

- URL recognition for YouTube, Facebook, Instagram, and TikTok.
- Public URL retrieval through yt-dlp only when the source is actually accessible without credentials and downloading is permitted.
- Direct media upload fallback.
- FFmpeg media probing and audio decoding to 16 kHz mono WAV.
- faster-whisper transcription with timestamped segments and language detection.
- Sparse visual sampling every 15 seconds.
- FastAPI HTTP API and an MCP server entry point.
- Docker deployment and automated tests.

**Not claimed:** continuous frame-by-frame vision, guaranteed retrieval for every platform URL, full end-to-end semantic video interpretation, or public platform API partnership.

## Run locally with the Hatchable queue worker

Requirements: Docker with Compose. Configure `FVI_WORKER_WEBHOOK_SECRET` in `backend/.env` with the same value stored in Hatchable Secrets. Set `HATCHABLE_API_BASE_URL` to the Hatchable project's `/api` base URL.

```bash
cd backend
cp .env.example .env
# Edit .env and set FVI_WORKER_WEBHOOK_SECRET
docker compose up --build
```

Compose starts both the standalone FastAPI service and a persistent `fvi-worker` process. The worker polls `POST /worker/claim`, downloads only eligible public media, runs FFmpeg and faster-whisper, then posts the result to `POST /worker/callback`. Keep the worker container running. The first transcription downloads the selected Whisper model and can take longer.

To run only the queue worker after building the image: `docker compose up --build fvi-worker`.

Health check: http://localhost:8080/healthz  
OpenAPI docs: http://localhost:8080/docs

## HTTP API

### Analyze an authorized public URL

```bash
curl -X POST http://localhost:8080/v1/analyze/url \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $FVI_API_KEY" \
  -d '{"video_url":"https://www.youtube.com/watch?v=VIDEO_ID","confirm_rights":true}'
```

### Analyze an uploaded file

```bash
curl -X POST http://localhost:8080/v1/analyze/upload \
  -H "Authorization: Bearer $FVI_API_KEY" \
  -F 'confirm_rights=true' \
  -F 'file=@./video.mp4'
```

The response contains timestamped transcript segments, duration, detected language, and visual sampling metadata. Frames are sampled, not continuously inspected. Feed the returned evidence to a multimodal AI model for a complete requested analysis; do not claim visual coverage beyond the sampled frames.

## MCP server

Run the MCP server in an environment that supports Streamable HTTP:

```bash
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m app.mcp_server
```

The MCP tool is `analyze_video_url`. It requires `confirm_rights=true`. Connect the deployed MCP endpoint to an AI client that supports remote MCP. The current ChatGPT plugin package is a skill package and does not itself provision or attach this backend; connecting the MCP server is a separate client configuration step.

## Resource limits and production

The default container is CPU-based and downloads the Whisper model on first use. Large videos can take several minutes and require substantial RAM/disk. For production, use a persistent worker queue, object storage with lifecycle expiry, request quotas, per-user authentication, and isolated jobs. Do not expose an unauthenticated public endpoint. Configure a strong `FVI_API_KEY`, TLS, firewall rules, and a retention policy before deployment.

## Tests

```bash
pip install -r requirements.txt
pytest -q
```

Tests cover URL classification, unsafe/local URL rejection, API health, and rights-confirmation gates. Live platform retrieval is intentionally not represented as passing in CI because it depends on external availability and platform policy.
