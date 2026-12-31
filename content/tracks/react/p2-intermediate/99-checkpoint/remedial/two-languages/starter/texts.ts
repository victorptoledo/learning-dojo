export const TEXTS = {
  en: { hello: "Hello, {name}!", cart: "{count} items for {name}", bye: "Goodbye" },
  pt: { hello: "Olá, {name}!", cart: "{count} itens para {name}", bye: "Até logo" },
} as const;

export type Language = keyof typeof TEXTS;
export type TextKey = keyof (typeof TEXTS)["en"];
