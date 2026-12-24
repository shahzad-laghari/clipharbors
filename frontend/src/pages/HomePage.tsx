import { useQuery } from "@tanstack/react-query";
import { AlertTriangle } from "lucide-react";
import { useCallback, useEffect, useState, type RefObject } from "react";
import { useTranslation } from "react-i18next";
import { ErrorBanner } from "@/components/ErrorBanner";
import { JobProgress } from "@/components/JobProgress";
import { LandingSections } from "@/components/LandingSections";
import { QualityGrid } from "@/components/QualityGrid";
import { RecentDownloads } from "@/components/RecentDownloads";
import { ResultSkeleton } from "@/components/ResultSkeleton";
import { UrlHero } from "@/components/UrlHero";
import { VideoPreview } from "@/components/VideoPreview";
import { useDownloadJob } from "@/hooks/useDownloadJob";
import { useRecentDownloads } from "@/hooks/useRecentDownloads";
import { useVideoInfo } from "@/hooks/useVideoInfo";
import { fetchHealth, type JobResponse } from "@/lib/api";
import type { Platform } from "@/lib/platform";

interface HomePageProps {
  activePlatformHint: Platform | null;
  inputRef: RefObject<HTMLInputElement | null>;
  onSelectPlatform: (platform: Platform) => void;
}

export function HomePage({
  activePlatformHint,
  inputRef,
  onSelectPlatform,
}: HomePageProps) {
  const { t } = useTranslation();
  const [url, setUrl] = useState("");
  const [selectedFormatId, setSelectedFormatId] = useState("");

  const recent = useRecentDownloads();
  const videoInfo = useVideoInfo();

  const handleJobReady = useCallback(
    (job: JobResponse) => {
      recent.add({
        id: job.id,
        title: job.title || job.url,
        platform: job.platform,
        url: job.url,
        formatLabel: job.format_label,
        fileSizeBytes: job.file_size_bytes,
        savedAt: new Date().toISOString(),
      });
    },
    [recent],
  );

  const downloadJob = useDownloadJob({ onReady: handleJobReady });

  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: fetchHealth,
    retry: 1,
    refetchOnWindowFocus: false,
  });

  useEffect(() => {
    if (videoInfo.data) {
      setSelectedFormatId(
        videoInfo.data.recommended_format_id || videoInfo.data.formats[0]?.id || "",
      );
    }
  }, [videoInfo.data]);

  const handleFetch = (targetUrl: string) => {
    downloadJob.reset();
    videoInfo.mutate(targetUrl);
  };

  const handleDownloadFormat = (formatId: string) => {
    if (!videoInfo.data) return;
    downloadJob.start(videoInfo.data.url, formatId);
  };

  const handleReuseUrl = (savedUrl: string) => {
    setUrl(savedUrl);
    handleFetch(savedUrl);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const health = healthQuery.data;
  const hasWorkspacePanel =
    healthQuery.isError ||
    Boolean(health && (!health.ffmpeg_available || !health.deno_available)) ||
    Boolean(videoInfo.error) ||
    Boolean(downloadJob.startError) ||
    videoInfo.isPending ||
    Boolean(videoInfo.data) ||
    Boolean(downloadJob.job) ||
    recent.items.length > 0;

  return (
    <div className="w-full">
      <UrlHero
        url={url}
        activePlatformHint={activePlatformHint}
        inputRef={inputRef}
        onUrlChange={setUrl}
        onSelectPlatformHint={onSelectPlatform}
        onSubmit={handleFetch}
        isLoading={videoInfo.isPending}
      />

      {hasWorkspacePanel && (
        <div className="mx-auto w-full max-w-[1120px] space-y-6 px-4 py-10 sm:px-6">
          {healthQuery.isError && (
            <div
              role="status"
              className="flex max-w-4xl items-start gap-2.5 rounded-[10px] border border-[var(--warning-border)] bg-[var(--warning-soft)] p-3.5 text-sm text-[var(--warning)]"
            >
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{t("health.backendOffline")}</span>
            </div>
          )}

          {health && !health.ffmpeg_available && (
            <div
              role="status"
              className="flex max-w-4xl items-start gap-2.5 rounded-[10px] border border-[var(--warning-border)] bg-[var(--warning-soft)] p-3.5 text-sm text-[var(--warning)]"
            >
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{t("health.ffmpegMissing")}</span>
            </div>
          )}

          {health && !health.deno_available && (
            <div
              role="status"
              className="flex max-w-4xl items-start gap-2.5 rounded-[10px] border border-[var(--warning-border)] bg-[var(--warning-soft)] p-3.5 text-sm text-[var(--warning)]"
            >
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{t("health.denoMissing")}</span>
            </div>
          )}

          {videoInfo.error && (
            <div className="max-w-4xl">
              <ErrorBanner code={videoInfo.error.code} message={videoInfo.error.message} />
            </div>
          )}

          {downloadJob.startError && (
            <div className="max-w-4xl">
              <ErrorBanner
                code={downloadJob.startError.code}
                message={downloadJob.startError.message}
              />
            </div>
          )}

          {videoInfo.isPending && (
            <div className="max-w-4xl">
              <ResultSkeleton />
            </div>
          )}

          {!videoInfo.isPending && videoInfo.data && (
            <section className="editorial-card animate-reveal max-w-4xl p-4 sm:p-6">
              <VideoPreview info={videoInfo.data} />
              <QualityGrid
                formats={videoInfo.data.formats}
                selectedFormatId={selectedFormatId}
                onSelectFormat={setSelectedFormatId}
                onDownloadFormat={handleDownloadFormat}
                isStarting={downloadJob.isStarting}
              />
            </section>
          )}

          {downloadJob.job && (
            <div className="max-w-4xl">
              <JobProgress
                job={downloadJob.job}
                isCancelling={downloadJob.isCancelling}
                canRetry={downloadJob.canRetry}
                onCancel={downloadJob.cancel}
                onRetry={downloadJob.retry}
              />
            </div>
          )}

          {recent.items.length > 0 && (
            <div className="max-w-4xl">
              <RecentDownloads
                items={recent.items}
                onReuseUrl={handleReuseUrl}
                onRemove={recent.remove}
                onClearAll={recent.clear}
              />
            </div>
          )}
        </div>
      )}

      <LandingSections onSelectPlatform={onSelectPlatform} />
    </div>
  );
}
