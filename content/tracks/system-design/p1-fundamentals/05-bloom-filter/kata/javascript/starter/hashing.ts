import { createHash } from "node:crypto";

/** [h1, h2]: the first and the last 8 bytes of the MD5 digest of the text, as unsigned integers. */
export function hash128(text: string): [bigint, bigint] {
  const digest = createHash("md5").update(text, "utf8").digest();
  return [digest.readBigUInt64BE(0), digest.readBigUInt64BE(8)];
}
