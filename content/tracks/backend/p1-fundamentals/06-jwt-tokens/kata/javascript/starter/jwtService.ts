import type { Claims } from "./claims.ts";

/** Issues and verifies HS256 JSON Web Tokens. */
export class JwtService {
  constructor(secret: Uint8Array, now: () => Date) {
    // TODO: keep the secret and the clock.
    void [secret, now];
  }

  issue(subject: string, roles: readonly string[], lifetimeSeconds: number): string {
    throw new Error(`TODO: base64url(header).base64url(payload).base64url(signature) for ${subject}, ${roles}, ${lifetimeSeconds}`);
  }

  verify(token: string | undefined): Claims {
    throw new Error(`TODO: check the token ${token} in the order of the README`);
  }
}
