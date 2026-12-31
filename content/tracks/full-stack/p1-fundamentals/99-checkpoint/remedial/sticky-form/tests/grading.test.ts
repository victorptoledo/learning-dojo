import assert from "node:assert/strict";
import { test } from "node:test";
import { handle, type Booking } from "../form.ts";

const HTML = { "Content-Type": "text/html; charset=utf-8" };
const NAME_ERROR = '<p role="alert">Please tell us your name.</p>';
const GUESTS_ERROR = '<p role="alert">We have tables for 1 to 8 guests.</p>';

function form(name: string, guests: string): string {
  return ['<form method="post" action="/book">', `<label>Name <input name="name" value=${name}`, `<label>Guests <input name="guests" value=${guests}`, "<button>Book</button>", "</form>"].join("\n");
}

function refused(body: string, expected: string): void {
  const bookings: Booking[] = [];
  assert.deepEqual(handle({ method: "POST", path: "/book", body }, bookings), { status: 422, headers: HTML, body: expected });
  assert.deepEqual(bookings, []);
}

test("the empty form", () => {
  assert.deepEqual(handle({ method: "GET", path: "/book" }, []), { status: 200, headers: HTML, body: form('""></label>', '""></label>') });
});

test("one mistake, and the other field keeps its value", () => {
  refused("name=Ada&guests=20", form('"Ada"></label>', `"20" aria-invalid="true"></label>${GUESTS_ERROR}`));
  refused("name=+&guests=3", form(`" " aria-invalid="true"></label>${NAME_ERROR}`, '"3"></label>'));
});

test("two mistakes, or nothing at all", () => {
  const empty = form(`"" aria-invalid="true"></label>${NAME_ERROR}`, `"" aria-invalid="true"></label>${GUESTS_ERROR}`);
  refused("", empty);
  refused("name=&guests=", empty);
});

test("values are escaped", () => {
  refused("name=%22%3E%3Cb%3EA%26B&guests=x%22", form('"&quot;&gt;&lt;b&gt;A&amp;B"></label>', `"x&quot;" aria-invalid="true"></label>${GUESTS_ERROR}`));
});

test("only whole numbers from 1 to 8", () => {
  for (const guests of ["0", "9", "2.5", "-1", "1e0", "two", "%202", "0x2"]) {
    assert.equal(handle({ method: "POST", path: "/book", body: `name=A&guests=${guests}` }, []).status, 422, guests);
  }
  const bookings: Booking[] = [];
  handle({ method: "POST", path: "/book", body: "guests=8&name=+Ada+Lovelace+" }, bookings);
  handle({ method: "POST", path: "/book", body: "name=J%C3%BCrgen&guests=1" }, bookings);
  assert.deepEqual(bookings, [{ name: "Ada Lovelace", guests: 8 }, { name: "Jürgen", guests: 1 }]);
});

test("the other pages", () => {
  assert.deepEqual(handle({ method: "GET", path: "/book/thanks" }, []), { status: 200, headers: HTML, body: "<p>Thank you!</p>" });
  assert.equal(handle({ method: "GET", path: "/books" }, []).status, 404);
  const deleted = handle({ method: "DELETE", path: "/book" }, []);
  assert.equal(`${deleted.status} ${deleted.headers["Allow"]}`, "405 GET, POST");
  const posted = handle({ method: "POST", path: "/book/thanks" }, []);
  assert.equal(`${posted.status} ${posted.headers["Allow"]}`, "405 GET");
});
