import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import en from "./en.json";
import ur from "./ur.json";

const LANG_KEY = "clipharbor.lang";

function getInitialLanguage(): "en" | "ur" {
  try {
    const saved = window.localStorage.getItem(LANG_KEY);
    if (saved === "ur" || saved === "en") return saved;
  } catch {
    // Ignore storage errors
  }
  return "en";
}

export function applyDocumentDirection(lang: string): void {
  const isRtl = lang === "ur";
  document.documentElement.lang = lang;
  document.documentElement.dir = isRtl ? "rtl" : "ltr";
  try {
    window.localStorage.setItem(LANG_KEY, lang);
  } catch {
    // Ignore
  }
}

const initialLang = getInitialLanguage();

void i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    ur: { translation: ur },
  },
  lng: initialLang,
  fallbackLng: "en",
  interpolation: { escapeValue: false },
});

if (typeof document !== "undefined") {
  applyDocumentDirection(initialLang);
}

i18n.on("languageChanged", (lang) => {
  if (typeof document !== "undefined") {
    applyDocumentDirection(lang);
  }
});

export default i18n;
