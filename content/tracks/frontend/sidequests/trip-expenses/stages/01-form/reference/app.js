const PEOPLE = ["Ana", "Bruno", "Carla"];
const euros = new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" });

const form = document.querySelector("#expense-form");
const tbody = document.querySelector("#expenses");
const total = document.querySelector("#total");
const expenses = [];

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
  const error = document.getElementById(errorId);
  error.textContent = text;
  if (field) {
    field.setAttribute("aria-describedby", errorId);
    if (text) field.setAttribute("aria-invalid", "true");
    else field.removeAttribute("aria-invalid");
  }
  return text;
}

function render() {
  tbody.replaceChildren(
    ...expenses.map((expense) => {
      const row = document.createElement("tr");
      for (const text of [expense.description, expense.paidBy, expense.split.join(", "), euros.format(expense.cents / 100)]) {
        const cell = document.createElement("td");
        cell.textContent = text;
        row.append(cell);
      }
      row.append(document.createElement("td"));
      return row;
    }),
  );
  total.textContent = euros.format(expenses.reduce((sum, e) => sum + e.cents, 0) / 100);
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
  expenses.push({
    description: description.value.trim(),
    cents: Math.round(Number(amount.value) * 100),
    paidBy: form.elements.paidBy.value,
    split: PEOPLE.filter((person) => split.includes(person)),
  });
  render();
  form.reset();
  description.focus();
});
