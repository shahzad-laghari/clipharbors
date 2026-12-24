import { Languages, Menu, Moon, Sun, X } from "lucide-react";
import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";
import { PLATFORM_LABELS, type Platform } from "@/lib/platform";
import { cn } from "@/lib/utils";
import { BrandMark } from "./BrandMark";

export type PageRoute = "home" | "how-to-use" | "faq" | "terms" | "privacy";

interface HeaderProps {
  route: PageRoute;
  onNavigate: (route: PageRoute) => void;
  onSelectPlatform: (platform: Platform) => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
  onToggleLanguage: () => void;
}

const PLATFORMS: Platform[] = ["youtube", "tiktok", "instagram", "facebook"];
const ROUTES: { id: PageRoute; labelKey: string }[] = [
  { id: "home", labelKey: "nav.home" },
  { id: "how-to-use", labelKey: "nav.howToUse" },
  { id: "faq", labelKey: "nav.faq" },
  { id: "terms", labelKey: "nav.terms" },
  { id: "privacy", labelKey: "nav.privacy" },
];

export function Header({
  route,
  onNavigate,
  onSelectPlatform,
  theme,
  onToggleTheme,
  onToggleLanguage,
}: HeaderProps) {
  const { t } = useTranslation();
  const [menuOpen, setMenuOpen] = useState(false);

  const go = (target: PageRoute) => {
    setMenuOpen(false);
    onNavigate(target);
  };

  const pickPlatform = (p: Platform) => {
    setMenuOpen(false);
    onSelectPlatform(p);
  };

  return (
    <header className="sticky top-0 z-40 border-b border-[var(--border)] bg-[var(--surface)]">
      <div className="mx-auto flex h-16 w-full max-w-[1120px] items-center justify-between gap-4 px-4 sm:px-6">
        <button
          type="button"
          onClick={() => go("home")}
          className="focus-ring flex min-w-0 shrink-0 items-center gap-2.5 rounded-[8px] py-1 text-start cursor-pointer"
        >
          <BrandMark className="h-7 w-7" />
          <span className="font-display text-lg font-semibold tracking-tight text-[var(--fg)]">
            {t("brand")}
          </span>
        </button>

        <nav aria-label="Primary" className="hidden h-full items-center gap-1 md:flex">
          {ROUTES.slice(0, 3).map((item) => {
            const active = route === item.id;
            return (
              <button
                key={item.id}
                type="button"
                aria-current={active ? "page" : undefined}
                onClick={() => go(item.id)}
                className={cn(
                  "focus-ring relative inline-flex h-full items-center rounded-[4px] px-3 text-sm transition-colors duration-150 cursor-pointer",
                  active
                    ? "font-semibold text-[var(--fg)]"
                    : "font-medium text-[var(--fg-muted)] hover:text-[var(--fg)]",
                )}
              >
                {t(item.labelKey)}
                {active && (
                  <span
                    aria-hidden="true"
                    className="absolute inset-x-3 bottom-0 h-[2px] bg-[var(--primary)]"
                  />
                )}
              </button>
            );
          })}
          <span className="mx-2 h-4 w-px bg-[var(--border)]" aria-hidden="true" />
          {ROUTES.slice(3).map((item) => {
            const active = route === item.id;
            return (
              <button
                key={item.id}
                type="button"
                aria-current={active ? "page" : undefined}
                onClick={() => go(item.id)}
                className={cn(
                  "focus-ring relative inline-flex h-full items-center rounded-[4px] px-2.5 text-xs transition-colors duration-150 cursor-pointer",
                  active
                    ? "font-semibold text-[var(--fg)]"
                    : "font-medium text-[var(--fg-muted)] hover:text-[var(--fg)]",
                )}
              >
                {t(item.labelKey)}
                {active && (
                  <span
                    aria-hidden="true"
                    className="absolute inset-x-2.5 bottom-0 h-[2px] bg-[var(--primary)]"
                  />
                )}
              </button>
            );
          })}
        </nav>

        <div className="flex shrink-0 items-center gap-2">
          <Button
            type="button"
            variant="secondary"
            size="sm"
            onClick={onToggleLanguage}
            aria-label={t("controls.language")}
            className="h-9 px-3 text-xs font-medium"
          >
            <Languages className="h-3.5 w-3.5" aria-hidden="true" />
            <span>{t("controls.language")}</span>
          </Button>
          <Button
            type="button"
            variant="secondary"
            size="icon"
            onClick={onToggleTheme}
            aria-label={theme === "dark" ? t("controls.lightMode") : t("controls.darkMode")}
            className="h-9 w-9"
          >
            {theme === "dark" ? (
              <Sun className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Moon className="h-4 w-4" aria-hidden="true" />
            )}
          </Button>
          <Button
            type="button"
            variant="secondary"
            size="icon"
            onClick={() => setMenuOpen((prev) => !prev)}
            aria-expanded={menuOpen}
            aria-controls="mobile-menu"
            aria-label={t("controls.menu")}
            className="h-9 w-9 md:hidden"
          >
            {menuOpen ? (
              <X className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Menu className="h-4 w-4" aria-hidden="true" />
            )}
          </Button>
        </div>
      </div>

      {menuOpen && (
        <div
          id="mobile-menu"
          className="border-t border-[var(--border)] bg-[var(--surface)] px-4 py-4 md:hidden"
        >
          <nav aria-label="Mobile navigation" className="flex flex-col gap-1">
            {ROUTES.map((item) => {
              const active = route === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-current={active ? "page" : undefined}
                  onClick={() => go(item.id)}
                  className={cn(
                    "focus-ring rounded-[8px] px-3 py-2.5 text-start text-sm transition-colors cursor-pointer",
                    active
                      ? "bg-[var(--primary-soft)] font-semibold text-[var(--primary)]"
                      : "font-medium text-[var(--fg)] hover:bg-[var(--surface-subtle)]",
                  )}
                >
                  {t(item.labelKey)}
                </button>
              );
            })}
          </nav>

          <div className="mt-4 border-t border-[var(--border)] pt-4">
            <p className="mb-2 px-3 text-[11px] font-semibold uppercase tracking-wider text-[var(--fg-muted)]">
              {t("platforms.supported")}
            </p>
            <div className="grid grid-cols-2 gap-1.5">
              {PLATFORMS.map((p) => (
                <button
                  key={p}
                  type="button"
                  onClick={() => pickPlatform(p)}
                  className="focus-ring rounded-[8px] border border-[var(--border)] bg-[var(--bg)] px-3 py-2 text-start text-xs font-medium text-[var(--fg)] hover:bg-[var(--surface-subtle)] cursor-pointer"
                >
                  {PLATFORM_LABELS[p]}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
