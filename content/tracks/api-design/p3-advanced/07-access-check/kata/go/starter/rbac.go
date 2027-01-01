package access

// RBAC is role-based access control: roles grant permissions, and a role also has every permission
// of the roles it inherits.
type RBAC struct {
}

// NewRBAC returns an error when the roles inherit from each other in a cycle.
func NewRBAC(permissionsByRole, inherits map[string][]string) (*RBAC, error) {
	panic("todo ")
}

// Allows tells whether any of the roles grants the permission.
func (r *RBAC) Allows(roles []string, permission string) bool {
	panic("todo ")
}
