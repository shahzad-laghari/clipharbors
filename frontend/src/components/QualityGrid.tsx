import { Download, Loader2 } from "lucide-react";
import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { FormatOption, MediaKind } from "@/lib/api";
import { formatBytes } from "@/lib/format";
import { cn } from "@/lib/utils";

interface QualityGridProps {
  formats: FormatOption[];
  selectedFormatId: string;
  onSelectFormat: (id: string) => void;
  onDownloadFormat: (id: string) => void;
  isStarting: boolean;
}

function qualityTitle(fmt: FormatOption): string {
  if (fmt.kind === "audio") {
    return `${fmt.container.toUpperCase()}${fmt.abr_kbps ? ` (${fmt.abr_kbps} kbps)` : ""}`;
  }
  const isVertical = Boolean(fmt.width && fmt.height && fmt.height > fmt.width);
  const tier = isVertical && fmt.width ? fmt.width : fmt.height;
  if (!tier) return "Best";
  if (tier >= 2160) return isVertical ? "4K Vertical" : "4K (2160p)";
  if (tier >= 1440) return isVertical ? "2K Vertical" : "2K (1440p)";
  return `${tier}p${isVertical ? " Vertical" : ""}`;
}

export function QualityGrid({
  formats,
  selectedFormatId,
  onSelectFormat,
  onDownloadFormat,
  isStarting,
}: QualityGridProps) {
  const { t } = useTranslation();
  const [tab, setTab] = useState<MediaKind>("video");

  const videoFormats = formats.filter((f) => f.kind === "video");
  const audioFormats = formats.filter((f) => f.kind === "audio");
  const visible = tab === "video" ? videoFormats : audioFormats;

  return (
    <div className="mt-6 border-t border-[var(--border)] pt-5">
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[var(--border)]">
        <div role="tablist" aria-label={t("formats.title")} className="flex items-center gap-6">
          <button
            role="tab"
            type="button"
            aria-selected={tab === "video"}
            onClick={() => setTab("video")}
            className={cn(
              "focus-ring -mb-px border-b-2 pb-3 text-sm transition-colors duration-150 cursor-pointer",
              tab === "video"
                ? "border-[var(--primary)] font-semibold text-[var(--fg)]"
                : "border-transparent font-medium text-[var(--fg-muted)] hover:text-[var(--fg)]",
            )}
          >
            {t("formats.videoTab")} ({videoFormats.length})
          </button>
          <button
            role="tab"
            type="button"
            aria-selected={tab === "audio"}
            onClick={() => setTab("audio")}
            className={cn(
              "focus-ring -mb-px border-b-2 pb-3 text-sm transition-colors duration-150 cursor-pointer",
              tab === "audio"
                ? "border-[var(--primary)] font-semibold text-[var(--fg)]"
                : "border-transparent font-medium text-[var(--fg-muted)] hover:text-[var(--fg)]",
            )}
          >
            {t("formats.audioTab")} ({audioFormats.length})
          </button>
        </div>

        <span className="pb-3 text-xs font-medium text-[var(--fg-muted)]">
          {t("formats.title")}
        </span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full min-w-[300px] border-collapse text-start">
          <thead>
            <tr className="border-b border-[var(--border)] text-[11px] font-semibold uppercase tracking-wider text-[var(--fg-muted)]">
              <th className="py-3 pe-3 text-start">{t("formats.colQuality")}</th>
              <th className="hidden py-3 px-3 text-start sm:table-cell">{t("formats.colFormat")}</th>
              <th className="py-3 px-3 text-start">{t("formats.colSize")}</th>
              <th className="py-3 ps-3 text-end">{t("formats.colAction")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--border)]">
            {visible.map((fmt) => {
              const sizeText = formatBytes(fmt.filesize_bytes);
              const active = selectedFormatId === fmt.id;
              const startingThis = isStarting && active;
              const codecText =
                fmt.kind === "video"
                  ? [fmt.vcodec, fmt.acodec, fmt.fps ? `${Math.round(fmt.fps)}fps` : null]
                      .filter(Boolean)
                      .join(" / ") || fmt.container.toUpperCase()
                  : [fmt.acodec, fmt.abr_kbps ? `${fmt.abr_kbps} kbps` : null]
                      .filter(Boolean)
                      .join(" / ");

              return (
                <tr
                  key={fmt.id}
                  onClick={() => onSelectFormat(fmt.id)}
                  className={cn(
                    "transition-colors duration-150",
                    fmt.recommended
                      ? "bg-[var(--primary-soft)]/55"
                      : "hover:bg-[var(--surface-subtle)]/65",
                  )}
                >
                  <td className="py-3.5 pe-3 align-middle">
                    <div className="flex flex-wrap items-center gap-2">
                      <span dir="ltr" className="text-sm font-semibold text-[var(--fg)]">
                        {qualityTitle(fmt)}
                      </span>
                      <Badge tone="neutral">{fmt.container.toUpperCase()}</Badge>
                      {fmt.recommended && <Badge tone="accent">{t("formats.recommended")}</Badge>}
                    </div>
                    <p dir="ltr" className="mt-1 text-xs text-[var(--fg-muted)] sm:hidden">
                      {codecText}
                    </p>
                  </td>
                  <td className="hidden py-3.5 px-3 align-middle text-xs text-[var(--fg-muted)] sm:table-cell">
                    <span dir="ltr">{codecText}</span>
                    {fmt.needs_merge && (
                      <span className="ms-2 text-[11px]">{t("formats.mergeNote")}</span>
                    )}
                    {!fmt.needs_merge && fmt.needs_reencode && (
                      <span className="ms-2 text-[11px]">{t("formats.convertNote")}</span>
                    )}
                  </td>
                  <td
                    dir="ltr"
                    className="py-3.5 px-3 align-middle text-sm font-medium tabular-nums text-[var(--fg)]"
                  >
                    {sizeText
                      ? `${fmt.filesize_estimated ? `~${sizeText}` : sizeText}`
                      : t("formats.sizeUnavailable")}
                  </td>
                  <td className="py-3.5 ps-3 text-end align-middle">
                    <Button
                      type="button"
                      variant={fmt.recommended ? "primary" : "secondary"}
                      size="sm"
                      disabled={isStarting}
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectFormat(fmt.id);
                        onDownloadFormat(fmt.id);
                      }}
                    >
                      {startingThis ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden="true" />
                      ) : (
                        <Download className="h-3.5 w-3.5" aria-hidden="true" />
                      )}
                      <span>
                        {startingThis ? t("formats.starting") : t("formats.downloadRow")}
                      </span>
                    </Button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
