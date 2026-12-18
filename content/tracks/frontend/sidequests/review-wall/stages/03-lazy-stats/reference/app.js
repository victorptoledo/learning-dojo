const ROW = 120;
const OVERSCAN = 3;

const feed = document.querySelector("#reviews");
const status = document.querySelector("#reviews-status");
const sizer = document.createElement("div");
sizer.className = "sizer";
sizer.setAttribute("aria-hidden", "true");

const statsToggle = document.querySelector("#stats-toggle");
const statsPanel = document.querySelector("#stats");

let reviews = [];
let scheduled = false;
let statsModule = null;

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

function bodyElement(review) {
  const body = document.createElement("div");
  body.className = "body";
  body.textContent = review.body;
  return body;
}

// Votes: the state lives in the review objects, not in the DOM, so it survives the rows that
// virtualization throws away and builds again.
const pending = new Set();

/** The double-submit token: the server sets the csrf cookie, the page echoes it in a header. */
function csrfToken() {
  const match = document.cookie.match(/(?:^|;\s*)csrf=([^;]*)/);
  return match ? decodeURIComponent(match[1]) : "";
}

function paintHelpful(button, review) {
  button.setAttribute("aria-pressed", String(Boolean(review.voted)));
  button.textContent = `Helpful (${review.helpful ?? 0})`;
}

function helpfulButton(review) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "helpful";
  button.dataset.id = String(review.id);
  paintHelpful(button, review);
  return button;
}

function repaint(review) {
  for (const button of feed.querySelectorAll(`button.helpful[data-id="${review.id}"]`)) paintHelpful(button, review);
}

async function vote(review) {
  if (pending.has(review.id)) return;
  pending.add(review.id);
  const before = { voted: Boolean(review.voted), helpful: review.helpful ?? 0 };
  review.voted = !before.voted;
  review.helpful = before.helpful + (review.voted ? 1 : -1);
  repaint(review);
  try {
    const response = await fetch("/api/reviews/helpful", {
      method: "POST",
      headers: { "content-type": "application/json", "x-csrf-token": csrfToken() },
      body: JSON.stringify({ id: review.id, helpful: review.voted }),
    });
    if (!response.ok) throw new Error(response.status === 403 ? "session" : "failed");
    review.helpful = (await response.json()).helpful;
  } catch (error) {
    review.voted = before.voted;
    review.helpful = before.helpful;
    status.textContent =
      error.message === "session" ? "Your session has expired. Reload the page to vote." : "Your vote could not be saved. Try again.";
  } finally {
    pending.delete(review.id);
    repaint(review);
  }
}

feed.addEventListener("click", (event) => {
  const button = event.target.closest("button.helpful");
  if (!button) return;
  const review = reviews.find((r) => r.id === Number(button.dataset.id));
  if (review) vote(review);
});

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
  article.append(heading, ratingElement(review.rating), bodyElement(review), helpfulButton(review));
  return article;
}

function renderWindow() {
  scheduled = false;
  const first = Math.max(0, Math.floor(feed.scrollTop / ROW) - OVERSCAN);
  const last = Math.min(reviews.length, Math.ceil((feed.scrollTop + feed.clientHeight) / ROW) + OVERSCAN);
  const rows = [];
  for (let i = first; i < last; i++) {
    rows.push(reviewElement(reviews[i], i, reviews.length));
  }
  feed.replaceChildren(sizer, ...rows);
}

function summary() {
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

async function load() {
  try {
    const response = await fetch("/api/reviews");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    reviews = await response.json();
    status.textContent = summary();
  } catch {
    reviews = [];
    status.textContent = "Reviews are unavailable right now.";
  }
  sizer.style.height = `${reviews.length * ROW}px`;
  feed.scrollTop = 0;
  renderWindow();
  feed.setAttribute("aria-busy", "false");
  if (statsModule && !statsPanel.hidden) statsModule.renderStats(statsPanel, reviews);
}

// stats.js is only downloaded the first time the panel opens: import() is a separate chunk.
async function showStats() {
  try {
    statsModule ??= await import("./stats.js");
    statsModule.renderStats(statsPanel, reviews);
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
