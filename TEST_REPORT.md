# ClipHarbor Test Report

Updated: 2026-12-24  
Environment: Windows PC, Python `3.11.8` (`backend\.venv`), Node `v20.19.6`, npm `11.6.0`, FFmpeg/ffprobe `8.0.1-essentials_build-www.gyan.dev`, `yt-dlp` `2026.12.12`, `yt-dlp-ejs` `0.9.0`, **Deno `2.9.9`** (`backend\bin\deno.exe`, PATH untouched), **`curl-cffi` `0.14.0`** (MIT, 33 impersonation targets).  
Disk free at check time: `C:` `3.80 GB`, `D:` `3.18 GB`.  
`/api/health`: `status=ok`, `warnings=[]`, `ffmpeg_available=true`, `ffprobe_available=true`, `deno_available=true`, `max_concurrent_jobs=3`.

## Forensic Root Cause of "No video is downloading now"
Inspecting `/api/health`, `task-425.log`, and `%TEMP%\clipharbor_jobs` revealed:
1. **Queue jammed by 2 stalled Facebook downloads:** `active_jobs=2, queued_jobs=2` filled `max_concurrent_jobs=2` with two duplicate Facebook `1080p` jobs frozen at `58.9%` (`sIESq3LV8RmelVNwPnXoIsCh`) and `39.9%` (`uCF3jKypKTxszD0OICBzdwH1`). Every subsequent Facebook, TikTok, and YouTube download sat stuck in `queued`.
2. **Duplicate jobs on repeated clicks:** Six identical YouTube `13.63 MB` copies (`MxWp...`, `j84C...`, `OAdP...`, `fH7Y...`, `LrwU...`, `fVKG...`) and four identical TikTok/Facebook jobs were spawned because the backend did not deduplicate `(canonical_url, format_id)`.
3. **Double extraction:** `POST /api/download` called `ydl.download([url])`, re-running the full extractor after `POST /api/info` had already fetched the metadata (extra latency, `504 Gateway Timeout` under load, higher anti-bot trigger rate).

## Fixes Applied (strict TLS ON, zero cookies/bypass)
1. **Job deduplication (`backend/app/jobs/manager.py`):** Reuses an existing active or unexpired ready job for the same `(canonical_url, format_id)`. Added `test_duplicate_active_job_is_reused`.
2. **Reuse extracted metadata (`backend/app/services/ytdlp_service.py`):** Caches `raw_info` in memory (TTL 120s) and uses `ydl.process_ie_result(copy.deepcopy(raw_info), download=True)` on attempt 0 so downloads do not re-extract. Falls back to fresh `ydl.download([url])` on retry if a CDN link expires/throttles.
3. **Queue & timeout tuning (`backend/app/config.py`, `url_validator.py`):** `max_concurrent_jobs=3`, `extract_timeout_seconds=60`, `socket_timeout=20`, redirect `HEAD` timeout `4.0s` (max 3 hops).
4. **Frontend lazy loading (`frontend/src/App.tsx`):** Secondary pages (`HowToUsePage`, `FaqPage`, `TermsPage`, `PrivacyPage`) split into lazy chunks with `<Suspense>` skeleton fallback.
5. **Prior fixes retained:** `curl-cffi==0.14.0`, conditional `compat_opts: ["no-certifi"]` (strict TLS), direct-HTTPS preference over HLS `m3u8`, short-side vertical resolution labels, native MP3 detection, Windows cancel cleanup `finally` + sweep.

## PART A — Verified End-to-End Platform Matrix

| Platform / Link | Preview (`/api/info`) | Video w/ Sound + `ffprobe` | MP3 + `ffprobe` | Deduplication | Cancel & Cleanup | Status |
| --- | --- | --- | --- | --- | --- | --- |
| **Facebook** (`share/r/1F4KDg8WfH`) | `12,823 ms` (`202 ms` cached), 4 formats (note: 1 transient timeout on first try) | `c9Y8mpn0JMNFB0bgZDTUuHEP`: `9,460,093 B`, `dl=35.9 s`, `merge=221 ms`. `ffprobe`: `av1 1080×1920` + `aac 44100 Hz stereo`, `29.67 s` | `714,225 B`, `dl=6.12 s`, `pp=965 ms`. `ffprobe`: `mp3 44100 Hz stereo 192 kbps`, `29.70 s` | **PASS** (`DEDUP=True`) | **PASS** (`status=cancelled`) | **PASS** |
| **TikTok** (`vt.tiktok.com/ZSggoAq9m`) | `2,185 ms`, 4 formats | `Jz8lopNTHSKQyh4I9q20P4VZ`: `2,758,498 B`, `dl=1.22 s`, `merge=0 ms`. `ffprobe`: `h264 576×576` + `aac 44100 Hz stereo`, `79.37 s` | `1,270,051 B`, `dl=4.67 s`, `pp=0 ms` (native MP3). `ffprobe`: `mp3 44100 Hz stereo 128 kbps`, `79.36 s` | **PASS** (`DEDUP=True`) | Fast 720p finished in `<1s` before cancel click | **PASS** |
| **YouTube** (`youtu.be/78iVnV4HU9Y`) | `8,999 ms`, 10 formats (4K–144p + M4A + MP3) | `Jh6oUukOZKrmhuStQm9Ykpvl` (720p `136`): `24,415,811 B`, `dl=86.1 s`, `merge=290 ms`. `ffprobe`: `h264 1280×720` + `aac 44100 Hz stereo`, `184.85 s` | `4,438,241 B`, `dl=16.0 s`, `pp=4.41 s`. `ffprobe`: `mp3 44100 Hz stereo 192 kbps`, `184.85 s` | **PASS** (`DEDUP=True`) | **PASS** (`ecOfVBtF8xu0Gcao86QFVw2V`: `cancelled`, **0 leftover files** after handle release) | **PASS** |
| **Instagram** | — | — | — | — | — | **NOT TESTED** (awaiting link) |

Also verified user's earlier completed YouTube file `MxWpM70HRumqNlQsjvkqvu9B`: `h264 1280×720` + `aac 44100 Hz stereo`, `320.76 s`, `14.29 MB`. Earlier TikTok file `88YtoxqzKe7GTt0ChZ40hOFp` auto-expired after 15 minutes as designed.

## PART B — Speed Measurements (Before vs After)

| Metric | Before | After | Result |
| --- | --- | --- | --- |
| Preview latency (cached same URL) | Full re-extract (`8–17 s`) | **`202 ms`** (FB cached hit) | **~40–60× faster** |
| Download-phase re-extraction | Re-ran extractor (`~2–17 s` extra) | **`0 ms`** (`process_ie_result` reuses `raw_info`) | **Eliminated double-extract + lowered bot-check risk** |
| Duplicate job submissions | Spawned 6 identical downloads | **`DEDUP=True`** (reuses active/ready job) | **Stops queue clogging & wasted bandwidth** |
| FFmpeg merge (HD video + audio) | `-c copy` | **`221 ms`** (FB 1080p AV1+AAC), **`290 ms`** (YT 720p H.264+AAC), **`0 ms`** (TikTok MP3 native) | **Lossless & sub-second** |
| Frontend CSS bundle | `45.82 kB` (`8.55 kB` gzip) | **`43.74 kB`** (`8.37 kB` gzip) | **Smaller** |
| Frontend JS code-splitting | Single `378.64 kB` (`115.30 kB` gzip) chunk | `index` `378.06 kB` + 4 lazy chunks (`0.60–0.73 kB` each) | **Secondary pages lazy-loaded** |
| Frontend build time | `14.23 s` | **`9.02 s`** | **Faster** |
| `4` vs `8` concurrent fragments benchmark | `4` (default) | **NOT TESTED** — fresh uncached benchmark hit YouTube bot check (`Sign in to confirm you're not a bot`) after repeated requests; no bypass attempted. Kept default `4` (configurable up to `8`). | Honest external blocker |

## Automated Tests
- Backend `pytest`: **63/63 PASS** (`2.77s`)
- Frontend `vitest run`: **4/4 files, 7/7 tests PASS**
- Production build `tsc -b && vite build`: **PASS** (`9.02s`)
