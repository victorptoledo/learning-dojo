/** Object storage, as the claim check sees it. */
export interface BlobStore {
  put(id: string, data: Uint8Array): Promise<void>;
  get(id: string): Promise<Uint8Array | undefined>;
}

/** A message on the bus: either the payload itself or a claim on the blob store. */
export type Envelope = { readonly inline: Uint8Array } | { readonly claim: string };

/** A blob store in memory that counts its writes. */
export class InMemoryBlobStore implements BlobStore {
  puts = 0;
  readonly blobs = new Map<string, Uint8Array>();

  async put(id: string, data: Uint8Array): Promise<void> {
    this.puts++;
    this.blobs.set(id, Uint8Array.from(data));
  }

  async get(id: string): Promise<Uint8Array | undefined> {
    const data = this.blobs.get(id);
    return data && Uint8Array.from(data);
  }
}
