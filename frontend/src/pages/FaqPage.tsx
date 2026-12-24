import { ChevronDown } from "lucide-react";
import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";

interface InfoPageProps {
  onBackHome: () => void;
}

export function FaqPage({ onBackHome }: InfoPageProps) {
  const { t } = useTranslation();
  const items = t("pages.faq.items", { returnObjects: true }) as {
    q: string;
    a: string;
  }[];

  return (
    <article className="max-w-3xl space-y-8">
      <div className="border-b border-[var(--border)] pb-6">
        <h1 className="font-display text-3xl font-semibold tracking-tight text-[var(--fg)] sm:text-4xl">
          {t("pages.faq.title")}
        </h1>
      </div>
      <div className="divide-y divide-[var(--border)] border-b border-[var(--border)]">
        {items.map((item) => (
          <details key={item.q} className="group py-5" open>
            <summary className="focus-ring flex cursor-pointer list-none items-center justify-between gap-4 rounded-[4px] text-base font-semibold text-[var(--fg)]">
              <span>{item.q}</span>
              <ChevronDown
                className="h-4 w-4 shrink-0 text-[var(--fg-muted)] transition-transform duration-150 group-open:rotate-180"
                aria-hidden="true"
              />
            </summary>
            <p className="mt-2.5 max-w-[60ch] text-sm leading-relaxed text-[var(--fg-muted)] sm:text-base">
              {item.a}
            </p>
          </details>
        ))}
      </div>
      <Button type="button" variant="secondary" onClick={onBackHome}>
        {t("controls.backHome")}
      </Button>
    </article>
  );
}
