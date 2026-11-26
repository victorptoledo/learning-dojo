// Sends notifications by email, SMS and push. Three teams added a layer each "to make it
// extensible": a global config, a strategy per channel, a factory for the strategies and a
// provider for the factory. It works, and tests/visible.test.ts pins what it does.

/** Global settings, one instance for the whole application. */
export class Config {
  private static instance: Config | undefined;
  quietStart = 22;
  quietEnd = 7;
  smsMax = 160;
  pushMax = 40;

  static getInstance(): Config {
    if (Config.instance === undefined) {
      Config.instance = new Config();
    }
    return Config.instance;
  }
}

export interface NotificationStrategy {
  format(user: string, text: string): string;
}

export class EmailStrategy implements NotificationStrategy {
  format(user: string, text: string): string {
    return `EMAIL ${user}: ${text}`;
  }
}

export class SmsStrategy implements NotificationStrategy {
  format(user: string, text: string): string {
    const max = Config.getInstance().smsMax;
    if (text.length > max) {
      text = text.slice(0, max - 3) + "...";
    }
    return `SMS ${user}: ${text}`;
  }
}

export class PushStrategy implements NotificationStrategy {
  format(user: string, text: string): string {
    const max = Config.getInstance().pushMax;
    if (text.length > max) {
      text = text.slice(0, max);
    }
    return `PUSH ${user}: ${text}`;
  }
}

export class NotificationStrategyFactory {
  create(type: string): NotificationStrategy | undefined {
    if (type === "email") {
      return new EmailStrategy();
    } else if (type === "sms") {
      return new SmsStrategy();
    } else if (type === "push") {
      return new PushStrategy();
    }
    return undefined;
  }
}

export class NotificationStrategyFactoryProvider {
  private static instance: NotificationStrategyFactoryProvider | undefined;

  static getInstance(): NotificationStrategyFactoryProvider {
    if (NotificationStrategyFactoryProvider.instance === undefined) {
      NotificationStrategyFactoryProvider.instance = new NotificationStrategyFactoryProvider();
    }
    return NotificationStrategyFactoryProvider.instance;
  }

  factory(): NotificationStrategyFactory {
    return new NotificationStrategyFactory();
  }
}

export class Dispatcher {
  private readonly sentMessages: string[] = [];
  private readonly heldMessages: string[] = [];
  private readonly heldTypes: string[] = [];
  private cost = 0;

  /** Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent. */
  send(type: string, user: string, text: string | null | undefined, hour: number): boolean {
    const strategy = NotificationStrategyFactoryProvider.getInstance().factory().create(type);
    if (strategy === undefined) {
      throw new RangeError(`unknown channel: ${type}`);
    }
    if (text === null || text === undefined || text.trim() === "") {
      throw new RangeError("text is required");
    }
    if (hour < 0 || hour > 23) {
      throw new RangeError("hour must be 0-23");
    }
    const message = strategy.format(user, text);
    const config = Config.getInstance();
    if (type === "sms") {
      if (hour >= config.quietStart || hour < config.quietEnd) {
        this.heldMessages.push(message);
        this.heldTypes.push("sms");
        return false;
      }
      this.sentMessages.push(message);
      this.cost = this.cost + 5;
      return true;
    } else if (type === "push") {
      if (hour >= config.quietStart || hour < config.quietEnd) {
        this.heldMessages.push(message);
        this.heldTypes.push("push");
        return false;
      }
      this.sentMessages.push(message);
      this.cost = this.cost + 1;
      return true;
    } else {
      this.sentMessages.push(message);
      return true;
    }
  }

  /** Outside quiet hours, sends everything held, in order. Returns how many were sent. */
  releaseHeld(hour: number): number {
    if (hour < 0 || hour > 23) {
      throw new RangeError("hour must be 0-23");
    }
    const config = Config.getInstance();
    if (hour >= config.quietStart || hour < config.quietEnd) {
      return 0;
    }
    let count = 0;
    for (let i = 0; i < this.heldMessages.length; i++) {
      this.sentMessages.push(this.heldMessages[i] ?? "");
      if (this.heldTypes[i] === "sms") {
        this.cost = this.cost + 5;
      } else if (this.heldTypes[i] === "push") {
        this.cost = this.cost + 1;
      }
      count++;
    }
    this.heldMessages.length = 0;
    this.heldTypes.length = 0;
    return count;
  }

  sent(): string[] {
    return [...this.sentMessages];
  }

  held(): string[] {
    return [...this.heldMessages];
  }

  costCents(): number {
    return this.cost;
  }
}
