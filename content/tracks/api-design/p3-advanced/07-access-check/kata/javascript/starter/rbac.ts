type RoleMap = Readonly<Record<string, readonly string[]>>;

/** Roles grant permissions; a role also has every permission of the roles it inherits. */
export class Rbac {
  constructor(permissionsByRole: RoleMap, inherits: RoleMap) {
    throw new Error("todo ");
  }

  /** True if any of the roles grants the permission. */
  allows(roles: readonly string[], permission: string): boolean {
    throw new Error("todo ");
  }
}
