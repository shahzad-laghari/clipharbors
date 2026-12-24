import { AlertCircle, CheckCircle2, Download, Loader2, RotateCcw, XCircle } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { JobResponse } from "@/lib/api";
import { formatBytes, formatElapsed, formatEta, formatSpeed } from "@/lib/format";

interface JobProgressProps {
  job: JobResponse;
  isCancelling: boolean;
  canRetry: boolean;
  onCancel: () => void;
  onRetry: () => void;
}

const ACTIVE_STATES = new Set(["queued", "extracting", "downloading", "merging"]);

export function JobProgress({
  job,
  isCancelling,
  canRetry,
  onCancel,
  onRetry,
}: JobProgressProps) {
  const { t } = useTranslation();
  const isActive = ACTIVE_STATES.has(job.status);
  const percent = Math.max(0, Math.min(100, job.progress_percent));
  const statusLabel = t(`job.${job.status}`, { defaultValue: job.status });

  const tone =
    job.status === "ready"
      ? "success"
      : job.status === "failed" || job.status === "expired"
        ? "danger"
        : job.status === "cancelled"
          ? "warning"
          : "accent";

  const barColor =
    job.status === "ready"
      ? "var(--success)"
      : job.status === "failed" || job.status === "expired"
        ? "var(--danger)"
        : "var(--primary)";

  return (
    <section
      aria-live="polite"
      className="editorial-card animate-reveal p-4 sm:p-6"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2.5">
            <h3 className="font-display text-lg font-semibold text-[var(--fg)]">
              {t("job.title")}
            </h3>
            <Badge tone={tone}>
              {isActive && <Loader2 className="h-3 w-3 animate-spin" aria-hidden="true" />}
              {job.status === "ready" && <CheckCircle2 className="h-3 w-3" aria-hidden="true" />}
              {(job.status === "failed" || job.status === "expired") && (
                <AlertCircle className="h-3 w-3" aria-hidden="true" />
              )}
              <span>{statusLabel}</span>
            </Badge>
          </div>
          <p className="mt-1 truncate text-sm text-[var(--fg-muted)]">
            {job.title || job.url} — <span dir="ltr">{job.format_label}</span>
          </p>
        </div>

        <span dir="ltr" className="font-display text-2xl font-semibold tabular-nums text-[var(--fg)]">
          {Math.round(percent)}%
        </span>
      </div>

      <div
        role="progressbar"
        aria-valuenow={Math.round(percent)}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={t("job.title")}
        className="mt-4 h-2 w-full overflow-hidden rounded-full bg-[var(--surface-subtle)]"
      >
        <div
          className="h-full rounded-full transition-[width] duration-200 ease-out"
          style={{ width: `${percent}%`, backgroundColor: barColor }}
        />
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-x-5 gap-y-1.5 text-xs text-[var(--fg-muted)] sm:text-sm">
        {isActive && (
          <>
            <span>
              {t("job.speed")}:{" "}
              <strong dir="ltr" className="font-semibold text-[var(--fg)]">
                {formatSpeed(job.speed_bps)}
              </strong>
            </span>
            <span>
              {t("job.eta")}:{" "}
              <strong dir="ltr" className="font-semibold text-[var(--fg)]">
                {formatEta(job.eta_seconds)}
              </strong>
            </span>
            {job.downloaded_bytes > 0 && (
              <span dir="ltr" className="tabular-nums">
                {formatBytes(job.downloaded_bytes) || "0 B"}
                {job.total_bytes ? ` / ${formatBytes(job.total_bytes)}` : ""}
              </span>
            )}
          </>
        )}

        {job.status === "ready" && (
          <>
            {job.file_size_bytes != null && (
              <strong dir="ltr" className="font-semibold text-[var(--fg)]">
                {formatBytes(job.file_size_bytes)}
              </strong>
            )}
            {job.timing.total_ms > 0 && (
              <span>
                {t("job.elapsed")}:{" "}
                <strong dir="ltr" className="font-semibold text-[var(--fg)]">
                  {formatElapsed(job.timing.total_ms)}
                </strong>
              </span>
            )}
            <span>{t("job.expiresNote")}</span>
          </>
        )}

        {(job.status === "failed" || job.status === "cancelled") && job.error_message && (
          <span className="font-medium text-[var(--danger)]">
            {job.error_code
              ? t(`errors.${job.error_code}`, { defaultValue: job.error_message })
              : job.error_message}
          </span>
        )}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-2">
        {isActive && (
          <Button
            type="button"
            variant="danger"
            size="md"
            onClick={onCancel}
            disabled={isCancelling}
          >
            <XCircle className="h-4 w-4" aria-hidden="true" />
            <span>{t("job.cancel")}</span>
          </Button>
        )}

        {job.status === "ready" && job.download_url && (
          <a
            href={job.download_url}
            download={job.filename || undefined}
            className="focus-ring inline-flex h-10 items-center justify-center gap-2 rounded-[8px] bg-[var(--success)] px-5 text-sm font-semibold text-white transition-opacity hover:opacity-95 dark:text-[#0d1f17]"
          >
            <Download className="h-4 w-4" aria-hidden="true" />
            <span>{t("job.saveFile")}</span>
          </a>
        )}

        {(job.status === "failed" || job.status === "cancelled" || job.status === "expired") &&
          canRetry && (
            <Button type="button" variant="secondary" size="md" onClick={onRetry}>
              <RotateCcw className="h-4 w-4" aria-hidden="true" />
              <span>{t("job.retry")}</span>
            </Button>
          )}
      </div>
    </section>
  );
}
