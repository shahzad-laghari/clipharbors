import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";

interface InfoPageProps {
  onBackHome: () => void;
}

export function HowToUsePage({ onBackHome }: InfoPageProps) {
  const { t } = useTranslation();
  const steps = t("pages.howToUse.steps", { returnObjects: true }) as {
    title: string;
    body: string;
  }[];

  return (
    <article className="max-w-3xl space-y-8">
      <div className="border-b border-[var(--border)] pb-6">
        <h1 className="font-display text-3xl font-semibold tracking-tight text-[var(--fg)] sm:text-4xl">
          {t("pages.howToUse.title")}
        </h1>
      </div>
      <ol className="divide-y divide-[var(--border)] border-b border-[var(--border)]">
        {steps.map((step) => (
          <li key={step.title} className="py-6">
            <h2 className="font-display text-lg font-semibold text-[var(--fg)]">{step.title}</h2>
            <p className="mt-2 max-w-[60ch] text-sm leading-relaxed text-[var(--fg-muted)] sm:text-base">
              {step.body}
            </p>
          </li>
        ))}
      </ol>
      <Button type="button" variant="secondary" onClick={onBackHome}>
        {t("controls.backHome")}
      </Button>
    </article>
  );
}
