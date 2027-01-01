package fitness

import (
	"go/ast"
	"go/parser"
	"go/token"
	"io/fs"
	"os"
	"path"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
)

// This file reads the source files of a folder and the packages each one imports. It plays the
// part go-arch-lint or depguard plays in a real project. In Go the unit of dependency is the
// package, so the graph has one entry per package. Test files are skipped.
//
// Every use of the console, the system clock or the environment (fmt.Print, time.Now, log, os)
// shows up as one extra name: "ambient".
//
// You do not need to change this file.

// Graph maps the import path of a package to the import paths it uses, sorted.
type Graph map[string][]string

// TypeCount counts the types a package declares, and how many of them are interfaces.
type TypeCount struct{ Interfaces, Types int }

// Scan returns every package under root, for example "dojo/shop", with everything it imports.
// It panics when the source cannot be read.
func Scan(root string) Graph {
	graph := Graph{}
	for name, files := range sources(root) {
		graph[name] = []string{}
		for _, file := range files {
			for _, spec := range file.Imports {
				used, _ := strconv.Unquote(spec.Path.Value)
				graph[name] = append(graph[name], used)
			}
			if usesAmbient(file) {
				graph[name] = append(graph[name], "ambient")
			}
		}
		slices.Sort(graph[name])
		graph[name] = slices.Compact(graph[name])
	}
	return graph
}

// ScanTypes counts the types of every package under root that declares at least one.
func ScanTypes(root string) map[string]TypeCount {
	counts := map[string]TypeCount{}
	for name, files := range sources(root) {
		for _, file := range files {
			for _, decl := range file.Decls {
				block, ok := decl.(*ast.GenDecl)
				if !ok || block.Tok != token.TYPE {
					continue
				}
				for _, spec := range block.Specs {
					count := counts[name]
					count.Types++
					if _, ok := spec.(*ast.TypeSpec).Type.(*ast.InterfaceType); ok {
						count.Interfaces++
					}
					counts[name] = count
				}
			}
		}
	}
	return counts
}

// ComponentOf returns the component of a package: its first folder under root. The component of
// "dojo/shop/orders/store" under "dojo/shop" is "dojo/shop/orders"; the root is its own component.
func ComponentOf(pkg, root string) string {
	rest, ok := strings.CutPrefix(pkg, root+"/")
	if !ok {
		return pkg
	}
	first, _, _ := strings.Cut(rest, "/")
	return root + "/" + first
}

// Components groups the scanned packages by component: every component, with the other
// components its packages use.
func Components(graph Graph, root string) Graph {
	groups := Graph{}
	for pkg, uses := range graph {
		here := ComponentOf(pkg, root)
		targets := groups[here]
		if targets == nil {
			targets = []string{}
		}
		for _, used := range uses {
			if _, scanned := graph[used]; scanned && ComponentOf(used, root) != here {
				targets = append(targets, ComponentOf(used, root))
			}
		}
		slices.Sort(targets)
		groups[here] = slices.Compact(targets)
	}
	return groups
}

// sources parses the files of every package under root, keyed by import path.
func sources(root string) map[string][]*ast.File {
	module := moduleFolder()
	packages := map[string][]*ast.File{}
	folder := filepath.Join(module, strings.TrimPrefix(root, "dojo/"))
	err := filepath.WalkDir(folder, func(file string, entry fs.DirEntry, err error) error {
		if err != nil || entry.IsDir() || !strings.HasSuffix(file, ".go") || strings.HasSuffix(file, "_test.go") {
			return err
		}
		parsed, err := parser.ParseFile(token.NewFileSet(), file, nil, parser.SkipObjectResolution)
		if err != nil {
			return err
		}
		relative, err := filepath.Rel(module, filepath.Dir(file))
		name := path.Join("dojo", filepath.ToSlash(relative))
		packages[name] = append(packages[name], parsed)
		return err
	})
	if err != nil {
		panic(err)
	}
	return packages
}

// moduleFolder is the closest folder above the running test that holds a go.mod.
func moduleFolder() string {
	folder, err := os.Getwd()
	for err == nil {
		if _, missing := os.Stat(filepath.Join(folder, "go.mod")); missing == nil {
			return folder
		}
		if filepath.Dir(folder) == folder {
			break
		}
		folder = filepath.Dir(folder)
	}
	panic("fitness: no go.mod above the working folder")
}

func usesAmbient(file *ast.File) bool {
	found := false
	ast.Inspect(file, func(node ast.Node) bool {
		selector, ok := node.(*ast.SelectorExpr)
		if !ok {
			return true
		}
		if owner, ok := selector.X.(*ast.Ident); ok {
			name := selector.Sel.Name
			found = found || owner.Name == "os" || owner.Name == "log" || owner.Name == "time" && name == "Now" ||
				owner.Name == "fmt" && strings.HasPrefix(name, "Print")
		}
		return true
	})
	return found
}
