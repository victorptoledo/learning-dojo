export async function fetchPage(page) {
  throw new Error("todo: write fetchPage()");
}

export async function loadMore() {
  throw new Error("todo: write loadMore()");
}

document.querySelector("#more").addEventListener("click", loadMore);
loadMore();
