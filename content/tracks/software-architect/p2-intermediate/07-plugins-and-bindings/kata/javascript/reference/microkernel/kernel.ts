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
  readonly #plugins = new Map<string, Plugin>();
  readonly #services = new Map<ServiceKey<unknown>, unknown>();

  register(plugin: Plugin): void {
    if (this.#plugins.has(plugin.id)) throw new RangeError(`duplicate plugin id ${plugin.id}`);
    this.#plugins.set(plugin.id, plugin);
  }

  start(): Map<string, PluginState> {
    const states = new Map<string, PluginState>();
    for (const plugin of this.#order()) states.set(plugin.id, this.#run(plugin, states));
    return states;
  }

  service<T>(key: ServiceKey<T>): T | undefined {
    return this.#services.get(key) as T | undefined;
  }

  /** Works the whole order out first, so a cycle is reported before anything starts. */
  #order(): Plugin[] {
    const waiting = [...this.#plugins.values()];
    const handled = new Set<string>();
    const order: Plugin[] = [];
    while (waiting.length > 0) {
      const next = waiting.findIndex(
        ({ requires }) => requires.every((id) => handled.has(id)) || requires.some((id) => !this.#plugins.has(id)),
      );
      if (next < 0) throw new Error(`dependency cycle among ${waiting.map(({ id }) => id).join(", ")}`);
      for (const plugin of waiting.splice(next, 1)) {
        handled.add(plugin.id);
        order.push(plugin);
      }
    }
    return order;
  }

  #run(plugin: Plugin, states: ReadonlyMap<string, PluginState>): PluginState {
    if (plugin.requires.some((id) => states.get(id) !== "started")) return "skipped";
    const services = this.#services;
    const provided = new Map<ServiceKey<unknown>, unknown>();
    const context: KernelContext = {
      provide(key, service) {
        if (services.has(key) || provided.has(key)) throw new Error(`${key.name} is already provided`);
        provided.set(key, service);
      },
      lookup: <T>(key: ServiceKey<T>) => (provided.get(key) ?? services.get(key)) as T | undefined,
    };
    try {
      plugin.start(context);
    } catch {
      return "failed";
    }
    for (const [key, service] of provided) services.set(key, service);
    return "started";
  }
}
