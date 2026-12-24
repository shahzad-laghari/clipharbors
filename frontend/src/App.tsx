import { lazy, Suspense, useCallback, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { Footer } from "@/components/Footer";
import { Header, type PageRoute } from "@/components/Header";
import { useTheme } from "@/hooks/useTheme";
import type { Platform } from "@/lib/platform";
import { HomePage } from "@/pages/HomePage";

const HowToUsePage = lazy(() =>
  import("@/pages/HowToUsePage").then((m) => ({ default: m.HowToUsePage })),
);
const FaqPage = lazy(() =>
  import("@/pages/FaqPage").then((m) => ({ default: m.FaqPage })),
);
const TermsPage = lazy(() =>
  import("@/pages/TermsPage").then((m) => ({ default: m.TermsPage })),
);
const PrivacyPage = lazy(() =>
  import("@/pages/PrivacyPage").then((m) => ({ default: m.PrivacyPage })),
);

export function App() {
  const { i18n } = useTranslation();
  const { theme, toggleTheme } = useTheme();
  const [route, setRoute] = useState<PageRoute>("home");
  const [activePlatformHint, setActivePlatformHint] = useState<Platform | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const toggleLanguage = () => {
    void i18n.changeLanguage(i18n.language === "ur" ? "en" : "ur");
  };

  const handleSelectPlatform = useCallback((platform: Platform) => {
    setActivePlatformHint(platform);
    setRoute("home");
    window.setTimeout(() => {
      window.scrollTo({ top: 0, behavior: "smooth" });
      inputRef.current?.focus();
    }, 30);
  }, []);

  return (
    <div className="flex min-h-screen w-full flex-col bg-[var(--bg)] text-[var(--fg)]">
      <Header
        route={route}
        onNavigate={setRoute}
        onSelectPlatform={handleSelectPlatform}
        theme={theme}
        onToggleTheme={toggleTheme}
        onToggleLanguage={toggleLanguage}
      />

      <main className="w-full flex-1">
        {route === "home" && (
          <HomePage
            activePlatformHint={activePlatformHint}
            inputRef={inputRef}
            onSelectPlatform={handleSelectPlatform}
          />
        )}
        {route !== "home" && (
          <div className="mx-auto w-full max-w-[1120px] px-4 py-10 sm:px-6 sm:py-14">
            <Suspense
              fallback={
                <div className="max-w-3xl space-y-4 py-6">
                  <div className="skeleton-block h-9 w-56 rounded-[8px]" />
                  <div className="skeleton-block h-32 w-full rounded-[10px]" />
                </div>
              }
            >
              {route === "how-to-use" && <HowToUsePage onBackHome={() => setRoute("home")} />}
              {route === "faq" && <FaqPage onBackHome={() => setRoute("home")} />}
              {route === "terms" && <TermsPage onBackHome={() => setRoute("home")} />}
              {route === "privacy" && <PrivacyPage onBackHome={() => setRoute("home")} />}
            </Suspense>
          </div>
        )}
      </main>

      <Footer onNavigate={setRoute} onSelectPlatform={handleSelectPlatform} />
    </div>
  );
}

export default App;
