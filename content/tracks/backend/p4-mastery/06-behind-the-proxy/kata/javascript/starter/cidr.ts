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
    throw new Error(`todo parse ${text}, and return new Cidr(network, prefix)`);
  }

  /** Whether the address is in the network. Anything that is not an IPv4 address is not. */
  contains(ip: string): boolean {
    throw new Error(`todo look for ${ip}`);
  }
}
