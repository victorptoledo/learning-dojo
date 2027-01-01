import type { BlobStore, Envelope } from "./blobStore.ts";

/** Small payloads travel inline; large ones go to the blob store under their content hash. */
export class ClaimCheck {
  constructor(store: BlobStore, inlineLimit: number) {
    throw new Error("todo claim check");
  }

  /** The payload itself, or a claim on the blob store. */
  async wrap(payload: Uint8Array): Promise<Envelope> {
    throw new Error("todo wrap");
  }

  /** The payload, checked against its claim. */
  async unwrap(envelope: Envelope): Promise<Uint8Array> {
    throw new Error("todo unwrap");
  }
}
