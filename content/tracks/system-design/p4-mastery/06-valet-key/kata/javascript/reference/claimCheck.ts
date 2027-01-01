import { createHash } from "node:crypto";
import type { BlobStore, Envelope } from "./blobStore.ts";

/** Small payloads travel inline; large ones go to the blob store under their content hash. */
export class ClaimCheck {
  private readonly store: BlobStore;
  private readonly inlineLimit: number;

  constructor(store: BlobStore, inlineLimit: number) {
    if (inlineLimit < 0) {
      throw new RangeError("inlineLimit must not be negative");
    }
    this.store = store;
    this.inlineLimit = inlineLimit;
  }

  /** The payload itself, or a claim on the blob store. */
  async wrap(payload: Uint8Array): Promise<Envelope> {
    if (payload.length <= this.inlineLimit) {
      return { inline: Uint8Array.from(payload) };
    }
    const claim = contentId(payload);
    if ((await this.store.get(claim)) === undefined) {
      await this.store.put(claim, payload);
    }
    return { claim };
  }

  /** The payload, checked against its claim. */
  async unwrap(envelope: Envelope): Promise<Uint8Array> {
    if ("inline" in envelope) {
      return Uint8Array.from(envelope.inline);
    }
    const payload = await this.store.get(envelope.claim);
    if (payload === undefined) {
      throw new Error(`claim not found: ${envelope.claim}`);
    }
    if (contentId(payload) !== envelope.claim) {
      throw new Error(`claim corrupted: ${envelope.claim}`);
    }
    return payload;
  }
}

function contentId(payload: Uint8Array): string {
  return `sha256:${createHash("sha256").update(payload).digest("hex")}`;
}
