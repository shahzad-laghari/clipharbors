import { Clock, User } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Badge } from "@/components/ui/badge";
import type { VideoInfoResponse } from "@/lib/api";
import { formatDuration, formatElapsed } from "@/lib/format";
import { PLATFORM_LABELS } from "@/lib/platform";

interface VideoPreviewProps {
  info: VideoInfoResponse;
}

export function VideoPreview({ info }: VideoPreviewProps) {
  const { t } = useTranslation();

  return (
    <div className="flex flex-col gap-5 md:flex-row md:items-start md:gap-6">
      {info.thumbnail_url ? (
        <div className="relative aspect-video w-full shrink-0 overflow-hidden rounded-[8px] border border-[var(--border)] bg-[var(--surface-subtle)] md:w-64">
          <img
            src={info.thumbnail_url}
            alt={info.title}
            loading="lazy"
            referrerPolicy="no-referrer"
            className="h-full w-full object-cover"
          />
          {info.duration_seconds != null && (
            <span
              dir="ltr"
              className="absolute bottom-2 end-2 rounded-[4px] bg-[#17211f]/88 px-2 py-0.5 text-xs font-medium tabular-nums text-[#faf7f2]"
            >
              {formatDuration(info.duration_seconds)}
            </span>
          )}
        </div>
      ) : (
        <div className="flex aspect-video w-full shrink-0 items-center justify-center rounded-[8px] border border-[var(--border)] bg-[var(--surface-subtle)] text-sm font-medium text-[var(--fg-muted)] md:w-64">
          {PLATFORM_LABELS[info.platform]}
        </div>
      )}

      <div className="flex min-w-0 flex-1 flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2.5">
          <Badge tone="neutral">{PLATFORM_LABELS[info.platform]}</Badge>
          {info.cached ? (
            <Badge tone="success">{t("preview.cached")}</Badge>
          ) : (
            info.extract_ms > 0 && (
              <span className="text-xs text-[var(--fg-muted)]">
                {t("preview.extractedIn")}: {formatElapsed(info.extract_ms)}
              </span>
            )
          )}
        </div>

        <h2 className="font-display line-clamp-2 text-xl font-semibold leading-snug text-[var(--fg)] sm:text-2xl">
          {info.title}
        </h2>

        <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5 text-sm text-[var(--fg-muted)]">
          {info.uploader && (
            <span className="inline-flex min-w-0 items-center gap-1.5">
              <User className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="truncate">{info.uploader}</span>
            </span>
          )}
          <span className="inline-flex items-center gap-1.5">
            <Clock className="h-4 w-4 shrink-0" aria-hidden="true" />
            <span dir="ltr" className="tabular-nums">
              {formatDuration(info.duration_seconds)}
            </span>
          </span>
        </div>
      </div>
    </div>
  );
}
