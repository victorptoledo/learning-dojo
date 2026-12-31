export interface FormRequest {
  method: string;
  path: string;
  body?: string;
}

export interface FormResponse {
  status: number;
  headers: Record<string, string>;
  body: string;
}

export interface Booking {
  name: string;
  guests: number;
}

interface Field {
  label: string;
  name: string;
  value: string;
  error?: string | undefined;
}

const SPECIAL: Record<string, string> = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" };

function escape(text: string): string {
  return text.replace(/[&<>"]/g, (char) => SPECIAL[char] ?? char);
}

function page(status: number, body: string, headers: Record<string, string> = {}): FormResponse {
  return { status, headers: { "Content-Type": "text/html; charset=utf-8", ...headers }, body };
}

function renderField({ label, name, value, error }: Field): string {
  const invalid = error === undefined ? "" : ' aria-invalid="true"';
  const message = error === undefined ? "" : `<p role="alert">${error}</p>`;
  return `<label>${label} <input name="${name}" value="${escape(value)}"${invalid}></label>${message}`;
}

function renderForm(fields: Field[]): string {
  return ['<form method="post" action="/book">', ...fields.map(renderField), "<button>Book</button>", "</form>"].join("\n");
}

function fieldsOf(name: string, guests: string): [Field, Field] {
  return [
    { label: "Name", name: "name", value: name },
    { label: "Guests", name: "guests", value: guests },
  ];
}

function book(body: string, bookings: Booking[]): FormResponse {
  const form = new URLSearchParams(body);
  const fields = fieldsOf(form.get("name") ?? "", form.get("guests") ?? "");
  const [name, guests] = fields;
  if (name.value.trim() === "") {
    name.error = "Please tell us your name.";
  }
  if (!/^0*[1-8]$/.test(guests.value)) {
    guests.error = "We have tables for 1 to 8 guests.";
  }
  if (fields.some((field) => field.error !== undefined)) {
    return page(422, renderForm(fields));
  }
  bookings.push({ name: name.value.trim(), guests: Number(guests.value) });
  return { status: 303, headers: { Location: "/book/thanks" }, body: "" };
}

export function handle(request: FormRequest, bookings: Booking[]): FormResponse {
  const { method, path, body = "" } = request;
  if (path === "/book") {
    if (method === "GET") {
      return page(200, renderForm(fieldsOf("", "")));
    }
    return method === "POST" ? book(body, bookings) : page(405, "Not allowed", { Allow: "GET, POST" });
  }
  if (path === "/book/thanks") {
    return method === "GET" ? page(200, "<p>Thank you!</p>") : page(405, "Not allowed", { Allow: "GET" });
  }
  return page(404, "Not found");
}
