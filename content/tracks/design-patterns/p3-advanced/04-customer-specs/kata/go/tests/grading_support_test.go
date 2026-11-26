package customers_test

import (
	"go/ast"
	"go/parser"
	"go/token"
	"testing"
)

// source parses one file of the kata (the tests run in the package folder).
func source(t *testing.T, file string) *ast.File {
	t.Helper()
	parsed, err := parser.ParseFile(token.NewFileSet(), file, nil, parser.SkipObjectResolution)
	if err != nil {
		t.Fatalf("cannot read %s: keep the code where README.md says (%v)", file, err)
	}
	return parsed
}

// structFields are the type names of the fields of struct `name` in file, as written.
func structFields(t *testing.T, file *ast.File, name string) []string {
	t.Helper()
	var fields []string
	found := false
	ast.Inspect(file, func(node ast.Node) bool {
		spec, ok := node.(*ast.TypeSpec)
		if !ok || spec.Name.Name != name {
			return true
		}
		found = true
		if st, ok := spec.Type.(*ast.StructType); ok {
			for _, field := range st.Fields.List {
				for range max(1, len(field.Names)) {
					fields = append(fields, exprName(field.Type))
				}
			}
		}
		return false
	})
	if !found {
		t.Fatalf("expected a type named %s", name)
	}
	return fields
}

// calls lists every call in node as "pkg.Func", "recv.Method" or "Func".
func calls(node ast.Node) []string {
	var names []string
	ast.Inspect(node, func(n ast.Node) bool {
		if call, ok := n.(*ast.CallExpr); ok {
			names = append(names, exprName(call.Fun))
		}
		return true
	})
	return names
}

// count is how many nodes under root satisfy match.
func count(root ast.Node, match func(ast.Node) bool) int {
	found := 0
	ast.Inspect(root, func(n ast.Node) bool {
		if n != nil && match(n) {
			found++
		}
		return true
	})
	return found
}

func exprName(expr ast.Expr) string {
	switch e := expr.(type) {
	case *ast.Ident:
		return e.Name
	case *ast.SelectorExpr:
		return exprName(e.X) + "." + e.Sel.Name
	case *ast.StarExpr:
		return "*" + exprName(e.X)
	case *ast.ParenExpr:
		return exprName(e.X)
	case *ast.CompositeLit:
		return exprName(e.Type)
	case *ast.IndexExpr:
		return exprName(e.X)
	default:
		return ""
	}
}

func contains(items []string, wanted string) bool {
	for _, item := range items {
		if item == wanted {
			return true
		}
	}
	return false
}
