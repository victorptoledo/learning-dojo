// The link page API on node:http alone. The README of the stage lists the routes and the rules.
import { createServer, type Server } from "node:http";

export interface Link {
  id: string;
  title: string;
  url: string;
  clicks: number;
}

export interface Page {
  title: string;
  links: Link[];
}

/** A new server for the API; the caller calls listen(). Each server keeps its own page. */
export function createApp(): Server {
  return createServer((req, res) => {
    // todo: route the request
    res.writeHead(501, { "content-type": "text/plain" });
    res.end(`not implemented: ${req.method} ${req.url}\n`);
  });
}
