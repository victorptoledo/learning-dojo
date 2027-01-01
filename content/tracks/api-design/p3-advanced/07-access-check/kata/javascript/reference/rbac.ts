type RoleMap = Readonly<Record<string, readonly string[]>>;

/** Roles grant permissions; a role also has every permission of the roles it inherits. */
export class Rbac {
  readonly #effective = new Map<string, ReadonlySet<string>>();

  constructor(permissionsByRole: RoleMap, inherits: RoleMap) {
    const resolve = (role: string, path: readonly string[]): ReadonlySet<string> => {
      if (path.includes(role)) {
        throw new RangeError(`role inheritance cycle: ${[...path, role].join(" -> ")}`);
      }
      const inherited = (inherits[role] ?? []).flatMap((parent) => [...resolve(parent, [...path, role])]);
      return new Set([...(permissionsByRole[role] ?? []), ...inherited]);
    };
    for (const role of [...Object.keys(permissionsByRole), ...Object.keys(inherits)]) {
      this.#effective.set(role, resolve(role, []));
    }
  }

  /** True if any of the roles grants the permission. */
  allows(roles: readonly string[], permission: string): boolean {
    const wildcard = permission.replace(/:.*$/, ":*");
    return roles.some((role) => {
      const granted = this.#effective.get(role);
      return granted !== undefined && (granted.has(permission) || granted.has(wildcard));
    });
  }
}
