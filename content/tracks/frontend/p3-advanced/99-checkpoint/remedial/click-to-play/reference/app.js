document.addEventListener("click", (event) => {
  const button = event.target.closest(".play");
  if (!button) return;
  const frame = document.createElement("iframe");
  frame.title = button.dataset.title;
  frame.allow = "autoplay; fullscreen";
  frame.setAttribute("sandbox", "allow-scripts");
  frame.src = `/player.html?${new URLSearchParams({ v: button.dataset.video })}`;
  button.replaceWith(frame);
  frame.focus();
});
