import { createContext, useContext, useMemo, useState, type ReactNode } from "react";
import { TEXTS, type Language, type TextKey } from "./texts.ts";

export type LanguageValue = {
  language: Language;
  setLanguage: (language: Language) => void;
  t: (key: TextKey, values?: Record<string, string | number>) => string;
};

const LanguageContext = createContext<LanguageValue | null>(null);

export function LanguageProvider({ initial = "en", children }: { initial?: Language; children: ReactNode }): ReactNode {
  const [language, setLanguage] = useState<Language>(initial);
  const value = useMemo<LanguageValue>(
    () => ({
      language,
      setLanguage,
      t: (key, values = {}) =>
        TEXTS[language][key].replace(/\{(\w+)\}/g, (hole, name: string) => String(values[name] ?? hole)),
    }),
    [language],
  );
  return <LanguageContext value={value}>{children}</LanguageContext>;
}

export function useLanguage(): LanguageValue {
  const value = useContext(LanguageContext);
  if (!value) throw new Error("useLanguage must be used inside <LanguageProvider>");
  return value;
}

const NAMES: Record<Language, string> = { en: "English", pt: "Português" };

export function LanguageSwitch(): ReactNode {
  const { language, setLanguage } = useLanguage();
  return (Object.keys(NAMES) as Language[]).map((code) => (
    <button key={code} type="button" aria-pressed={code === language} onClick={() => setLanguage(code)}>
      {NAMES[code]}
    </button>
  ));
}
