import type { ApiRequest, Handler, Reply } from "./http.ts";
import { ApiProblem, toProblem } from "./problems.ts";
import { type Partner, Partners, Ticker } from "./services.ts";

const CAPACITY = 10;
const FULL = CAPACITY * 1000;
const POLICY = `"default";q=${CAPACITY};w=${CAPACITY}`;

interface Decision {
  readonly allowed: boolean;
  /** Tokens left, in thousandths, so that time in milliseconds refills them exactly. */
  readonly left: number;
}

const ceilSeconds = (thousandths: number) => Math.ceil(thousandths / 1000);

/** A token bucket per partner: 10 tokens, refilled continuously at one per second. */
export class RateLimiter {
  readonly #ticker: Ticker;
  readonly #buckets = new Map<string, { readonly left: number; readonly at: number }>();

  constructor(ticker: Ticker) {
    this.#ticker = ticker;
  }

  take(partnerId: string): Decision {
    const now = this.#ticker.now().getTime();
    const bucket = this.#buckets.get(partnerId) ?? { left: FULL, at: now };
    const tokens = Math.min(FULL, bucket.left + (now - bucket.at));
    const allowed = tokens >= 1000;
    const left = allowed ? tokens - 1000 : tokens;
    this.#buckets.set(partnerId, { left, at: now });
    return { allowed, left };
  }
}

export type PartnerHandler<Path extends string> = (
  request: ApiRequest<Path>,
  partner: Partner,
) => Reply | Promise<Reply>;

/**
 * Wraps handlers in the key check, authentication, the rate limit and the scope, in that order.
 * Whatever a request with a valid key is answered, it carries the rate limit headers.
 */
export function partnerAccess(partners: Partners, limiter: RateLimiter) {
  return <Path extends string>(scope: string, handler: PartnerHandler<Path>): Handler<Path> =>
    async (request) => {
      const partner = identify(partners, request);
      const { allowed, left } = limiter.take(partner.id);
      const answer = async () => {
        if (!allowed) throw rateLimited(left);
        if (!partner.scopes.has(scope)) throw insufficientScope(scope);
        return handler(request, partner);
      };
      const reply = await answer().catch((error: unknown) => toProblem(error, request));
      const budget = `"default";r=${Math.floor(left / 1000)};t=${ceilSeconds(FULL - left)}`;
      return { ...reply, headers: { ...reply.headers, "RateLimit-Policy": POLICY, RateLimit: budget } };
    };
}

function identify(partners: Partners, { url, headers }: ApiRequest): Partner {
  if (url.searchParams.has("apiKey")) {
    const detail = "send the API key in the Authorization header, never in the URL";
    throw new ApiProblem(400, "key-in-query", "API key in the query string", detail);
  }
  const [, key] = /^Bearer (\S+)$/.exec(headers.authorization ?? "") ?? [];
  const partner = key === undefined ? undefined : partners.authenticate(key);
  if (!partner) {
    const detail = "a valid API key is required: Authorization: Bearer <key>";
    const challenge = { "WWW-Authenticate": 'Bearer error="invalid_token"' };
    throw new ApiProblem(401, "unauthorized", "Unauthorized", detail, challenge);
  }
  return partner;
}

function rateLimited(left: number): ApiProblem {
  const detail = "this API key may send 10 requests in a burst, refilled at one per second";
  const retryAfter = String(Math.max(1, ceilSeconds(1000 - left)));
  return new ApiProblem(429, "rate-limited", "Too many requests", detail, { "Retry-After": retryAfter });
}

function insufficientScope(scope: string): ApiProblem {
  const challenge = { "WWW-Authenticate": `Bearer error="insufficient_scope", scope="${scope}"` };
  const detail = `this API key needs the scope ${scope}`;
  return new ApiProblem(403, "insufficient-scope", "Insufficient scope", detail, challenge);
}
