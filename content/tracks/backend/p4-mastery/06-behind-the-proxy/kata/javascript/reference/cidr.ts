/** An IPv4 network such as 10.0.0.0/8. */
export class Cidr {
  /** The address of the network, as an unsigned 32-bit number. */
  readonly network: number;
  /** How many bits at the left belong to the network. */
  readonly prefix: number;

  private constructor(network: number, prefix: number) {
    this.network = network;
    this.prefix = prefix;
  }

  /** The network, with its host bits cleared, or a `RangeError`. A bare address is a /32. */
  static parse(text: string): Cidr {
    const [, ip = "", prefix = "32"] = /^([\d.]+)(?:\/(\d{1,2}))?$/.exec(text) ?? [];
    const address = parseAddress(ip);
    if (address === undefined || Number(prefix) > 32) throw new RangeError(`not an IPv4 network: ${text}`);
    return new Cidr(mask(address, Number(prefix)), Number(prefix));
  }

  /** Whether the address is in the network. Anything that is not an IPv4 address is not. */
  contains(ip: string): boolean {
    const address = parseAddress(ip);
    return address !== undefined && mask(address, this.prefix) === this.network;
  }
}

/** The dotted address as an unsigned 32-bit number. */
function parseAddress(text: string): number | undefined {
  const octets = text.split(".");
  if (octets.length !== 4 || !octets.every((octet) => /^\d{1,3}$/.test(octet) && Number(octet) <= 255)) {
    return undefined;
  }
  return octets.reduce((address, octet) => address * 256 + Number(octet), 0);
}

/** Clears the host bits. Without bitwise operators, so nothing becomes negative. */
function mask(address: number, prefix: number): number {
  return address - (address % 2 ** (32 - prefix));
}
