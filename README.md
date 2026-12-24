# ClipHarbor

Your personal, localhost-only video and audio saver for public videos **you own or have permission to save**. Runs strictly on your PC (`127.0.0.1`) with no Docker, WSL, Redis, Nginx, cloud server, cookies, passwords, popups, or ads.

## Features
- **Supported platforms:** YouTube, TikTok, Instagram, and Facebook (dedicated adapter per platform; public links only).
- **Real quality options:** Video up to 4K (never upscaled) plus M4A and MP3. Defaults to `1080p MP4 (H.264/AAC)` when available, and uses short-side resolution labels for vertical videos (e.g., `576p Vertical`, `720p Vertical`).
- **Fast local pipeline:** Metadata TTL cache (`120s`), extracted metadata reuse on download (no double extraction), job deduplication, `4 MiB` HTTP chunked Range downloads, `8` concurrent fragments, throttled-link re-extraction retry, and FFmpeg stream copy (`-c copy`) when compatible.
- **Bilingual & responsive UI:** Warm coastal editorial design with local fonts (`Fraunces`, `Inter`, `Noto Sans Arabic`), Light/Dark modes, English/Urdu RTL, mobile menu, `360px` / `768px` / `1440px` layouts, and keyboard accessibility.
- **Built-in safety:** Exact HTTPS hostname allowlist, private/loopback IP blocking via DNS resolution, redirect-hop validation, no shell execution (`shell=False`), safe Windows filenames, random job IDs, rate limiting, `2 GB` / `3-hour` limits, and automatic `15-minute` temp cleanup.

## Requirements
- Windows 10/11
- **Python 3.11+** — https://www.python.org/downloads/
- **Node.js 20+** — https://nodejs.org/
- **FFmpeg & ffprobe** (required for HD merging and MP3 conversion)
- **Deno >= 2.3.0** (required by `yt-dlp-ejs` for YouTube JavaScript extraction)

> `curl-cffi==0.14.0` (used by `yt-dlp` for browser TLS impersonation on platforms like TikTok) is installed automatically inside `backend\.venv` via `backend\requirements.txt`.

### Installing FFmpeg (Windows)
1. Download an official **release essentials** build from https://www.gyan.dev/ffmpeg/builds/ (or https://ffmpeg.org/download.html).
2. Extract the archive and add the `bin\` folder (containing `ffmpeg.exe` and `ffprobe.exe`) to your system `PATH` — **or** place `ffmpeg.exe` and `ffprobe.exe` inside `backend\bin\`.
3. Verify:
   ```powershell
   ffmpeg -version
   ffprobe -version
   ```

### Installing Deno (Windows, project-local recommended)
1. Download `deno-x86_64-pc-windows-msvc.zip` from https://github.com/denoland/deno/releases (download **`deno`**, not `denort`).
2. Extract `deno.exe` into **`backend\bin\deno.exe`** (no system `PATH` change required) — **or** install Deno on your system `PATH`.
3. Verify:
   ```powershell
   .\backend\bin\deno.exe --version
   ```
   Make sure the version is **`2.3.0` or newer**.

## Quick Start
1. Clone this repository:
   ```powershell
   git clone https://github.com/shahzad-laghari/ClipHarbor.git
   cd ClipHarbor
   ```
2. Run **`setup.bat`** once (creates `backend\.venv`, installs Python deps from `backend\requirements.txt`, installs npm deps from `frontend\package-lock.json`, and checks FFmpeg/Deno).
3. Run **`start.bat`** to start both local servers:
   - Website: `http://127.0.0.1:5173`
   - Backend health: `http://127.0.0.1:8000/api/health`
   - API docs: `http://127.0.0.1:8000/api/docs`
4. Run **`stop.bat`** to stop both servers cleanly and release ports `8000` and `5173`.
5. Run **`update.bat`** anytime to upgrade `yt-dlp` and `yt-dlp-ejs`.

## Manual Setup & Tests
```powershell
# Backend
py -3.11 -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend
cd ..\frontend
npm ci
npm test
npm run build
```

## API Endpoints
- `GET /api/health` — backend status, FFmpeg/ffprobe/Deno/yt-dlp versions, queue stats
- `POST /api/info` — `{ "url": "https://..." }` → real available formats & preview metadata
- `POST /api/download` — `{ "url": "https://...", "format_id": "..." }` → queued (or deduplicated active/ready) job
- `GET /api/jobs/{id}` — live progress, speed, ETA, timing metrics
- `DELETE /api/jobs/{id}` — cancel job and remove temporary files
- `GET /api/files/{id}` — stream completed file with safe RFC 5987 `Content-Disposition`

## Optional Configuration
See [`.env.example`](.env.example) for all optional `CLIPHARBOR_*` environment variables and their built-in defaults.

## Licenses & Credits
All open-source dependencies, bundled fonts, and the dusk harbor hero photo license are documented in [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Responsible Use
Only download videos you own or have permission to save. Private, paid, login-required, and DRM-protected content is intentionally unsupported. If a platform temporarily shows a bot-check or login requirement, ClipHarbor does not bypass it or use cookies/passwords.
