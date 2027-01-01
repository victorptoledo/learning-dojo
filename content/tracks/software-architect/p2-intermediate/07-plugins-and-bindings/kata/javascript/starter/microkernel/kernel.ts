/**
 * What became of a plugin: it started, its start threw, or it never started because a plugin it
 * requires is missing, failed or was skipped.
 */
export type PluginState = "started" | "failed" | "skipped";

/** Names a service and remembers its type. */
export interface ServiceKey<T> {
  readonly name: string;
  /** Exists only for the type checker. */
  readonly service?: T;
}

export function serviceKey<T>(name: string): ServiceKey<T> {
  return { name };
}

/** What the kernel offers a starting plugin: a registry of services. */
export interface KernelContext {
  provide<T>(key: ServiceKey<T>, service: T): void;
  lookup<T>(key: ServiceKey<T>): T | undefined;
}

/** An extension the kernel loads. Plugins share services, never references to each other. */
export interface Plugin {
  readonly id: string;
  /** Ids of the plugins that must start before this one. */
  readonly requires: readonly string[];
  start(context: KernelContext): void;
}

/** The core of a microkernel architecture: registers plugins and starts them. */
export class Kernel {
  register(plugin: Plugin): void {
    throw new Error("todo register the plugin");
  }

  start(): Map<string, PluginState> {
    throw new Error("todo start the plugins in dependency order");
  }

  service<T>(key: ServiceKey<T>): T | undefined {
    throw new Error("todo look the service up");
  }
}
