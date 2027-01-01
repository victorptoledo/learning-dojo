import { createHash } from "node:crypto";

/** The first 8 bytes of the MD5 digest of the UTF-8 text: the same value on every machine. */
export function hash64(text: string): bigint {
  return createHash("md5").update(text, "utf8").digest().readBigUInt64BE(0);
}
