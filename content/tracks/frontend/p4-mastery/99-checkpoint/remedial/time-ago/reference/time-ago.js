const MINUTE = 60_000;
const UNITS = [
  ["day", 24 * 60 * MINUTE],
  ["hour", 60 * MINUTE],
  ["minute", MINUTE],
];

export function relative(ms, locale) {
  const format = new Intl.RelativeTimeFormat(locale, { numeric: "auto" });
  const [unit, size] = UNITS.find(([, size]) => Math.abs(ms) >= size) ?? ["second", Infinity];
  // "+ 0" turns -0 into 0: -0 is formatted as the past.
  return format.format(Math.trunc(ms / size) + 0, unit);
}

export class TimeAgo extends HTMLElement {
  static observedAttributes = ["datetime"];
  #timer;

  connectedCallback() {
    this.#show();
    this.#timer = setInterval(() => this.#show(), MINUTE);
  }

  disconnectedCallback() {
    clearInterval(this.#timer);
  }

  attributeChangedCallback() {
    if (this.isConnected) this.#show();
  }

  #show() {
    const then = Date.parse(this.getAttribute("datetime") ?? "");
    if (Number.isNaN(then)) return;
    if (!this.title) this.title = this.textContent;
    this.textContent = relative(then - Date.now(), document.documentElement.lang || undefined);
  }
}

customElements.define("time-ago", TimeAgo);
