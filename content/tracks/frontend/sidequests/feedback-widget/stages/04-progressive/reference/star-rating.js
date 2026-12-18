// Theming: custom properties cross the shadow boundary, parts let the page style the stars,
// and custom states (:state(rated)) expose what the element knows to the page's CSS.
const sheet = new CSSStyleSheet();
sheet.replaceSync(`
  :host {
    display: inline-block;
    --_color: var(--star-color, #b35c00);
    --_empty: var(--star-empty-color, #767676);
    --_size: var(--star-size, 1.5rem);
  }
  :host([hidden]) { display: none; }
  [role="radiogroup"] { display: inline-flex; gap: 0.125rem; }
  [role="radio"] {
    font-size: var(--_size);
    line-height: 1;
    color: var(--_empty);
    cursor: pointer;
    border-radius: 0.25rem;
  }
  [role="radio"][part~="filled"] { color: var(--_color); }
  [role="radio"]:focus-visible { outline: 2px solid var(--_color); outline-offset: 2px; }
  :host(:state(disabled)) [role="radio"] { cursor: not-allowed; opacity: 0.5; }
  @media (forced-colors: active) {
    [role="radio"][part~="filled"] { color: Highlight; }
  }
`);

export class StarRating extends HTMLElement {
  static formAssociated = true;
  static observedAttributes = ["value", "max", "label", "required"];

  #internals = this.attachInternals();
  #default = 0;
  #disabled = false;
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
      // Progressive enhancement: without JavaScript the <select> inside is the control. Once
      // upgraded, the shadow root (no <slot>) hides it, and disabling it keeps it out of the
      // form data, so the value is sent once.
      const fallback = this.querySelector("select");
      if (fallback) {
        fallback.disabled = true;
        if (!this.hasAttribute("value") && fallback.value) this.value = Number(fallback.value);
      }
      this.#default = this.value;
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

  get name() {
    return this.getAttribute("name");
  }

  get required() {
    return this.hasAttribute("required");
  }

  set required(on) {
    this.toggleAttribute("required", Boolean(on));
  }

  get form() {
    return this.#internals.form;
  }

  get validity() {
    return this.#internals.validity;
  }

  get validationMessage() {
    return this.#internals.validationMessage;
  }

  get willValidate() {
    return this.#internals.willValidate;
  }

  checkValidity() {
    return this.#internals.checkValidity();
  }

  reportValidity() {
    return this.#internals.reportValidity();
  }

  formResetCallback() {
    this.value = this.#default;
  }

  formDisabledCallback(disabled) {
    this.#disabled = disabled;
    this.#render();
  }

  formStateRestoreCallback(state) {
    this.value = Number(state) || 0;
  }

  #choose(n) {
    if (this.#disabled) return;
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
    const disabled = this.#disabled;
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
      star.setAttribute("part", n <= value ? "star filled" : "star");
      if (disabled) star.setAttribute("aria-disabled", "true");
      else star.removeAttribute("aria-disabled");
    }
    this.#internals.setFormValue(value ? String(value) : null);
    if (this.required && !value) {
      this.#internals.setValidity({ valueMissing: true }, "Choose a rating.", this.#group.firstElementChild);
    } else {
      this.#internals.setValidity({});
    }
    this.#toggleState("rated", value > 0);
    this.#toggleState("disabled", disabled);
  }

  #toggleState(name, on) {
    if (on) this.#internals.states.add(name);
    else this.#internals.states.delete(name);
  }
}

customElements.define("star-rating", StarRating);
