# Third-Party Dependencies & Licenses

ClipHarbor uses the following open-source libraries and tools as dependencies. No code was copied from AGPL-3.0 projects (`metube` and `cobalt` were referenced only for UX/architecture inspiration).

## Backend (Python)
| Package | Repo / Source | Version | License | Purpose |
| --- | --- | --- | --- | --- |
| `fastapi` | https://github.com/fastapi/fastapi | `0.115.12` | MIT | REST API framework |
| `uvicorn` | https://github.com/encode/uvicorn | `0.34.2` | BSD-3-Clause | ASGI server bound to `127.0.0.1:8000` |
| `pydantic` | https://github.com/pydantic/pydantic | `2.11.4` | MIT | Request/response validation |
| `httpx` | https://github.com/encode/httpx | `0.28.1` | BSD-3-Clause | Safe redirect validation & API testing |
| `yt-dlp` | https://github.com/yt-dlp/yt-dlp | `2026.12.12` | Unlicense | Video extraction and download |
| `yt-dlp-ejs` | https://github.com/yt-dlp/ejs | `0.9.0` | Unlicense / MIT | YouTube JS challenge solver scripts |
| `curl-cffi` | https://github.com/lexiforest/curl_cffi | `0.14.0` | MIT | Browser TLS impersonation support for `yt-dlp` (TikTok/etc.) |
| `pytest` | https://github.com/pytest-dev/pytest | `8.3.5` | MIT | Automated backend tests |
| `pytest-asyncio` | https://github.com/pytest-dev/pytest-asyncio | `0.26.0` | Apache-2.0 | Async test runner |

## Frontend (JavaScript / TypeScript)
| Package | Repo / Source | Version | License | Purpose |
| --- | --- | --- | --- | --- |
| `react` / `react-dom` | https://github.com/facebook/react | `19.1.0` | MIT | UI library |
| `vite` | https://github.com/vitejs/vite | `6.3.3` | MIT | Dev server and production bundler |
| `tailwindcss` | https://github.com/tailwindlabs/tailwindcss | `4.1.4` | MIT | Utility-first styling |
| `shadcn/ui` style primitives | https://github.com/shadcn-ui/ui | local | MIT | Accessible button/badge patterns |
| `lucide-react` | https://github.com/lucide-icons/lucide | `0.503.0` | ISC | Icons |
| `@tanstack/react-query` | https://github.com/TanStack/query | `5.74.4` | MIT | API state and job polling |
| `i18next` / `react-i18next` | https://github.com/i18next/react-i18next | `24.2.3` / `15.4.1` | MIT | English / Urdu (RTL) localization |
| `class-variance-authority` | https://github.com/joe-bell/cva | `0.7.1` | Apache-2.0 | Component variants |
| `clsx` | https://github.com/lukeed/clsx | `2.1.1` | MIT | Class merging |
| `tailwind-merge` | https://github.com/dcastil/tailwind-merge | `3.2.0` | MIT | Tailwind class conflict resolution |
| `vitest` | https://github.com/vitest-dev/vitest | `3.1.2` | MIT | Frontend test runner |

## External Media & Runtime Tools
| Tool | Repo / Source | Version (on this PC) | License | Purpose |
| --- | --- | --- | --- | --- |
| `FFmpeg` / `ffprobe` | https://github.com/FFmpeg/FFmpeg (gyan.dev build) | `8.0.1-essentials_build` | GPL-3.0 / LGPL-2.1+ | HD audio/video merging, MP3/M4A extraction, stream verification |
| `Deno` (required for YouTube EJS) | https://github.com/denoland/deno | Pending user approval (`>= 2.3.0`) | MIT | Sandboxed JS runtime for yt-dlp YouTube extraction |

## Visual Media Assets
| Asset | Source | Author | License | Local Files |
| --- | --- | --- | --- | --- |
| Hero harbor photo at dusk ("Assorted Boats on Body of Water during Sunset") | https://www.pexels.com/photo/assorted-boats-on-body-of-water-during-sunset-237289/ (CDN: `images.pexels.com/photos/237289/pexels-photo-237289.jpeg`) | Community contributor listed on Pexels photo page #237289 (automated HTML fetch returned HTTP 403) | Pexels License (free for personal & commercial use, no attribution required, no watermark) | `frontend/public/images/hero-harbor-1600.webp` (`1600×984`, `109 KB`), `frontend/public/images/hero-harbor-960.webp` (`960×590`, `50.6 KB`) |

## Local Fonts (Bundled via npm)
| Font | Package | License |
| --- | --- | --- |
| `Fraunces` | `@fontsource/fraunces` | SIL OFL 1.1 |
| `Inter` | `@fontsource/inter` | SIL OFL 1.1 |
| `Noto Sans Arabic` | `@fontsource/noto-sans-arabic` | SIL OFL 1.1 |

## Design Inspiration Only (Zero Code Copied)
- `alexta69/metube` (AGPL-3.0) — queue progress workflow ideas only
- `imputnet/cobalt` (AGPL-3.0) — clean minimalist single-input UX ideas only
