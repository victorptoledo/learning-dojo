// The editor: load the page into a form, edit rows, PUT it back, and show the API's errors.
const form = document.getElementById("editor");
const titleInput = document.getElementById("page-title");
const rows = document.getElementById("rows");
const status = document.getElementById("status");

let links = [];

function field(label, value, id) {
  const wrapper = document.createElement("span");
  const name = document.createElement("label");
  name.htmlFor = id;
  name.textContent = label;
  const input = document.createElement("input");
  input.type = "text";
  input.id = id;
  input.value = value;
  const error = document.createElement("span");
  error.id = `${id}-error`;
  error.className = "error";
  wrapper.append(name, " ", input, " ", error);
  return wrapper;
}

function button(label, action) {
  const element = document.createElement("button");
  element.type = "button";
  element.textContent = label;
  element.addEventListener("click", action);
  return element;
}

function collect() {
  links = links.map((link, index) => ({
    ...link,
    title: document.getElementById(`link-${index}-title`).value,
    url: document.getElementById(`link-${index}-url`).value,
  }));
}

function renderRows() {
  rows.replaceChildren();
  links.forEach((link, index) => {
    const n = index + 1;
    const row = document.createElement("li");
    row.append(
      field(`Title of link ${n}`, link.title, `link-${index}-title`),
      " ",
      field(`URL of link ${n}`, link.url, `link-${index}-url`),
      " ",
      button(`Remove link ${n}`, () => {
        collect();
        links.splice(index, 1);
        renderRows();
      }),
    );
    if (index > 0) {
      row.append(" ", button(`Move link ${n} up`, () => {
        collect();
        [links[index - 1], links[index]] = [links[index], links[index - 1]];
        renderRows();
      }));
    }
    rows.append(row);
  });
}

function clearErrors() {
  for (const input of form.querySelectorAll("input")) {
    input.removeAttribute("aria-invalid");
    input.removeAttribute("aria-describedby");
    document.getElementById(`${input.id}-error`).textContent = "";
  }
}

function inputFor(pointer) {
  if (pointer === "/title") {
    return titleInput;
  }
  const match = /^\/links\/(\d+)\/(title|url)$/.exec(pointer);
  return match ? document.getElementById(`link-${match[1]}-${match[2]}`) : null;
}

function show(page) {
  titleInput.value = page.title;
  links = page.links.map(({ id, title, url }) => ({ id, title, url }));
  renderRows();
}

document.getElementById("add").addEventListener("click", () => {
  collect();
  links.push({ title: "", url: "" });
  renderRows();
  document.getElementById(`link-${links.length - 1}-title`).focus();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  collect();
  clearErrors();
  status.textContent = "Saving…";
  const body = {
    title: titleInput.value,
    links: links.map((link) => (link.id ? { id: link.id, title: link.title, url: link.url } : { title: link.title, url: link.url })),
  };
  let response;
  try {
    response = await fetch("/api/page", {
      method: "PUT",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    status.textContent = "Could not save: check your connection";
    return;
  }
  if (response.ok) {
    show(await response.json());
    status.textContent = "Saved";
    return;
  }
  const problem = await response.json().catch(() => ({}));
  let first = null;
  for (const error of problem.errors ?? []) {
    const input = inputFor(error.pointer);
    if (!input) {
      continue;
    }
    input.setAttribute("aria-invalid", "true");
    input.setAttribute("aria-describedby", `${input.id}-error`);
    document.getElementById(`${input.id}-error`).textContent = error.detail;
    first ??= input;
  }
  status.textContent = "Not saved: fix the fields marked below";
  first?.focus();
});

fetch("/api/page")
  .then((response) => response.json())
  .then(show)
  .catch(() => {
    status.textContent = "Could not load the page";
  });
