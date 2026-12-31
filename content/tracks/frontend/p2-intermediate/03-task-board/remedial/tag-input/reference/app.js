export function cleanTag(text) {
  return text.trim().toLowerCase().replace(/\s+/g, "-");
}

const field = document.querySelector("#tag");
const list = document.querySelector("#tags");

function tagElement(tag) {
  const item = document.createElement("li");
  item.dataset.tag = tag;
  const remove = document.createElement("button");
  remove.type = "button";
  remove.setAttribute("aria-label", `Remove ${tag}`);
  remove.textContent = "×";
  item.append(`${tag} `, remove);
  return item;
}

function addTag() {
  const tag = cleanTag(field.value);
  field.value = "";
  const known = [...list.children].some((item) => item.dataset.tag === tag);
  if (tag !== "" && !known) list.append(tagElement(tag));
}

field.addEventListener("keydown", (event) => {
  if (event.isComposing) return;
  if (event.key === "Enter" || event.key === ",") {
    event.preventDefault();
    addTag();
  } else if (event.key === "Backspace" && field.value === "") {
    list.lastElementChild?.remove();
  }
});

list.addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  button.closest("li").remove();
  field.focus();
});
