// The public page: GET /api/page, one link per item, and a click counted before leaving.
const title = document.getElementById("title");
const status = document.getElementById("status");
const list = document.getElementById("links");

const safe = (url) => {
  try {
    return ["http:", "https:"].includes(new URL(url).protocol);
  } catch {
    return false;
  }
};

function render(page) {
  title.textContent = page.title;
  document.title = page.title;
  list.replaceChildren();
  status.textContent = page.links.length === 0 ? "No links yet" : "";
  for (const link of page.links) {
    const item = document.createElement("li");
    if (safe(link.url)) {
      const anchor = document.createElement("a");
      anchor.href = link.url;
      anchor.textContent = link.title;
      anchor.addEventListener("click", () => {
        fetch("/api/clicks", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ id: link.id }),
          keepalive: true,
        }).catch(() => {});
      });
      item.append(anchor);
    } else {
      item.textContent = link.title;
    }
    list.append(item);
  }
}

async function load() {
  try {
    const response = await fetch("/api/page");
    if (!response.ok) {
      throw new Error(`status ${response.status}`);
    }
    render(await response.json());
  } catch {
    status.removeAttribute("role");
    status.setAttribute("role", "alert");
    status.textContent = "Could not load the page";
  }
}

load();
