/** Reviews per star rating, 5 down to 1. */
export function histogram(reviews) {
  const counts = [5, 4, 3, 2, 1].map((stars) => ({ stars, count: 0 }));
  for (const review of reviews) {
    const row = counts.find((c) => c.stars === review.rating);
    if (row) row.count += 1;
  }
  return counts;
}

function cell(tag, text, scope) {
  const element = document.createElement(tag);
  element.textContent = text;
  if (scope) element.scope = scope;
  return element;
}

/** Replaces the container's content with a table of the ratings. */
export function renderStats(container, reviews) {
  const table = document.createElement("table");
  table.createCaption().textContent = "Ratings";
  const head = table.createTHead().insertRow();
  head.append(cell("th", "Stars", "col"), cell("th", "Reviews", "col"), cell("th", "Share", "col"));
  const body = table.createTBody();
  for (const { stars, count } of histogram(reviews)) {
    const row = body.insertRow();
    const share = reviews.length ? Math.round((count / reviews.length) * 100) : 0;
    row.append(cell("th", stars === 1 ? "1 star" : `${stars} stars`, "row"), cell("td", String(count)), cell("td", `${share}%`));
  }
  container.replaceChildren(table);
}
