/** The sum of the character codes of the text, modulo 97. */
export function checksum(text: string): number;

/** Splits "text#12" at its last "#"; null when there is no number after it. */
export function split(message: string): { text: string; sum: number } | null;
