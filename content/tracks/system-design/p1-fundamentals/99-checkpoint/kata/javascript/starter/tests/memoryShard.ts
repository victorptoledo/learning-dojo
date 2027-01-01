import { ShardUnavailableError, type Shard } from "../shard.ts";

/** An in-memory shard the tests can break and repair, counting the calls it gets. */
export class MemoryShard implements Shard {
  readonly data = new Map<string, string>();
  failing = false;
  answersPing = true;
  puts = 0;
  gets = 0;
  pings = 0;

  async put(key: string, value: string): Promise<void> {
    this.puts++;
    if (this.failing) throw new ShardUnavailableError("down");
    this.data.set(key, value);
  }

  async get(key: string): Promise<string | undefined> {
    this.gets++;
    if (this.failing) throw new ShardUnavailableError("down");
    return this.data.get(key);
  }

  async ping(): Promise<boolean> {
    this.pings++;
    return this.answersPing && !this.failing;
  }
}
