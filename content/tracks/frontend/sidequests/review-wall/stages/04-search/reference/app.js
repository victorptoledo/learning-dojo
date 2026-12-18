const ROW = 120;
const OVERSCAN = 3;

const feed = document.querySelector("#reviews");
const status = document.querySelector("#reviews-status");
const sizer = document.createElement("div");
sizer.className = "sizer";
sizer.setAttribute("aria-hidden", "true");

const statsToggle = document.querySelector("#stats-toggle");
const statsPanel = document.querySelector("#stats");

const search = document.querySelector("#search");
const SEARCH_DELAY_MS = 200;

let reviews = [];
let shown = [];
let query = "";
let searchTimer = 0;
let scheduled = false;
let statsModule = null;
const searchText = new WeakMap();

function ratingElement(rating) {
  const p = document.createElement("p");
  p.className = "rating";
  const stars = document.createElement("span");
  stars.setAttribute("aria-hidden", "true");
  stars.textContent = "★".repeat(rating) + "☆".repeat(5 - rating);
  const words = document.createElement("span");
  words.className = "visually-hidden";
  words.textContent = ` ${rating} out of 5 stars`;
  p.append(stars, words);
  return p;
}

// The only way to turn a string into HTML on this page: CSP's require-trusted-types-for makes
// every HTML sink (innerHTML, DOMParser...) refuse plain strings. This policy feeds DOMParser,
// whose document is inert (its scripts never run); what is shown is rebuilt node by node.
const parsing = trustedTypes.createPolicy("reviews", { createHTML: (html) => html });

const KEEP = new Set(["p", "em", "strong", "br", "ul", "ol", "li", "a"]);
const DROP = new Set(["script", "style", "template", "iframe", "object", "embed", "noscript", "svg", "math", "title", "textarea", "select"]);
const LINK_REL = "nofollow ugc noopener noreferrer";

export function safeUrl(value) {
  try {
    const url = new URL(String(value ?? "").trim());
    return url.protocol === "https:" || url.protocol === "http:" ? url.href : null;
  } catch {
    return null;
  }
}

function copyAllowed(from, into) {
  for (const node of from.childNodes) {
    if (node.nodeType === Node.TEXT_NODE) {
      into.append(node.data);
      continue;
    }
    if (node.nodeType !== Node.ELEMENT_NODE) continue;
    const tag = node.localName;
    if (DROP.has(tag)) continue;
    if (!KEEP.has(tag)) {
      copyAllowed(node, into);
      continue;
    }
    if (tag === "a") {
      const href = safeUrl(node.getAttribute("href"));
      if (!href) {
        copyAllowed(node, into);
        continue;
      }
      const link = document.createElement("a");
      link.href = href;
      link.rel = LINK_REL;
      copyAllowed(node, link);
      into.append(link);
      continue;
    }
    const element = document.createElement(tag);
    copyAllowed(node, element);
    into.append(element);
  }
}

/** The allowed part of an HTML string, as a fragment built with the DOM API. */
export function sanitize(html) {
  const parsed = new DOMParser().parseFromString(parsing.createHTML(String(html)), "text/html");
  const fragment = document.createDocumentFragment();
  copyAllowed(parsed.body, fragment);
  return fragment;
}

function bodyElement(review) {
  const body = document.createElement("div");
  body.className = "body";
  if (typeof review.bodyHtml === "string") body.append(sanitize(review.bodyHtml));
  else body.textContent = review.body;
  return body;
}

function reviewElement(review, index, total) {
  const article = document.createElement("article");
  article.className = "review";
  article.style.top = `${index * ROW}px`;
  article.setAttribute("aria-posinset", String(index + 1));
  article.setAttribute("aria-setsize", String(total));
  const heading = document.createElement("h3");
  heading.id = `review-${review.id}`;
  heading.textContent = review.author;
  article.setAttribute("aria-labelledby", heading.id);
  article.append(heading, ratingElement(review.rating), bodyElement(review));
  return article;
}

function renderWindow() {
  scheduled = false;
  const first = Math.max(0, Math.floor(feed.scrollTop / ROW) - OVERSCAN);
  const last = Math.min(shown.length, Math.ceil((feed.scrollTop + feed.clientHeight) / ROW) + OVERSCAN);
  const rows = [];
  for (let i = first; i < last; i++) {
    rows.push(reviewElement(shown[i], i, shown.length));
  }
  feed.replaceChildren(sizer, ...rows);
}

/** Lower case, without accents: "José" and "jose" match. */
function fold(text) {
  return text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}

function textOf(review) {
  let text = searchText.get(review);
  if (text === undefined) {
    const body = typeof review.bodyHtml === "string" ? sanitize(review.bodyHtml).textContent : review.body ?? "";
    text = fold(`${review.author} ${body}`);
    searchText.set(review, text);
  }
  return text;
}

function summary() {
  if (query) {
    const n = shown.length;
    if (!n) return `No reviews match "${query}"`;
    return `${n} of ${reviews.length} ${n === 1 ? "reviews matches" : "reviews match"} "${query}"`;
  }
  if (!reviews.length) return "No reviews yet.";
  const average = reviews.reduce((sum, r) => sum + r.rating, 0) / reviews.length;
  const count = reviews.length === 1 ? "1 review" : `${reviews.length} reviews`;
  return `${count}, average ${average.toFixed(1)} out of 5`;
}

feed.addEventListener(
  "scroll",
  () => {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(renderWindow);
  },
  { passive: true },
);

function applySearch() {
  const wanted = fold(query);
  shown = wanted ? reviews.filter((review) => textOf(review).includes(wanted)) : reviews;
  status.textContent = summary();
  sizer.style.height = `${shown.length * ROW}px`;
  feed.scrollTop = 0;
  renderWindow();
  if (statsModule && !statsPanel.hidden) statsModule.renderStats(statsPanel, shown);
}

search.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    query = search.value.trim();
    applySearch();
  }, SEARCH_DELAY_MS);
});

async function load() {
  try {
    const response = await fetch("/api/reviews");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    reviews = await response.json();
    applySearch();
  } catch {
    reviews = [];
    applySearch();
    status.textContent = "Reviews are unavailable right now.";
  }
  feed.setAttribute("aria-busy", "false");
}

// stats.js is only downloaded the first time the panel opens: import() is a separate chunk.
async function showStats() {
  try {
    statsModule ??= await import("./stats.js");
    statsModule.renderStats(statsPanel, shown);
  } catch {
    statsPanel.textContent = "Statistics could not load.";
  }
}

statsToggle.addEventListener("click", async () => {
  const open = statsToggle.getAttribute("aria-expanded") !== "true";
  statsToggle.setAttribute("aria-expanded", String(open));
  statsToggle.textContent = open ? "Hide statistics" : "Show statistics";
  statsPanel.hidden = !open;
  if (open) await showStats();
});

load();
