const ROW = 120;
const OVERSCAN = 3;

const feed = document.querySelector("#reviews");
const status = document.querySelector("#reviews-status");
const sizer = document.createElement("div");
sizer.className = "sizer";
sizer.setAttribute("aria-hidden", "true");

let reviews = [];
let scheduled = false;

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
}

load();
