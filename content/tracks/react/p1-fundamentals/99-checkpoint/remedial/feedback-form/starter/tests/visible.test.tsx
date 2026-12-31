import assert from "node:assert/strict";
import { test } from "node:test";
import { render, screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { FeedbackForm, type Feedback } from "../FeedbackForm.tsx";

test("sends a good rating", async () => {
  const sent: Feedback[] = [];
  render(<FeedbackForm onSend={(feedback) => sent.push(feedback)} />);
  await userEvent.selectOptions(screen.getByLabelText("Rating"), "good");
  await userEvent.click(screen.getByRole("button", { name: "Send" }));
  assert.deepEqual(sent, [{ rating: "good", comment: "" }]);
  assert.equal(screen.getByRole("status").textContent, "Thank you!");
});
