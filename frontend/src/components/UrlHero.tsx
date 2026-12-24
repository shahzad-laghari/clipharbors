import { AlertCircle, CheckCircle2, ClipboardPaste, Loader2, X } from "lucide-react";
import { useState, type RefObject } from "react";
import { useTranslation } from "react-i18next";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { detectPlatform, PLATFORM_LABELS, type Platform } from "@/lib/platform";
import { cn } from "@/lib/utils";

interface UrlHeroProps {
  url: string;
  activePlatformHint: Platform | null;
  inputRef: RefObject<HTMLInputElement | null>;
  onUrlChange: (value: string) => void;
  onSelectPlatformHint: (platform: Platform) => void;
  onSubmit: (url: string) => void;
  isLoading: boolean;
}

const SUPPORTED: Platform[] = ["youtube", "tiktok", "instagram", "facebook"];

export function UrlHero({
  url,
  activePlatformHint,
  inputRef,
  onUrlChange,
  onSelectPlatformHint,
  onSubmit,
  isLoading,
}: UrlHeroProps) {
  const { t } = useTranslation();
  const [pasteError, setPasteError] = useState<string | null>(null);

  const detected = detectPlatform(url);
  const showUnsupported = url.trim().length > 10 && !detected;

  const placeholder = activePlatformHint
    ? t("hero.inputPlaceholderPlatform", { platform: PLATFORM_LABELS[activePlatformHint] })
    : t("hero.inputPlaceholder");

  const handlePaste = async () => {
    setPasteError(null);
    try {
      const text = await navigator.clipboard.readText();
      if (text) {
        onUrlChange(text.trim());
        inputRef.current?.focus();
      }
    } catch {
      setPasteError(t("hero.pasteError"));
      inputRef.current?.focus();
    }
  };

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = url.trim();
    if (!cleaned || isLoading) return;
    onSubmit(cleaned);
  };

  return (
    <section id="hero" className="relative w-full overflow-hidden bg-[#0F1A1F]">
      {/* Calm dusk harbor photo behind hero only (responsive WebP, dark overlay in both themes) */}
      <picture aria-hidden="true" className="pointer-events-none absolute inset-0 block h-full w-full">
        <source media="(max-width: 768px)" srcSet="/images/hero-harbor-960.webp" type="image/webp" />
        <img
          src="/images/hero-harbor-1600.webp"
          alt=""
          width={1600}
          height={984}
          fetchPriority="high"
          decoding="async"
          className="h-full w-full object-cover object-center"
        />
      </picture>
      <div aria-hidden="true" className="hero-overlay pointer-events-none absolute inset-0" />

      <div className="relative mx-auto w-full max-w-[1120px] px-4 py-14 sm:px-6 sm:py-20 lg:py-24">
        <div className="max-w-3xl text-start">
          <p className="text-xs font-medium tracking-wide text-[#E2ECEA]">
            {t("hero.eyebrow")}
          </p>

          <h1 className="font-display mt-4 text-[2.25rem] font-semibold leading-[1.08] tracking-[-0.025em] text-[#FFFFFF] sm:text-[3.25rem] lg:text-[3.75rem]">
            {t("hero.titleLine1")} {t("hero.titleAccent")}
          </h1>

          <p className="mt-4 max-w-[58ch] text-base leading-relaxed text-[#E6EEED] sm:text-[1.0625rem]">
            {t("hero.subtitle")}
          </p>
        </div>

        <form
          onSubmit={handleFormSubmit}
          className="input-bar mt-8 w-full max-w-4xl p-2"
          noValidate
        >
          <label htmlFor="video-url-input" className="sr-only">
            {t("hero.inputLabel")}
          </label>
          <div className="flex w-full min-w-0 flex-col gap-2 sm:flex-row sm:items-center">
            <div className="relative flex min-w-0 flex-1 items-center">
              <input
                ref={inputRef}
                id="video-url-input"
                type="url"
                dir="ltr"
                value={url}
                onChange={(e) => {
                  setPasteError(null);
                  onUrlChange(e.target.value);
                }}
                placeholder={placeholder}
                autoComplete="off"
                spellCheck={false}
                className="focus-ring h-12 w-full min-w-0 rounded-[8px] bg-transparent px-3.5 text-base text-[var(--fg)] placeholder:text-[var(--fg-muted)]"
              />
              {url && (
                <Button
                  type="button"
                  variant="ghost"
                  size="icon"
                  aria-label={t("hero.clear")}
                  onClick={() => {
                    setPasteError(null);
                    onUrlChange("");
                    inputRef.current?.focus();
                  }}
                  className="me-1 h-8 w-8 shrink-0"
                >
                  <X className="h-4 w-4" aria-hidden="true" />
                </Button>
              )}
            </div>

            <div className="grid grid-cols-2 gap-2 sm:flex sm:shrink-0 sm:items-center">
              <Button
                type="button"
                variant="secondary"
                size="lg"
                onClick={handlePaste}
                className="h-12 w-full px-4 sm:w-auto"
              >
                <ClipboardPaste className="h-4 w-4 shrink-0" aria-hidden="true" />
                <span>{t("hero.paste")}</span>
              </Button>

              <Button
                type="submit"
                variant="primary"
                size="lg"
                disabled={!url.trim() || isLoading}
                className="h-12 w-full px-6 sm:w-auto"
              >
                {isLoading && (
                  <Loader2 className="h-4 w-4 shrink-0 animate-spin" aria-hidden="true" />
                )}
                <span>{isLoading ? t("hero.fetching") : t("hero.fetch")}</span>
              </Button>
            </div>
          </div>
        </form>

        <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-2 text-xs">
          {detected ? (
            <Badge tone="success">
              <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
              <span>
                {t("hero.detected")}: {PLATFORM_LABELS[detected]}
              </span>
            </Badge>
          ) : showUnsupported ? (
            <Badge tone="warning">
              <AlertCircle className="h-3.5 w-3.5" aria-hidden="true" />
              <span>{t("hero.unsupportedHint")}</span>
            </Badge>
          ) : (
            <div className="flex flex-col items-start gap-1.5 text-[#D8E5E3] sm:flex-row sm:flex-wrap sm:items-center sm:gap-x-3">
              <span>{t("platforms.supported")}:</span>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
                {SUPPORTED.map((p) => (
                  <button
                    key={p}
                    type="button"
                    onClick={() => onSelectPlatformHint(p)}
                    className={cn(
                      "focus-ring rounded px-0.5 py-0.5 text-xs transition-colors duration-150 cursor-pointer",
                      activePlatformHint === p
                        ? "font-semibold text-[#FFA260] underline underline-offset-4"
                        : "font-medium text-[#FFFFFF] underline-offset-4 hover:text-[#FFA260] hover:underline",
                    )}
                  >
                    {PLATFORM_LABELS[p]}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {pasteError && (
          <p role="alert" className="mt-3 text-xs font-medium text-[#FCD34D]">
            {pasteError}
          </p>
        )}
      </div>
    </section>
  );
}
