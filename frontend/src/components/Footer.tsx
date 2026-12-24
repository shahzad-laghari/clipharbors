import { useTranslation } from "react-i18next";
import { PLATFORM_LABELS, type Platform } from "@/lib/platform";
import type { PageRoute } from "./Header";

interface FooterProps {
  onNavigate: (route: PageRoute) => void;
  onSelectPlatform: (platform: Platform) => void;
}

const PLATFORMS: Platform[] = ["youtube", "tiktok", "instagram", "facebook"];

export function Footer({ onNavigate, onSelectPlatform }: FooterProps) {
  const { t } = useTranslation();

  return (
    <footer className="border-t-[3px] border-[var(--footer-top-border)] bg-[var(--footer-bg)] text-[var(--footer-fg)]">
      <div className="mx-auto grid w-full max-w-[1120px] grid-cols-1 gap-10 px-4 py-12 sm:grid-cols-12 sm:px-6 sm:py-14">
        <div className="space-y-3 sm:col-span-5">
          <div className="flex items-center gap-2.5">
            <svg
              viewBox="0 0 32 32"
              fill="none"
              aria-hidden="true"
              className="h-7 w-7 shrink-0"
            >
              <path
                d="M5 24.5V16C5 9.925 9.925 5 16 5C22.075 5 27 9.925 27 16V24.5"
                stroke="#E8E2D8"
                strokeWidth="2.2"
                strokeLinecap="round"
              />
              <line
                x1="3"
                y1="24.5"
                x2="29"
                y2="24.5"
                stroke="#E8E2D8"
                strokeWidth="2"
                strokeLinecap="round"
              />
              <path
                d="M16 10.5V20"
                stroke="#F59E5B"
                strokeWidth="2.3"
                strokeLinecap="round"
              />
              <path
                d="M12 16.2L16 20.2L20 16.2"
                stroke="#F59E5B"
                strokeWidth="2.3"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <span className="font-display text-lg font-semibold tracking-tight text-[var(--footer-fg)]">
              {t("brand")}
            </span>
          </div>
          <p className="max-w-xs text-sm leading-relaxed text-[var(--footer-muted)]">
            {t("tagline")}. {t("footer.about")}
          </p>
        </div>

        <div className="sm:col-span-3 sm:col-start-7">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--footer-fg)]">
            {t("footer.platformsHeading")}
          </h3>
          <ul className="mt-4 space-y-2.5 text-sm text-[var(--footer-muted)]">
            {PLATFORMS.map((p) => (
              <li key={p}>
                <button
                  type="button"
                  onClick={() => onSelectPlatform(p)}
                  className="focus-ring rounded transition-colors hover:text-[var(--footer-fg)] cursor-pointer"
                >
                  {PLATFORM_LABELS[p]}
                </button>
              </li>
            ))}
          </ul>
        </div>

        <div className="sm:col-span-3">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--footer-fg)]">
            {t("footer.resourcesHeading")}
          </h3>
          <ul className="mt-4 space-y-2.5 text-sm text-[var(--footer-muted)]">
            {(["how-to-use", "faq", "terms", "privacy"] as PageRoute[]).map((route) => {
              const key = route === "how-to-use" ? "nav.howToUse" : `nav.${route}`;
              return (
                <li key={route}>
                  <button
                    type="button"
                    onClick={() => onNavigate(route)}
                    className="focus-ring rounded transition-colors hover:text-[var(--footer-fg)] cursor-pointer"
                  >
                    {t(key)}
                  </button>
                </li>
              );
            })}
          </ul>
        </div>
      </div>

      <div className="border-t border-[var(--footer-border)] px-4 py-5 text-xs text-[var(--footer-muted)] sm:px-6">
        <div className="mx-auto flex w-full max-w-[1120px] flex-col justify-between gap-2 sm:flex-row sm:items-center">
          <p>{t("footer.disclaimer")}</p>
          <span dir="ltr" className="tabular-nums">
            127.0.0.1
          </span>
        </div>
      </div>
    </footer>
  );
}
