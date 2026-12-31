import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";

async function readText(req: IncomingMessage): Promise<string> {
  let text = "";
  req.setEncoding("utf8");
  for await (const chunk of req) text += chunk;
  return text.trim();
}

function send(res: ServerResponse, status: number, text: string, headers: Record<string, string> = {}): void {
  res.writeHead(status, { "content-type": "text/plain; charset=utf-8", ...headers }).end(`${text}\n`);
}

function webAddress(text: string): string | null {
  if (!URL.canParse(text)) return null;
  const url = new URL(text);
  return url.protocol === "http:" || url.protocol === "https:" ? url.href : null;
}

export function createApp(newCode: () => string): Server {
  const links = new Map<string, string>();

  async function handle(req: IncomingMessage, res: ServerResponse): Promise<void> {
    const { pathname } = new URL(req.url ?? "/", "http://x");
    if (pathname === "/") {
      if (req.method !== "POST") return send(res, 405, "method not allowed", { allow: "POST" });
      const address = webAddress(await readText(req));
      if (address === null) return send(res, 400, "not a web address");
      const code = newCode();
      links.set(code, address);
      return send(res, 201, `/${code}`, { location: `/${code}` });
    }
    if (req.method !== "GET" && req.method !== "HEAD") {
      return send(res, 405, "method not allowed", { allow: "GET, HEAD" });
    }
    const address = links.get(pathname.slice(1));
    if (address === undefined) return send(res, 404, "not found");
    res.writeHead(302, { location: address }).end();
  }

  return createServer((req, res) => {
    handle(req, res).catch((error: unknown) => {
      console.error(error);
      if (!res.headersSent) send(res, 500, "internal error");
    });
  });
}
