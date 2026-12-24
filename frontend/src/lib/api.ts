import type { Platform } from "./platform";

export type MediaKind = "video" | "audio";

export type JobStatus =
  | "queued"
  | "extracting"
  | "downloading"
  | "merging"
  | "ready"
  | "cancelled"
  | "failed"
  | "expired";

export interface FormatOption {
  id: string;
  kind: MediaKind;
  label: string;
  container: string;
  height: number | null;
  width: number | null;
  fps: number | null;
  vcodec: string | null;
  acodec: string | null;
  abr_kbps: number | null;
  filesize_bytes: number | null;
  filesize_estimated: boolean;
  needs_merge: boolean;
  needs_reencode: boolean;
  recommended: boolean;
}

export interface VideoInfoResponse {
  url: string;
  canonical_url: string;
  platform: Platform;
  video_id: string | null;
  title: string;
  uploader: string | null;
  duration_seconds: number | null;
  thumbnail_url: string | null;
  formats: FormatOption[];
  recommended_format_id: string | null;
  cached: boolean;
  extract_ms: number;
}

export interface JobTiming {
  extract_ms: number;
  download_ms: number;
  postprocess_ms: number;
  total_ms: number;
}

export interface JobResponse {
  id: string;
  status: JobStatus;
  platform: Platform;
  url: string;
  format_id: string;
  format_label: string;
  title: string | null;
  thumbnail_url: string | null;
  progress_percent: number;
  downloaded_bytes: number;
  total_bytes: number | null;
  speed_bps: number | null;
  eta_seconds: number | null;
  filename: string | null;
  file_size_bytes: number | null;
  media_kind: MediaKind;
  error_code: string | null;
  error_message: string | null;
  download_url: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
  timing: JobTiming;
}

export interface HealthResponse {
  status: "ok" | "degraded";
  app: string;
  version: string;
  yt_dlp_version: string | null;
  ffmpeg_available: boolean;
  ffprobe_available: boolean;
  deno_available: boolean;
  deno_version: string | null;
  deno_meets_min: boolean;
  active_jobs: number;
  queued_jobs: number;
  concurrent_fragments: number;
  max_concurrent_jobs: number;
  file_ttl_seconds: number;
  cache_entries: number;
  warnings: string[];
}

export class ApiError extends Error {
  code: string;
  status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(url, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });
  } catch {
    throw new ApiError(
      "network_error",
      "Could not reach the local backend on http://127.0.0.1:8000. Make sure start.bat is running.",
      0,
    );
  }

  if (!resp.ok) {
    let code = "internal_error";
    let message = `Request failed (${resp.status})`;
    try {
      const body = await resp.json();
      if (body?.error?.code) code = body.error.code;
      if (body?.error?.message) message = body.error.message;
    } catch {
      // Keep fallback message
    }
    throw new ApiError(code, message, resp.status);
  }

  return (await resp.json()) as T;
}

export function fetchHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/api/health");
}

export function fetchVideoInfo(url: string): Promise<VideoInfoResponse> {
  return requestJson<VideoInfoResponse>("/api/info", {
    method: "POST",
    body: JSON.stringify({ url }),
  });
}

export function createDownloadJob(url: string, formatId: string): Promise<JobResponse> {
  return requestJson<JobResponse>("/api/download", {
    method: "POST",
    body: JSON.stringify({ url, format_id: formatId }),
  });
}

export function getJobStatus(jobId: string): Promise<JobResponse> {
  return requestJson<JobResponse>(`/api/jobs/${encodeURIComponent(jobId)}`);
}

export function cancelDownloadJob(jobId: string): Promise<JobResponse> {
  return requestJson<JobResponse>(`/api/jobs/${encodeURIComponent(jobId)}`, {
    method: "DELETE",
  });
}
