// From the robot's maker. Do not change this file.

/** The sum of the character codes of the text, modulo 97. */
export function checksum(text) {
  let sum = 0;
  for (let i = 0; i < text.length; i++) {
    sum += text.charCodeAt(i);
  }
  return sum % 97;
}

/** Splits "text#12" at its last "#"; null when there is no number after it. */
export function split(message) {
  const match = /^(.*)#(\d+)$/s.exec(message);
  return match ? { text: match[1], sum: Number(match[2]) } : null;
}
