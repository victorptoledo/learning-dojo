const sheet = new CSSStyleSheet();
sheet.replaceSync(`
  :host { display: inline-block; }
  :host([hidden]) { display: none; }
  [role="radiogroup"] { display: inline-flex; gap: 0.125rem; }
  [role="radio"] { font-size: 1.5rem; line-height: 1; color: #767676; cursor: pointer; }
  [role="radio"].filled { color: #b35c00; }
`);

export class StarRating extends HTMLElement {
  static observedAttributes = ["value", "max", "label"];

  #group;
  #connected = false;

  constructor() {
    super();
    const root = this.attachShadow({ mode: "open" });
    root.adoptedStyleSheets = [sheet];
    this.#group = document.createElement("div");
    this.#group.setAttribute("role", "radiogroup");
    root.append(this.#group);
    this.#group.addEventListener("click", (event) => {
      const star = event.target.closest('[role="radio"]');
      if (star) this.#choose(Number(star.dataset.value));
    });
    this.#group.addEventListener("keydown", (event) => this.#onKey(event));
  }

  connectedCallback() {
    if (!this.#connected) {
      this.#connected = true;
    }
    this.#render();
  }

  attributeChangedCallback() {
    this.#render();
  }

  get max() {
    const n = Number.parseInt(this.getAttribute("max") ?? "5", 10);
    return Number.isFinite(n) ? Math.min(10, Math.max(1, n)) : 5;
  }

  set max(n) {
    this.setAttribute("max", String(n));
  }

  get value() {
    const n = Number.parseInt(this.getAttribute("value") ?? "0", 10);
    return Number.isFinite(n) ? Math.min(this.max, Math.max(0, n)) : 0;
  }

  set value(n) {
    const number = Math.trunc(Number(n));
    this.setAttribute("value", String(Number.isFinite(number) ? Math.min(this.max, Math.max(0, number)) : 0));
  }

  #choose(n) {
    if (n !== this.value) {
      this.value = n;
      this.dispatchEvent(new Event("change", { bubbles: true, composed: true }));
    }
    this.#group.querySelector('[tabindex="0"]')?.focus();
  }

  #onKey(event) {
    const current = this.value;
    const next = {
      ArrowRight: Math.min(this.max, current + 1),
      ArrowUp: Math.min(this.max, current + 1),
      ArrowLeft: Math.max(1, current - 1),
      ArrowDown: Math.max(1, current - 1),
      Home: 1,
      End: this.max,
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    this.#choose(next);
  }

  #render() {
    const max = this.max;
    const value = this.value;
    const disabled = false;
    this.#group.setAttribute("aria-label", this.getAttribute("label") ?? "Rating");
    while (this.#group.children.length > max) this.#group.lastElementChild.remove();
    while (this.#group.children.length < max) {
      const star = document.createElement("span");
      const n = this.#group.children.length + 1;
      star.setAttribute("role", "radio");
      star.dataset.value = String(n);
      star.setAttribute("aria-label", n === 1 ? "1 star" : `${n} stars`);
      star.textContent = "★";
      this.#group.append(star);
    }
    for (const star of this.#group.children) {
      const n = Number(star.dataset.value);
      star.setAttribute("aria-checked", String(n === value));
      star.tabIndex = !disabled && n === (value || 1) ? 0 : -1;
      star.classList.toggle("filled", n <= value);
    }
  }
}

customElements.define("star-rating", StarRating);
