# The Feedback Form

Practice for *Checkpoint 1*. Write `<FeedbackForm onSend={...} />` in `FeedbackForm.tsx`, a `<form>` with controlled fields:

| Part | Detail |
| --- | --- |
| rating | a `<select>` labelled **Rating** with the options `Choose…` (value `""`), `Good` (`good`) and `Bad` (`bad`). It starts at `Choose…` |
| comment | a `<textarea>` labelled **Comment** |
| counter | a `<p>` with `<n> of 100 characters`, for what is in the comment now |
| button | **Send**, type `submit` |

On submit (the page must not reload), the first rule that is broken shows its message in `<p role="alert">`, and `onSend` is
not called:

1. no rating: `Choose a rating`;
2. a bad rating without a comment (blank after trimming): `Tell us what went wrong`;
3. a comment with more than 100 characters: `Keep it under 100 characters`.

When everything is right, call `onSend({ rating, comment })` with the trimmed comment, replace the form with
`<p role="status">Thank you!</p>`, and show no alert.

After a failed submit the message stays until the next submit. That is less friendly than the parent kata, and simpler: the
message is one more piece of state.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
