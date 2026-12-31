import type { ReactNode } from "react";
import type { Language, TextKey } from "./texts.ts";

export type LanguageValue = {
  language: Language;
  setLanguage: (language: Language) => void;
  t: (key: TextKey, values?: Record<string, string | number>) => string;
};

export function LanguageProvider(_props: { initial?: Language; children: ReactNode }): ReactNode {
  throw new Error("todo: write LanguageProvider");
}

export function useLanguage(): LanguageValue {
  throw new Error("todo: write useLanguage");
}

export function LanguageSwitch(): ReactNode {
  throw new Error("todo: write LanguageSwitch");
}
