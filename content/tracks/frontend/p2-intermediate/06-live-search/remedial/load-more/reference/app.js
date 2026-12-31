const list = document.querySelector("#posts");
const status = document.querySelector("#status");
const button = document.querySelector("#more");
let nextPage = 1;

export async function fetchPage(page) {
  const response = await fetch(`/api/posts?page=${page}`);
  if (!response.ok) throw new Error(`the server answered ${response.status}`);
  return response.json();
}

export async function loadMore() {
  button.disabled = true;
  status.textContent = "Loading…";
  try {
    const answer = await fetchPage(nextPage);
    for (const post of answer.posts) {
      const item = document.createElement("li");
      item.textContent = post.title;
      list.append(item);
    }
    nextPage = answer.nextPage;
    const count = list.children.length;
    status.textContent = `${count} ${count === 1 ? "post" : "posts"}`;
    button.textContent = "Load more";
    button.hidden = nextPage === null;
  } catch {
    status.textContent = "Could not load the posts.";
    button.textContent = "Try again";
  } finally {
    button.disabled = false;
  }
}

button.addEventListener("click", loadMore);
loadMore();
