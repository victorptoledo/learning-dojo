export function equalHeights(cards) {
  for (const card of cards) card.style.height = "";
  const heights = [...cards].map((card) => card.offsetHeight);
  const tallest = Math.max(...heights);
  for (const card of cards) card.style.height = `${tallest}px`;
}

export function showRows(list, names) {
  const items = names.map((name) => {
    const item = document.createElement("li");
    item.textContent = name;
    return item;
  });
  list.replaceChildren(...items);
}
