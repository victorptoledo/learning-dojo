# Friendly Errors

Practice for *Problem Responses*. That kata wrote RFC 9457 problems. This one **reads** them, in an app for a bank. The person should see a helpful sentence, never a stack trace and never an empty box. Write `Messages.of(int status, String contentType, Map<String, Object> body)`.

It returns a `Message(text, fields)`. `fields` is a sorted map: the name of a field in the form and what is wrong with it.

Only when the content type is `application/problem+json` (in any case, also with something like `; charset=utf-8` behind it) and there is a body, look into it. The first rule that fits gives the text:

1. A `type` that the app **knows**:
   - `https://bank.example/problems/no-funds`: `You need {missing} more euros.` with the extension member `missing`, or `There is not enough money.` when it is not a number;
   - `https://bank.example/problems/locked`: `Your card is locked. Please call us.`
2. The `title`, when it is a text that is not blank. (Use the type to decide, never the title: a title can be translated or changed.)
3. The status: `Please check your input.` for 400 and 422, `Please log in again.` for 401, `You are not allowed to do that.` for 403, `We could not find that.` for 404, `Too fast! Please wait a moment.` for 429, `Something went wrong on our side.` for 500 and above, and `That did not work.` for the rest.

- For a status of **500 and above**, skip rule 2: such a title can show things from the inside of the server.
- `fields` comes from the member `errors`, a list of maps with `pointer` (`#/address/city`) and `detail`. The name of the field is the pointer without `#/`, with `.` for `/`. Of two errors for one field, the first counts. Leave out everything that has another form: a server can be wrong, and your app must not crash.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
