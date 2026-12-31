const room = document.querySelector("#room");
const state = document.querySelector("#state");
const button = document.querySelector("#switch");

button.addEventListener("click", () => {
  const lit = room.classList.toggle("lit");
  state.textContent = `The lamp is ${lit ? "on" : "off"}.`;
  button.textContent = lit ? "Turn off" : "Turn on";
});
