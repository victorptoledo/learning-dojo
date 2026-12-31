# A Page in Two Languages

Practice for *Checkpoint 2*. A context saves you from passing the same prop through every component. Write four things in
`language.tsx`. The texts are in `texts.ts` (given).

| Name | Does |
| --- | --- |
| `LanguageProvider` | takes `initial` (`"en"` by default) and `children`, and keeps the current language in state |
| `useLanguage()` | returns `{ language, setLanguage, t }`. Outside a provider it throws `new Error("useLanguage must be used inside <LanguageProvider>")` |
| `t(key, values?)` | the text of `key` in the current language, with every `{name}` replaced by `values.name`: `t("hello", { name: "Ana" })` |
| `LanguageSwitch` | one button per language, `English` and `Português`. The current one has `aria-pressed="true"`, the other `"false"`. A click changes the language |

- The type of `key` is `TextKey`, so that a wrong key does not compile.
- A `{name}` without a value stays as it is.
- The value of the context is an object. Build it with `useMemo`, or every render of the provider's parent renders everybody
  who uses the context. One test counts.

Why throw without a provider? `createContext(null)` and a check in the hook give a message that says what to do. A silent
default would show English for ever, and nobody would know why.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
