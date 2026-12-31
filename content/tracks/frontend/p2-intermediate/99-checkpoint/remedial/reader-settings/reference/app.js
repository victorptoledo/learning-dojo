export function readForm(form) {
  const data = new FormData(form);
  return { name: data.get("name").trim(), digest: data.get("digest"), sounds: data.has("sounds") };
}

export function changes(before, after) {
  return Object.fromEntries(Object.entries(after).filter(([key, value]) => before[key] !== value));
}

const form = document.querySelector("#settings");
const save = document.querySelector("#save");
const status = document.querySelector("#status");
const dark = document.querySelector("#dark");
let saved = readForm(form);

const refresh = () => {
  save.disabled = Object.keys(changes(saved, readForm(form))).length === 0;
};

form.addEventListener("input", refresh);
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const now = readForm(form);
  try {
    const response = await fetch("/api/settings", {
      method: "PATCH",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(changes(saved, now)),
    });
    if (!response.ok) throw new Error(`the server answered ${response.status}`);
    saved = now;
    status.textContent = "Saved.";
  } catch {
    status.textContent = "Not saved. Try again.";
  }
  refresh();
});

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  dark.checked = theme === "dark";
}

setTheme(localStorage.getItem("theme") ?? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
dark.addEventListener("change", () => {
  setTheme(dark.checked ? "dark" : "light");
  localStorage.setItem("theme", document.documentElement.dataset.theme);
});

const response = await fetch("/api/settings");
if (response.ok) {
  saved = await response.json();
  form.elements.name.value = saved.name;
  form.elements.digest.value = saved.digest;
  form.elements.sounds.checked = saved.sounds;
}
