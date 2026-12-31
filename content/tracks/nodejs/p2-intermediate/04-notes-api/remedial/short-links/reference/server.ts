// npm start: the shortener on http://localhost:3000. You do not need to change it.
import { randomBytes } from "node:crypto";
import { createApp } from "./app.ts";

createApp(() => randomBytes(4).toString("base64url")).listen(3000, () => {
  console.log("http://localhost:3000");
});
