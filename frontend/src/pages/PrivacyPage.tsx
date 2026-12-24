import { useTranslation } from "react-i18next";
import { Button } from "@/components/ui/button";

interface InfoPageProps {
  onBackHome: () => void;
}

export function PrivacyPage({ onBackHome }: InfoPageProps) {
  const { t } = useTranslation();
  const paragraphs = t("pages.privacy.paragraphs", { returnObjects: true }) as string[];

  return (
    <article className="max-w-3xl space-y-6">
      <div className="border-b border-[var(--border)] pb-6">
        <h1 className="font-display text-3xl font-semibold tracking-tight text-[var(--fg)] sm:text-4xl">
          {t("pages.privacy.title")}
        </h1>
      </div>
      <div className="editorial-card space-y-4 p-6 sm:p-8">
        {paragraphs.map((p) => (
          <p key={p} className="max-w-[62ch] text-sm leading-relaxed text-[var(--fg-muted)] sm:text-base">
            {p}
          </p>
        ))}
      </div>
      <Button type="button" variant="secondary" onClick={onBackHome}>
        {t("controls.backHome")}
      </Button>
    </article>
  );
}
