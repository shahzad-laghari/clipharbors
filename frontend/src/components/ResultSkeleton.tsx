import { useTranslation } from "react-i18next";

export function ResultSkeleton() {
  const { t } = useTranslation();

  return (
    <div
      role="status"
      aria-label={t("preview.loading")}
      className="editorial-card animate-reveal p-4 sm:p-6"
    >
      <div className="flex flex-col gap-5 md:flex-row">
        <div className="skeleton-block aspect-video w-full shrink-0 rounded-[8px] md:w-64" />
        <div className="flex min-w-0 flex-1 flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="skeleton-block h-5 w-20 rounded-[6px]" />
            <div className="skeleton-block h-6 w-4/5 rounded-[6px]" />
            <div className="skeleton-block h-5 w-1/2 rounded-[6px]" />
          </div>
          <div className="flex gap-4">
            <div className="skeleton-block h-4 w-28 rounded-[4px]" />
            <div className="skeleton-block h-4 w-16 rounded-[4px]" />
          </div>
        </div>
      </div>

      <div className="mt-6 space-y-3 border-t border-[var(--border)] pt-5">
        <div className="flex gap-4 border-b border-[var(--border)] pb-2">
          <div className="skeleton-block h-5 w-16 rounded-[4px]" />
          <div className="skeleton-block h-5 w-16 rounded-[4px]" />
        </div>
        {[1, 2, 3].map((row) => (
          <div key={row} className="skeleton-block h-12 w-full rounded-[8px]" />
        ))}
      </div>
      <span className="sr-only">{t("preview.loading")}</span>
    </div>
  );
}
