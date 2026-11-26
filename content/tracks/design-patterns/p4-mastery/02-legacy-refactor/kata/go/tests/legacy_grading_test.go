package library_test

import (
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
	"time"

	"dojo/library"
)

var gradingDay = time.Date(2026, 2, 2, 0, 0, 0, 0, time.UTC)

func days(n int) time.Time { return gradingDay.AddDate(0, 0, n) }

func gradingLibrary(t *testing.T) *library.LibraryService {
	t.Helper()
	lib := library.NewLibraryService()
	for i := 1; i <= 12; i++ {
		if err := lib.AddBook("b"+strconv.Itoa(i), "Book "+strconv.Itoa(i)); err != nil {
			t.Fatal(err)
		}
	}
	for _, m := range [][2]string{{"sam", "student"}, {"pat", "staff"}, {"gus", "guest"}} {
		if err := lib.AddMember(m[0], m[1]); err != nil {
			t.Fatal(err)
		}
	}
	return lib
}

func wantError(t *testing.T, err error, message string) {
	t.Helper()
	if err == nil || err.Error() != message {
		t.Errorf("got error %v, want %q", err, message)
	}
}

func borrow(t *testing.T, lib *library.LibraryService, member, isbn string) time.Time {
	t.Helper()
	due, err := lib.Borrow(member, isbn, gradingDay)
	if err != nil {
		t.Fatalf("Borrow(%s, %s): %v", member, isbn, err)
	}
	return due
}

func giveBack(t *testing.T, lib *library.LibraryService, member, isbn string, on time.Time) int64 {
	t.Helper()
	fee, err := lib.GiveBack(member, isbn, on)
	if err != nil {
		t.Fatalf("GiveBack(%s, %s): %v", member, isbn, err)
	}
	return fee
}

func fines(t *testing.T, lib *library.LibraryService, member string) int64 {
	t.Helper()
	owed, err := lib.Fines(member)
	if err != nil {
		t.Fatal(err)
	}
	return owed
}

func TestRegistrationIsValidatedAsBefore(t *testing.T) {
	lib := gradingLibrary(t)
	wantError(t, lib.AddBook("b1", "Again"), "book exists: b1")
	wantError(t, lib.AddBook(" ", "X"), "isbn is required")
	wantError(t, lib.AddBook("b99", ""), "title is required")
	wantError(t, lib.AddMember("al", "alien"), "unknown member type: alien")
	wantError(t, lib.AddMember("sam", "guest"), "member exists: sam")
	wantError(t, lib.AddMember("", "guest"), "member id is required")
}

func TestLoanLimitsAndPeriodsPerType(t *testing.T) {
	lib := gradingLibrary(t)
	for i := 1; i <= 3; i++ {
		borrow(t, lib, "sam", "b"+strconv.Itoa(i))
	}
	_, err := lib.Borrow("sam", "b4", gradingDay)
	wantError(t, err, "loan limit reached: sam")
	borrow(t, lib, "gus", "b4")
	_, err = lib.Borrow("gus", "b5", gradingDay)
	wantError(t, err, "loan limit reached: gus")
	for i := 5; i <= 12; i++ {
		if due := borrow(t, lib, "pat", "b"+strconv.Itoa(i)); !due.Equal(days(28)) {
			t.Errorf("staff due %v", due)
		}
	}
	_, err = lib.Borrow("pat", "b1", gradingDay)
	wantError(t, err, "already on loan: b1")
	_, err = lib.Borrow("zed", "b1", gradingDay)
	wantError(t, err, "unknown member: zed")
	_, err = lib.Borrow("pat", "b77", gradingDay)
	wantError(t, err, "unknown book: b77")
}

func TestFeesByTypeWithTheStudentCap(t *testing.T) {
	lib := gradingLibrary(t)
	borrow(t, lib, "sam", "b1")
	if fee := giveBack(t, lib, "sam", "b1", days(14+80)); fee != 500 {
		t.Errorf("student fee %d, want the 500 cap", fee)
	}
	borrow(t, lib, "pat", "b2")
	if fee := giveBack(t, lib, "pat", "b2", days(300)); fee != 0 {
		t.Errorf("staff fee %d", fee)
	}
	borrow(t, lib, "gus", "b3")
	if fee := giveBack(t, lib, "gus", "b3", days(7)); fee != 0 {
		t.Errorf("on-time fee %d", fee)
	}
	borrow(t, lib, "gus", "b3")
	if fee := giveBack(t, lib, "gus", "b3", days(27)); fee != 1000 {
		t.Errorf("guest fee %d", fee)
	}
	if owed := fines(t, lib, "gus"); owed != 1000 {
		t.Errorf("fines %d", owed)
	}
	if last := lib.Outbox()[len(lib.Outbox())-1]; last != `gus: "Book 3" was 20 days late, fee 10.00` {
		t.Errorf("last message %q", last)
	}
	_, err := lib.GiveBack("gus", "b3", gradingDay)
	wantError(t, err, "gus has not borrowed b3")
}

func TestUnpaidFinesBlockBorrowingUntilPaid(t *testing.T) {
	lib := gradingLibrary(t)
	borrow(t, lib, "gus", "b1")
	giveBack(t, lib, "gus", "b1", days(18))
	if owed := fines(t, lib, "gus"); owed != 550 {
		t.Errorf("fines %d", owed)
	}
	_, err := lib.Borrow("gus", "b2", gradingDay)
	wantError(t, err, "unpaid fines: gus")
	wantError(t, lib.PayFine("gus", 600), "payment exceeds fines: 550")
	wantError(t, lib.PayFine("gus", 0), "payment must be positive")
	if err := lib.PayFine("gus", 50); err != nil || fines(t, lib, "gus") != 500 {
		t.Errorf("paying 50: %v", err)
	}
	if due := borrow(t, lib, "gus", "b2"); !due.Equal(days(7)) {
		t.Errorf("exactly 5.00 owed still allows a loan; due %v", due)
	}
	_, err = lib.Fines("nobody")
	wantError(t, err, "unknown member: nobody")
}

func TestTheOverdueReportIsSortedByMemberThenIsbn(t *testing.T) {
	lib := gradingLibrary(t)
	borrow(t, lib, "pat", "b9")
	borrow(t, lib, "sam", "b2")
	borrow(t, lib, "sam", "b1")
	borrow(t, lib, "gus", "b5")
	want := "Overdue on 2026-03-04:\n- gus Book 5 (23 days)\n- pat Book 9 (2 days)\n- sam Book 1 (16 days)\n- sam Book 2 (16 days)"
	if got := lib.OverdueReport(days(30)); got != want {
		t.Errorf("report %q", got)
	}
	if got := lib.OverdueReport(days(7)); got != "Nothing overdue" {
		t.Errorf("report %q", got)
	}
}

func TestMemberTypesAreATypeNotStrings(t *testing.T) {
	types := library.MemberTypes()
	if len(types) != 3 || types[0] != library.Student || types[1] != library.Staff || types[2] != library.Guest {
		t.Fatalf("MemberTypes() = %v", types)
	}
	if got, err := library.ParseMemberType("staff"); err != nil || got != library.Staff {
		t.Errorf("parse staff: %v, %v", got, err)
	}
	checks := []struct {
		name      string
		got, want int64
	}{
		{"student max loans", int64(library.Student.MaxLoans()), 3},
		{"staff loan days", int64(library.Staff.LoanDays()), 28},
		{"student fee for 51 days", library.Student.LateFeeCents(51), 500},
		{"guest fee for 7 days", library.Guest.LateFeeCents(7), 350},
	}
	for _, c := range checks {
		if c.got != c.want {
			t.Errorf("%s: %d, want %d", c.name, c.got, c.want)
		}
	}
	if _, err := library.ParseMemberType("Student "); err == nil {
		t.Errorf(`"Student " should not parse`)
	}
}

// ---- structure ------------------------------------------------------------------

func kataFiles(t *testing.T) []string {
	t.Helper()
	files, err := filepath.Glob("*.go")
	if err != nil {
		t.Fatal(err)
	}
	var out []string
	for _, file := range files {
		if !strings.HasSuffix(file, "_test.go") {
			out = append(out, file)
		}
	}
	return out
}

// codeLines counts the lines from first to last that hold code (not blank, not only a comment).
func codeLines(text []string, first, last int) int {
	lines := 0
	for i := first; i <= last && i <= len(text); i++ {
		line := strings.TrimSpace(text[i-1])
		if line != "" && !strings.HasPrefix(line, "//") {
			lines++
		}
	}
	return lines
}

func TestStructureTheMemberTypeIsSpelledOnce(t *testing.T) {
	mentions := 0
	for _, file := range kataFiles(t) {
		raw, _ := os.ReadFile(file)
		mentions += strings.Count(string(raw), `"student"`)
	}
	if mentions > 1 {
		t.Errorf(`the text "student" should appear at most once (in the type's table); found %d`, mentions)
	}
}

func TestStructureNoLongFunctionsAndNoPrimitiveObsession(t *testing.T) {
	for _, file := range kataFiles(t) {
		raw, _ := os.ReadFile(file)
		text := strings.Split(string(raw), "\n")
		fset := token.NewFileSet()
		tree, err := parser.ParseFile(fset, file, raw, parser.SkipObjectResolution)
		if err != nil {
			t.Fatal(err)
		}
		ast.Inspect(tree, func(n ast.Node) bool {
			var body *ast.BlockStmt
			switch fn := n.(type) {
			case *ast.FuncDecl:
				body = fn.Body
			case *ast.FuncLit:
				body = fn.Body
			case *ast.ArrayType:
				if fn.Len != nil {
					t.Errorf("%s: replace fixed-size arrays used as records with structs", fset.Position(fn.Pos()))
				}
			case *ast.InterfaceType:
				if len(fn.Methods.List) == 0 {
					t.Errorf("%s: no interface{} values", fset.Position(fn.Pos()))
				}
			case *ast.Ident:
				if fn.Name == "any" {
					t.Errorf("%s: no any values: use real types", fset.Position(fn.Pos()))
				}
			case *ast.TypeAssertExpr:
				t.Errorf("%s: no type assertions", fset.Position(fn.Pos()))
			}
			if body != nil {
				if lines := codeLines(text, fset.Position(body.Lbrace).Line+1, fset.Position(body.Rbrace).Line-1); lines > 15 {
					t.Errorf("a function at %s has %d lines; keep each under 16", fset.Position(body.Pos()), lines)
				}
			}
			return true
		})
	}
	raw, _ := os.ReadFile("library.go")
	text := strings.Split(string(raw), "\n")
	if lines := codeLines(text, 1, len(text)); lines > 140 {
		t.Errorf("library.go still has %d lines; move rules out of it (at most 140)", lines)
	}
	if strings.Contains(string(raw), "%02d") {
		t.Errorf("library.go should not format money itself")
	}
	tree := source(t, "library.go")
	literals := count(tree, func(n ast.Node) bool {
		bin, ok := n.(*ast.BinaryExpr)
		if !ok || (bin.Op != token.EQL && bin.Op != token.NEQ) {
			return false
		}
		_, left := bin.X.(*ast.BasicLit)
		_, right := bin.Y.(*ast.BasicLit)
		return (left && bin.X.(*ast.BasicLit).Kind == token.STRING) || (right && bin.Y.(*ast.BasicLit).Kind == token.STRING)
	})
	cases := countStringCases(tree)
	if literals+cases > 0 {
		t.Errorf("library.go should not compare strings to literals (found %d)", literals+cases)
	}
}

// countStringCases counts switch cases that match string literals.
func countStringCases(tree *ast.File) int {
	return count(tree, func(n ast.Node) bool {
		clause, ok := n.(*ast.CaseClause)
		if !ok {
			return false
		}
		for _, expr := range clause.List {
			if lit, ok := expr.(*ast.BasicLit); ok && lit.Kind == token.STRING {
				return true
			}
		}
		return false
	})
}
