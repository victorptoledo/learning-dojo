export function highlight(text, query) {
  const fragment = document.createDocumentFragment();
  const wanted = query.trim();
  if (wanted === "") {
    fragment.append(text);
    return fragment;
  }
  const pattern = new RegExp(wanted.replace(/[\\^$.*+?()[\]{}|/-]/g, "\\$&"), "gi");
  let done = 0;
  for (const match of text.matchAll(pattern)) {
    const mark = document.createElement("mark");
    mark.textContent = match[0];
    fragment.append(text.slice(done, match.index), mark);
    done = match.index + match[0].length;
  }
  fragment.append(text.slice(done));
  return fragment;
}

export function returnPath(value) {
  const url = value ? URL.parse(value, location.origin) : null;
  return url?.origin === location.origin ? url.pathname + url.search + url.hash : "/";
}

export function readMessage(event, trustedOrigin) {
  const text = event.data?.text;
  return event.origin === trustedOrigin && typeof text === "string" ? text : null;
}
