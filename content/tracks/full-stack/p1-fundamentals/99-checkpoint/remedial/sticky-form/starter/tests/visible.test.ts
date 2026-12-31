import assert from "node:assert/strict";
import { test } from "node:test";
import { handle, type Booking } from "../form.ts";

test("a good booking sends the browser to another page", () => {
  const bookings: Booking[] = [];
  const response = handle({ method: "POST", path: "/book", body: "name=Ada&guests=2" }, bookings);
  assert.deepEqual(response, { status: 303, headers: { Location: "/book/thanks" }, body: "" });
  assert.deepEqual(bookings, [{ name: "Ada", guests: 2 }]);
});
