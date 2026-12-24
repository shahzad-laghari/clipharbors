import { ChevronDown } from "lucide-react";
import { useTranslation } from "react-i18next";
import { PLATFORM_LABELS, type Platform } from "@/lib/platform";

interface LandingSectionsProps {
  onSelectPlatform: (platform: Platform) => void;
}

const PLATFORMS: Platform[] = ["youtube", "tiktok", "instagram", "facebook"];

export function LandingSections({ onSelectPlatform }: LandingSectionsProps) {
  const { t } = useTranslation();
  const steps = t("stepsSection.items", { returnObjects: true }) as {
    step: string;
    title: string;
    body: string;
  }[];
  const features = t("featuresSection.items", { returnObjects: true }) as {
    title: string;
    body: string;
  }[];
  const faqs = t("pages.faq.items", { returnObjects: true }) as {
    q: string;
    a: string;
  }[];

  return (
    <div className="w-full">
      {/* 1. Steps — Alternate section band */}
      <section
        id="how-it-works"
        className="w-full scroll-mt-16 border-b border-[var(--border)] bg-[var(--bg-alt)] py-14 sm:py-18"
      >
        <div className="mx-auto w-full max-w-[1120px] px-4 sm:px-6">
          <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
            <h2 className="font-display text-2xl font-semibold tracking-tight text-[var(--fg)] sm:text-3xl">
              {t("stepsSection.title")}
            </h2>
            <p className="text-sm text-[var(--fg-muted)]">{t("stepsSection.subtitle")}</p>
          </div>

          <ol className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-3 md:gap-5">
            {steps.map((item) => (
              <li key={item.step} className="editorial-card editorial-card-hover p-6">
                <span className="font-display text-3xl font-semibold tabular-nums text-[var(--primary)]">
                  {item.step}
                </span>
                <h3 className="mt-3 text-base font-semibold text-[var(--fg)]">{item.title}</h3>
                <p className="mt-2 max-w-[36ch] text-sm leading-relaxed text-[var(--fg-muted)]">
                  {item.body}
                </p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* 2. Platforms — Page background band with distinct cards */}
      <section
        id="platforms"
        className="w-full scroll-mt-16 border-b border-[var(--border)] bg-[var(--bg)] py-14 sm:py-18"
      >
        <div className="mx-auto grid w-full max-w-[1120px] grid-cols-1 gap-8 px-4 sm:px-6 lg:grid-cols-12">
          <div className="lg:col-span-4">
            <h2 className="font-display text-2xl font-semibold tracking-tight text-[var(--fg)] sm:text-3xl">
              {t("platforms.sectionTitle")}
            </h2>
            <p className="mt-3 max-w-[34ch] text-sm leading-relaxed text-[var(--fg-muted)]">
              {t("platforms.sectionSubtitle")}
            </p>
          </div>

          <ul className="space-y-3 lg:col-span-8">
            {PLATFORMS.map((p) => (
              <li key={p}>
                <button
                  type="button"
                  onClick={() => onSelectPlatform(p)}
                  className="editorial-card editorial-card-hover focus-ring flex w-full flex-col gap-1 px-5 py-4 text-start sm:flex-row sm:items-baseline sm:justify-between sm:gap-6 cursor-pointer"
                >
                  <span className="font-display text-lg font-semibold text-[var(--fg)] sm:w-36 sm:shrink-0">
                    {PLATFORM_LABELS[p]}
                  </span>
                  <span className="flex-1 text-sm text-[var(--fg-muted)]">
                    {t(`platforms.items.${p}.desc`)}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* 3. Features — Alternate section band with varied card grid */}
      <section
        id="features"
        className="w-full scroll-mt-16 border-b border-[var(--border)] bg-[var(--bg-alt)] py-14 sm:py-18"
      >
        <div className="mx-auto w-full max-w-[1120px] px-4 sm:px-6">
          <h2 className="font-display text-2xl font-semibold tracking-tight text-[var(--fg)] sm:text-3xl">
            {t("featuresSection.title")}
          </h2>

          <div className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-12">
            {features[0] && (
              <div className="editorial-card editorial-card-hover flex flex-col justify-between p-6 md:col-span-7 md:p-8">
                <span className="text-xs font-semibold uppercase tracking-wider text-[var(--primary)]">
                  01
                </span>
                <div className="mt-6">
                  <h3 className="font-display text-xl font-semibold text-[var(--fg)] sm:text-2xl">
                    {features[0].title}
                  </h3>
                  <p className="mt-2 max-w-[46ch] text-sm leading-relaxed text-[var(--fg-muted)] sm:text-base">
                    {features[0].body}
                  </p>
                </div>
              </div>
            )}

            {features[1] && (
              <div className="editorial-card editorial-card-hover p-6 md:col-span-5 md:p-8">
                <span className="text-xs font-semibold uppercase tracking-wider text-[var(--fg-muted)]">
                  02
                </span>
                <h3 className="font-display mt-6 text-xl font-semibold text-[var(--fg)]">
                  {features[1].title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-[var(--fg-muted)]">
                  {features[1].body}
                </p>
              </div>
            )}

            {features.slice(2, 5).map((feat, idx) => (
              <div key={feat.title} className="editorial-card editorial-card-hover p-6 md:col-span-4">
                <h3 className="text-base font-semibold text-[var(--fg)]">{feat.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-[var(--fg-muted)]">{feat.body}</p>
                <span className="sr-only">Feature {idx + 3}</span>
              </div>
            ))}

            {features[5] && (
              <div className="editorial-card editorial-card-hover flex flex-col justify-between gap-2 px-6 py-5 sm:flex-row sm:items-center md:col-span-12">
                <h3 className="font-display text-lg font-semibold text-[var(--fg)]">
                  {features[5].title}
                </h3>
                <p className="text-sm text-[var(--fg-muted)]">{features[5].body}</p>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* 4. FAQ — Page background band with distinct cards */}
      <section
        id="faq"
        className="w-full scroll-mt-16 bg-[var(--bg)] py-14 sm:py-18"
      >
        <div className="mx-auto grid w-full max-w-[1120px] grid-cols-1 gap-8 px-4 sm:px-6 lg:grid-cols-12">
          <div className="lg:col-span-4">
            <h2 className="font-display text-2xl font-semibold tracking-tight text-[var(--fg)] sm:text-3xl">
              {t("pages.faq.title")}
            </h2>
          </div>

          <div className="space-y-3 lg:col-span-8">
            {faqs.map((item) => (
              <details
                key={item.q}
                className="editorial-card editorial-card-hover group px-5 py-4"
              >
                <summary className="focus-ring flex cursor-pointer list-none items-center justify-between gap-4 rounded-[4px] text-base font-semibold text-[var(--fg)]">
                  <span>{item.q}</span>
                  <ChevronDown
                    className="h-4 w-4 shrink-0 text-[var(--fg-muted)] transition-transform duration-150 group-open:rotate-180"
                    aria-hidden="true"
                  />
                </summary>
                <p className="mt-2.5 max-w-[60ch] pb-1 text-sm leading-relaxed text-[var(--fg-muted)]">
                  {item.a}
                </p>
              </details>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
