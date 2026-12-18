const PEOPLE = ["Ana", "Bruno", "Carla"];
const STORAGE_KEY = "trip-expenses";
const formats = {};
let currency = "EUR";
let rates = { EUR: 1 };

/** An amount in euro cents, shown in the chosen currency. */
function money(cents) {
  formats[currency] ??= new Intl.NumberFormat("en-IE", { style: "currency", currency });
  return formats[currency].format(Math.round(cents * rates[currency]) / 100);
}

const form = document.querySelector("#expense-form");
const tbody = document.querySelector("#expenses");
const total = document.querySelector("#total");
const balancesList = document.querySelector("#balances");
const transfersList = document.querySelector("#transfers");
const undoRegion = document.querySelector("#undo");
const UNDO_MS = 5000;
let lastDeleted = null;
let undoTimer = 0;
const currencySelect = document.querySelector("#currency");
const ratesStatus = document.querySelector("#rates-status");
let expenses = [];
let nextId = 1;

function load() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? "[]");
    if (!Array.isArray(saved)) return;
    expenses = saved
      .filter((e) => e && typeof e.description === "string" && Number.isInteger(e.cents) && PEOPLE.includes(e.paidBy) && Array.isArray(e.split))
      .map((e) => ({ id: nextId++, description: e.description, cents: e.cents, paidBy: e.paidBy, split: e.split }));
  } catch {
    expenses = [];
  }
}

function save() {
  localStorage.setItem(
    STORAGE_KEY,
    JSON.stringify(expenses.map(({ description, cents, paidBy, split }) => ({ description, cents, paidBy, split }))),
  );
}

function message(field) {
  const v = field.validity;
  if (field.name === "description") {
    if (v.valueMissing || !field.value.trim()) return "Enter a description.";
    if (v.tooLong) return "Use at most 60 characters.";
  }
  if (field.name === "amount") {
    if (v.badInput) return "Enter the amount as a number, such as 12.50.";
    if (v.valueMissing) return "Enter an amount.";
    if (v.rangeUnderflow) return "The amount must be at least €0.01.";
    if (v.stepMismatch) return "Use at most two decimals.";
  }
  return "";
}

function showError(field, errorId, text) {
  document.getElementById(errorId).textContent = text;
  if (field) {
    field.setAttribute("aria-describedby", errorId);
    if (text) field.setAttribute("aria-invalid", "true");
    else field.removeAttribute("aria-invalid");
  }
  return text;
}

/** Each person's balance in cents: what they paid minus their shares. */
export function balances(list) {
  const net = Object.fromEntries(PEOPLE.map((person) => [person, 0]));
  for (const expense of list) {
    net[expense.paidBy] += expense.cents;
    const base = Math.floor(expense.cents / expense.split.length);
    let extra = expense.cents - base * expense.split.length;
    for (const person of expense.split) {
      net[person] -= base + (extra > 0 ? 1 : 0);
      extra -= 1;
    }
  }
  return net;
}

/** Transfers that settle the balances: the largest debtor pays the largest creditor, again and again. */
export function transfers(net) {
  const order = (a, b) => b.cents - a.cents || PEOPLE.indexOf(a.person) - PEOPLE.indexOf(b.person);
  const debtors = PEOPLE.filter((p) => net[p] < 0).map((person) => ({ person, cents: -net[person] }));
  const creditors = PEOPLE.filter((p) => net[p] > 0).map((person) => ({ person, cents: net[person] }));
  const out = [];
  while (debtors.length && creditors.length) {
    debtors.sort(order);
    creditors.sort(order);
    const debtor = debtors[0];
    const creditor = creditors[0];
    const cents = Math.min(debtor.cents, creditor.cents);
    out.push({ from: debtor.person, to: creditor.person, cents });
    debtor.cents -= cents;
    creditor.cents -= cents;
    if (!debtor.cents) debtors.shift();
    if (!creditor.cents) creditors.shift();
  }
  return out;
}

function item(text) {
  const li = document.createElement("li");
  li.textContent = text;
  return li;
}

function render() {
  tbody.replaceChildren(
    ...expenses.map((expense) => {
      const row = document.createElement("tr");
      row.dataset.id = String(expense.id);
      for (const text of [expense.description, expense.paidBy, expense.split.join(", "), money(expense.cents)]) {
        const cell = document.createElement("td");
        cell.textContent = text;
        row.append(cell);
      }
      const cell = document.createElement("td");
      const button = document.createElement("button");
      button.type = "button";
      button.className = "delete";
      button.textContent = "Delete";
      button.setAttribute("aria-label", `Delete ${expense.description}`);
      cell.append(button);
      row.append(cell);
      return row;
    }),
  );
  total.textContent = money(expenses.reduce((sum, e) => sum + e.cents, 0));
  const net = balances(expenses);
  balancesList.replaceChildren(
    ...PEOPLE.map((person) => {
      const cents = net[person];
      if (cents > 0) return item(`${person} is owed ${money(cents)}`);
      if (cents < 0) return item(`${person} owes ${money(-cents)}`);
      return item(`${person} is settled`);
    }),
  );
  const moves = transfers(net);
  transfersList.replaceChildren(
    ...(moves.length
      ? moves.map((move) => item(`${move.from} pays ${move.to} ${money(move.cents)}`))
      : [item("Nobody owes anything.")]),
  );
}

tbody.addEventListener("click", (event) => {
  const button = event.target.closest("button.delete");
  if (!button) return;
  const id = Number(button.closest("tr").dataset.id);
  const index = expenses.findIndex((expense) => expense.id === id);
  lastDeleted = { expense: expenses[index], index };
  expenses = expenses.filter((expense) => expense.id !== id);
  save();
  render();
  offerUndo(lastDeleted.expense.description);
});

function clearUndo() {
  clearTimeout(undoTimer);
  lastDeleted = null;
  const hadFocus = undoRegion.contains(document.activeElement);
  undoRegion.replaceChildren();
  if (hadFocus) form.elements.description.focus();
}

function offerUndo(description) {
  clearTimeout(undoTimer);
  const text = document.createElement("p");
  text.append(`Deleted ${description}. `);
  const undo = document.createElement("button");
  undo.type = "button";
  undo.textContent = "Undo";
  undo.addEventListener("click", () => {
    if (!lastDeleted) return;
    const { expense, index } = lastDeleted;
    expenses.splice(index, 0, expense);
    save();
    clearUndo();
    render();
    tbody.querySelector(`tr[data-id="${expense.id}"] button`).focus();
  });
  text.append(undo);
  undoRegion.replaceChildren(text);
  undo.focus();
  undoTimer = setTimeout(clearUndo, UNDO_MS);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const description = form.elements.description;
  const amount = form.elements.amount;
  const split = [...form.querySelectorAll("#split input:checked")].map((box) => box.value);
  const problems = [
    [description, showError(description, "description-error", message(description))],
    [amount, showError(amount, "amount-error", message(amount))],
    [form.querySelector("#split input"), showError(null, "split-error", split.length ? "" : "Choose at least one person.")],
  ];
  const first = problems.find(([, text]) => text);
  if (first) {
    first[0].focus();
    return;
  }
  clearUndo();
  expenses.push({
    id: nextId++,
    description: description.value.trim(),
    cents: Math.round(Number(amount.value) * 100),
    paidBy: form.elements.paidBy.value,
    split: PEOPLE.filter((person) => split.includes(person)),
  });
  save();
  render();
  form.reset();
  description.focus();
});

currencySelect.addEventListener("change", () => {
  currency = currencySelect.value;
  const url = new URL(location.href);
  if (currency === "EUR") url.searchParams.delete("currency");
  else url.searchParams.set("currency", currency);
  history.replaceState(null, "", url);
  render();
});

async function loadRates() {
  currencySelect.disabled = true;
  try {
    const response = await fetch("/api/rates");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    rates = { ...(await response.json()), EUR: 1 };
    currencySelect.disabled = false;
    const wanted = new URL(location.href).searchParams.get("currency");
    if (wanted && wanted in rates && [...currencySelect.options].some((o) => o.value === wanted)) {
      currency = wanted;
      currencySelect.value = wanted;
      render();
    }
  } catch {
    ratesStatus.textContent = "Exchange rates are unavailable, so amounts are shown in euros.";
  }
}

load();
render();
loadRates();
