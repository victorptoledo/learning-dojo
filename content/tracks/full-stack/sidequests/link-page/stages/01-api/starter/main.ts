// Starts the API on http://127.0.0.1:3000 (npm start). You do not need to change it.
import { createApp } from "./links.ts";

const port = Number(process.env.PORT ?? 3000);
createApp().listen(port, "127.0.0.1", () => console.log(`link page API on http://127.0.0.1:${port}`));
