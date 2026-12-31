export function equalHeights(cards) {
  // todo: one reset, one round of reads, one round of writes
  let tallest = 0;
  for (const card of cards) {
    card.style.height = "";
    tallest = Math.max(tallest, card.offsetHeight);
    for (const other of cards) {
      other.style.height = `${tallest}px`;
    }
  }
}

export function showRows(list, names) {
  // todo: build the rows first, then one change to the page
  list.innerHTML = "";
  for (const name of names) {
    list.innerHTML += `<li>${name}</li>`;
  }
}
