package dojo_test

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
// The grading tests use this copy, whatever happens to the one in fitness.

// gradingGraph maps the import path of a package to the import paths it uses, sorted.
type gradingGraph map[string][]string

// gradingTypes counts the types a package declares, and how many of them are interfaces.
type gradingTypes struct{ Interfaces, Types int }

// gradingScan returns every package under root, for example "dojo/shop", with everything it imports.
// It panics when the source cannot be read.
func gradingScan(root string) gradingGraph {
	graph := gradingGraph{}
	for name, files := range gradingSources(root) {
		graph[name] = []string{}
		for _, file := range files {
			for _, spec := range file.Imports {
				used, _ := strconv.Unquote(spec.Path.Value)
				graph[name] = append(graph[name], used)
			}
			if gradingUsesAmbient(file) {
				graph[name] = append(graph[name], "ambient")
			}
		}
		slices.Sort(graph[name])
		graph[name] = slices.Compact(graph[name])
	}
	return graph
}

// gradingScanTypes counts the types of every package under root that declares at least one.
func gradingScanTypes(root string) map[string]gradingTypes {
	counts := map[string]gradingTypes{}
	for name, files := range gradingSources(root) {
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

// gradingComponentOf returns the component of a package: its first folder under root. The component of
// "dojo/shop/orders/store" under "dojo/shop" is "dojo/shop/orders"; the root is its own component.
func gradingComponentOf(pkg, root string) string {
	rest, ok := strings.CutPrefix(pkg, root+"/")
	if !ok {
		return pkg
	}
	first, _, _ := strings.Cut(rest, "/")
	return root + "/" + first
}

// gradingComponents groups the scanned packages by component: every component, with the other
// components its packages use.
func gradingComponents(graph gradingGraph, root string) gradingGraph {
	groups := gradingGraph{}
	for pkg, uses := range graph {
		here := gradingComponentOf(pkg, root)
		targets := groups[here]
		if targets == nil {
			targets = []string{}
		}
		for _, used := range uses {
			if _, scanned := graph[used]; scanned && gradingComponentOf(used, root) != here {
				targets = append(targets, gradingComponentOf(used, root))
			}
		}
		slices.Sort(targets)
		groups[here] = slices.Compact(targets)
	}
	return groups
}

// gradingSources parses the files of every package under root, keyed by import path.
func gradingSources(root string) map[string][]*ast.File {
	module := gradingModuleFolder()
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

// gradingModuleFolder is the closest folder above the running test that holds a go.mod.
func gradingModuleFolder() string {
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

func gradingUsesAmbient(file *ast.File) bool {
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
