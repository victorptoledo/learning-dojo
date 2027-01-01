/** Kafka, RabbitMQ, SQS... Written for you. */
import { setImmediate as roundTrip } from "node:timers/promises";

export interface Message {
  readonly eventId: string;
  readonly type: string;
  readonly payload: string;
}

export interface MessageBroker {
  /** Publishes a message, or rejects when the broker is not available. */
  publish(message: Message): Promise<void>;
}

/** Remembers what it published, and fails the next `failuresLeft` times. */
export class FakeBroker implements MessageBroker {
  readonly published: Message[] = [];
  failuresLeft = 0;

  async publish(message: Message): Promise<void> {
    await roundTrip();
    if (this.failuresLeft > 0) {
      this.failuresLeft--;
      throw new Error("broker unavailable");
    }
    this.published.push(message);
  }
}
