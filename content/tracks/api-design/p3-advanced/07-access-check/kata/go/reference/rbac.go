package access

import (
	"fmt"
	"slices"
	"strings"
)

// RBAC is role-based access control: roles grant permissions, and a role also has every permission
// of the roles it inherits.
type RBAC struct {
	effective map[string]map[string]bool
}

// NewRBAC returns an error when the roles inherit from each other in a cycle.
func NewRBAC(permissionsByRole, inherits map[string][]string) (*RBAC, error) {
	var resolve func(role string, path []string, into map[string]bool) error
	resolve = func(role string, path []string, into map[string]bool) error {
		if slices.Contains(path, role) {
			return fmt.Errorf("role inheritance cycle: %s -> %s", strings.Join(path, " -> "), role)
		}
		for _, permission := range permissionsByRole[role] {
			into[permission] = true
		}
		for _, parent := range inherits[role] {
			if err := resolve(parent, append(slices.Clone(path), role), into); err != nil {
				return err
			}
		}
		return nil
	}
	rbac := &RBAC{effective: map[string]map[string]bool{}}
	for _, roles := range []map[string][]string{permissionsByRole, inherits} {
		for role := range roles {
			rbac.effective[role] = map[string]bool{}
			if err := resolve(role, nil, rbac.effective[role]); err != nil {
				return nil, err
			}
		}
	}
	return rbac, nil
}

// Allows tells whether any of the roles grants the permission.
func (r *RBAC) Allows(roles []string, permission string) bool {
	kind, _, _ := strings.Cut(permission, ":")
	return slices.ContainsFunc(roles, func(role string) bool {
		return r.effective[role][permission] || r.effective[role][kind+":*"]
	})
}
