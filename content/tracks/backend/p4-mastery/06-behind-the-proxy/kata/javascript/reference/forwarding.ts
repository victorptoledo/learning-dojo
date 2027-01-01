import type { Cidr } from "./cidr.ts";
import type { ClientInfo } from "./models.ts";

/** The comma-separated values, trimmed, without the empty ones. */
export function splitValues(text: string | null | undefined): string[] {
  return (text ?? "").split(",").map((value) => value.trim()).filter((value) => value !== "");
}

/** Who sent a request, believing the X-Forwarded headers only when they come from a trusted proxy. */
export function resolve(remoteAddr: string, headers: Headers, trusted: readonly Cidr[]): ClientInfo {
  const isTrusted = (ip: string) => trusted.some((network) => network.contains(ip));
  const last = (name: string) => splitValues(headers.get(name)).at(-1);

  const host = last("Host") ?? null;
  if (!isTrusted(remoteAddr)) return { ip: remoteAddr, scheme: "http", host };
  const chain = [...splitValues(headers.get("X-Forwarded-For")), remoteAddr];
  return {
    ip: chain.findLast((ip) => !isTrusted(ip)) ?? chain[0] ?? remoteAddr,
    scheme: last("X-Forwarded-Proto")?.toLowerCase() === "https" ? "https" : "http",
    host: last("X-Forwarded-Host") ?? host,
  };
  // ... then walk X-Forwarded-For plus remoteAddr from the right
}
