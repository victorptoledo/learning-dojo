package sheet_test

import (
	"reflect"
	"slices"
	"strconv"
	"testing"

	"dojo/sheet"
)

// tsv is a format the grader invents: every report must write through it unchanged.
type tsv struct{}

func (tsv) Table(header []string, rows [][]string) string {
	out := ""
	for _, cells := range append([][]string{header}, rows...) {
		for i, cell := range cells {
			if i > 0 {
				out += "\t"
			}
			out += cell
		}
		out += "\n"
	}
	return out
}

func zero(string) float64 { return 0 }

func mustParse(t *testing.T, text string) sheet.Expr {
	t.Helper()
	expr, err := sheet.Parse(text)
	if err != nil {
		t.Fatalf("Parse(%q): %v", text, err)
	}
	return expr
}

func mustRange(t *testing.T, text string) sheet.Range {
	t.Helper()
	r, err := sheet.ParseRange(text)
	if err != nil {
		t.Fatalf("ParseRange(%q): %v", text, err)
	}
	return r
}

func set(t *testing.T, s *sheet.Sheet, name, input string) []string {
	t.Helper()
	changed, err := s.Set(name, input)
	if err != nil {
		t.Fatalf("Set(%q, %q): %v", name, input, err)
	}
	return changed
}

func sample(t *testing.T) *sheet.Sheet {
	s := sheet.New()
	set(t, s, "A1", "2")
	set(t, s, "B1", "=A1*3")
	set(t, s, "A2", "2.5")
	return s
}

func sorted(names []string) []string { return slices.Sorted(slices.Values(names)) }

func equal(t *testing.T, got, want any, what string) {
	t.Helper()
	if !reflect.DeepEqual(got, want) {
		t.Errorf("%s = %#v, want %#v", what, got, want)
	}
}

func TestFormulasFollowPrecedenceAndParentheses(t *testing.T) {
	for text, want := range map[string]float64{"1+2*3": 7, "(1+2)*3": 9, "10-4-3": 3, "8/4/2": 1, " 2 * ( 3 + 4 ) ": 14, "2.5*2": 5} {
		equal(t, mustParse(t, text).Eval(zero), want, text)
	}
}

func TestFormulasReadCellsAndSums(t *testing.T) {
	values := map[string]float64{"A1": 1, "B1": 2, "C1": 3, "B2": 4, "C2": 5}
	expr := mustParse(t, "A1+SUM(B1:C2)*2")
	equal(t, expr.Eval(func(name string) float64 { return values[name] }), 29.0, "A1+SUM(B1:C2)*2")
	equal(t, sorted(expr.Refs()), []string{"A1", "B1", "B2", "C1", "C2"}, "Refs()")
	if refs := mustParse(t, "1+2").Refs(); len(refs) != 0 {
		t.Errorf("Refs() of 1+2 = %v, want none", refs)
	}
}

func TestBadFormulasAreRejected(t *testing.T) {
	for _, bad := range []string{"", "1+", "(1", "1)", "A0", "a1", "AA1", "A100", "SUM(A1)", "SUM(B2:A1)", "1 2", "1.", "2*/3"} {
		if _, err := sheet.Parse(bad); err == nil {
			t.Errorf("Parse(%q) should fail", bad)
		}
	}
}

func TestStructureEachKindOfExpressionIsItsOwnType(t *testing.T) {
	kinds := map[reflect.Type]bool{}
	for _, text := range []string{"1", "A1", "1+2", "SUM(A1:A2)"} {
		kinds[reflect.TypeOf(mustParse(t, text))] = true
	}
	if len(kinds) != 4 {
		t.Errorf("a number, a reference, an operation and a SUM should be four types implementing Expr, got %d", len(kinds))
	}
}

func TestRangesWalkRowByRow(t *testing.T) {
	equal(t, slices.Collect(mustRange(t, "A1:C2").All()), []string{"A1", "B1", "C1", "A2", "B2", "C2"}, "A1:C2")
	equal(t, slices.Collect(mustRange(t, "B3:B3").All()), []string{"B3"}, "B3:B3")
	equal(t, len(slices.Collect(mustRange(t, "A1:Z99").All())), 26*99, "len(A1:Z99)")
	r := mustRange(t, "A1:B1")
	first := []string{}
	for name := range r.All() {
		first = append(first, name)
		break
	}
	equal(t, first, []string{"A1"}, "stopping after one cell")
	equal(t, slices.Collect(r.All()), []string{"A1", "B1"}, "a second walk of the same range")
}

func TestBadRangesAreRejected(t *testing.T) {
	for _, bad := range []string{"C2:A1", "A2:A1", "A1", "A1:", "a1:b2", "A0:B1", "A1:B100"} {
		if _, err := sheet.ParseRange(bad); err == nil {
			t.Errorf("ParseRange(%q) should fail", bad)
		}
	}
}

func TestStructureARangeComputesItsCellsAsItGoes(t *testing.T) {
	rt := reflect.TypeFor[sheet.Range]()
	if rt.Kind() != reflect.Struct {
		t.Fatalf("Range should be a struct, got %s", rt.Kind())
	}
	for field := range rt.Fields() {
		switch field.Type.Kind() {
		case reflect.Slice, reflect.Map, reflect.Array, reflect.Chan, reflect.Pointer:
			t.Errorf("Range should not store the list of its cells: field %s", field.Name)
		}
	}
}

func TestFormulasFollowTheirInputs(t *testing.T) {
	s := sheet.New()
	set(t, s, "A1", "2")
	set(t, s, "B1", "=A1*3")
	equal(t, s.Value("B1"), 6.0, "B1")
	set(t, s, "A1", "5")
	equal(t, s.Value("B1"), 15.0, "B1 after A1 = 5")
	set(t, s, "C1", "=B1+A1")
	equal(t, s.Value("C1"), 20.0, "C1")
	set(t, s, "A2", "-3.5")
	equal(t, s.Value("A2"), -3.5, "A2")
	equal(t, s.Input("B1"), "=A1*3", "Input(B1)")
	equal(t, s.Value("Z9"), 0.0, "Z9")
	equal(t, s.Input("Z9"), "", "Input(Z9)")
}

func TestSetReturnsTheChangedCellsInDependencyOrder(t *testing.T) {
	s := sheet.New()
	set(t, s, "A1", "1")
	set(t, s, "B1", "=A1+1")
	set(t, s, "C1", "=A1*2")
	set(t, s, "D1", "=B1+C1")
	set(t, s, "E1", "=A1*0")
	changed := set(t, s, "A1", "2")
	equal(t, sorted(changed), []string{"A1", "B1", "C1", "D1"}, "changed cells (E1 stays 0)")
	if len(changed) == 4 && (changed[0] != "A1" || changed[3] != "D1") {
		t.Errorf("changed = %v: A1 should come first and D1 last", changed)
	}
	equal(t, s.Value("D1"), 7.0, "D1")
	equal(t, set(t, s, "A1", "2"), []string{}, "changed cells when nothing changes")
	equal(t, set(t, s, "F1", "=1+1"), []string{"F1"}, "a new cell")
}

func TestClearingACellUpdatesItsDependents(t *testing.T) {
	s := sheet.New()
	set(t, s, "A1", "4")
	set(t, s, "B1", "=A1+1")
	equal(t, set(t, s, "A1", ""), []string{"A1", "B1"}, "changed cells")
	equal(t, s.Value("B1"), 1.0, "B1")
	equal(t, s.Input("A1"), "", "Input(A1)")
}

func TestCyclesAreRefusedAndChangeNothing(t *testing.T) {
	s := sheet.New()
	set(t, s, "A1", "1")
	set(t, s, "B1", "=A1+1")
	if _, err := s.Set("A1", "=B1"); err == nil {
		t.Error("A1 = B1 makes a cycle and should fail")
	}
	equal(t, s.Input("A1"), "1", "Input(A1)")
	equal(t, s.Value("B1"), 2.0, "B1")
	if _, err := s.Set("C1", "=C1"); err == nil {
		t.Error("C1 = C1 should fail")
	}
	equal(t, s.Input("C1"), "", "Input(C1)")
	if _, err := s.Set("D1", "=SUM(A1:E1)"); err == nil {
		t.Error("D1 = SUM(A1:E1) includes D1 and should fail")
	}
	equal(t, set(t, s, "D1", "=SUM(A1:C1)"), []string{"D1"}, "changed cells")
	equal(t, s.Value("D1"), 3.0, "D1")
}

func TestBadInputsAreRejected(t *testing.T) {
	s := sheet.New()
	set(t, s, "A1", "1")
	for _, c := range [][2]string{{"A1", "abc"}, {"A1", "=1+"}, {"a1", "1"}, {"A1", "1e3"}} {
		if _, err := s.Set(c[0], c[1]); err == nil {
			t.Errorf("Set(%q, %q) should fail", c[0], c[1])
		}
	}
	equal(t, s.Input("A1"), "1", "Input(A1)")
}

func TestStructureCellsDoNotKnowEachOther(t *testing.T) {
	ct := reflect.TypeFor[sheet.Cell]()
	for field := range ct.Fields() {
		ft := field.Type
		if ft.Kind() == reflect.Pointer {
			ft = ft.Elem()
		}
		switch {
		case ft == ct, ft == reflect.TypeFor[sheet.Sheet](), ft.Kind() == reflect.Slice, ft.Kind() == reflect.Map, ft.Kind() == reflect.Array:
			t.Errorf("a Cell talks to other cells only through the Sheet, so it should not hold them: field %s", field.Name)
		}
	}
}

func TestSnapshotsRestoreValuesInputsAndStyles(t *testing.T) {
	s := sample(t)
	_ = s.SetStyle("A1", true, "red")
	red := s.StyleOf("A1")
	snapshot := s.Save()
	set(t, s, "A1", "10")
	set(t, s, "C1", "=B1")
	_ = s.SetStyle("A1", false, "blue")
	equal(t, s.Value("C1"), 30.0, "C1")
	s.Restore(snapshot)
	equal(t, s.Value("B1"), 6.0, "B1 after restore")
	equal(t, s.Input("A1"), "2", "Input(A1) after restore")
	equal(t, s.Input("C1"), "", "Input(C1) after restore")
	equal(t, s.Value("C1"), 0.0, "C1 after restore")
	if s.StyleOf("A1") != red {
		t.Error("the restored style should be the same shared *Style")
	}
	set(t, s, "A1", "4")
	equal(t, s.Value("B1"), 12.0, "after a restore the formulas still follow their inputs")
	s.Restore(snapshot)
	equal(t, s.Value("B1"), 6.0, "a snapshot does not change after it is taken")
}

func TestStructureASnapshotIsOpaque(t *testing.T) {
	st := reflect.TypeFor[sheet.Snapshot]()
	for field := range st.Fields() {
		if field.IsExported() {
			t.Errorf("only the Sheet may read a Snapshot: field %s is exported", field.Name)
		}
	}
	if n := reflect.TypeFor[*sheet.Snapshot]().NumMethod(); n != 0 {
		t.Errorf("only the Sheet may read a Snapshot: it has %d exported methods", n)
	}
}

func TestStylesAreSharedBetweenCellsThatLookTheSame(t *testing.T) {
	s := sheet.New()
	equal(t, s.DistinctStyles(), 1, "DistinctStyles() of a new sheet")
	if s.StyleOf("A1") != s.StyleOf("B2") {
		t.Error("unstyled cells should share the plain style")
	}
	if s.StyleOf("A1").Bold() || s.StyleOf("A1").Color() != "black" {
		t.Error("the plain style is not bold and black")
	}
	for name := range mustRange(t, "A1:Z99").All() {
		row, _ := strconv.Atoi(name[1:])
		_ = s.SetStyle(name, row%2 == 0, "red")
	}
	equal(t, s.DistinctStyles(), 3, "DistinctStyles()")
	if s.StyleOf("A2") != s.StyleOf("Z98") || s.StyleOf("A1") != s.StyleOf("Q37") {
		t.Error("cells that look the same should share one *Style")
	}
	if s.StyleOf("A1") == s.StyleOf("A2") {
		t.Error("cells that look different should not share a style")
	}
	equal(t, s.StyleOf("A1").Color(), "red", "Color()")
	equal(t, s.StyleOf("A1").Bold(), false, "Bold()")
}

func TestStructureAStyleCannotChange(t *testing.T) {
	for field := range reflect.TypeFor[sheet.Style]().Fields() {
		if field.IsExported() {
			t.Errorf("Style is shared, so its fields must not be exported: %s", field.Name)
		}
	}
	for method := range reflect.TypeFor[*sheet.Style]().Methods() {
		if method.Type.NumIn() > 1 {
			t.Errorf("Style is shared, so it should have no setter: %s", method.Name)
		}
	}
}

func TestReportsInCSVAndMarkdown(t *testing.T) {
	s := sample(t)
	r := mustRange(t, "A1:B2")
	equal(t, sheet.NewValuesReport(sheet.CSV{}).Render(s, r), "#,A,B\n1,2,6\n2,2.5,0\n", "values as CSV")
	equal(t, sheet.NewValuesReport(sheet.Markdown{}).Render(s, r), "| # | A | B |\n| --- | --- | --- |\n| 1 | 2 | 6 |\n| 2 | 2.5 | 0 |\n", "values as Markdown")
	equal(t, sheet.NewFormulasReport(sheet.CSV{}).Render(s, r), "#,A,B\n1,2,=A1*3\n2,2.5,\n", "formulas as CSV")
	equal(t, sheet.NewValuesReport(sheet.CSV{}).Render(s, mustRange(t, "B1:C1")), "#,B,C\n1,6,0\n", "B1:C1")
}

func TestFormatsEscapeWhatNeedsIt(t *testing.T) {
	equal(t, sheet.CSV{}.Table([]string{"a", "b,c"}, [][]string{{`x"y`, "z"}, {"1\n2", ""}}), "a,\"b,c\"\n\"x\"\"y\",z\n\"1\n2\",\n", "CSV")
	equal(t, sheet.Markdown{}.Table([]string{"a|b"}, [][]string{{"c"}}), "| a\\|b |\n| --- |\n| c |\n", "Markdown")
}

func TestANewFormatWorksWithEveryReport(t *testing.T) {
	s := sample(t)
	r := mustRange(t, "A1:B1")
	equal(t, sheet.NewValuesReport(tsv{}).Render(s, r), "#\tA\tB\n1\t2\t6\n", "values as TSV")
	equal(t, sheet.NewFormulasReport(tsv{}).Render(s, r), "#\tA\tB\n1\t2\t=A1*3\n", "formulas as TSV")
}

func TestStructureReportsHoldAFormat(t *testing.T) {
	values := reflect.TypeOf(sheet.NewValuesReport(sheet.CSV{}))
	formulas := reflect.TypeOf(sheet.NewFormulasReport(sheet.CSV{}))
	if values != formulas {
		t.Fatalf("both constructors should return the same Report type, got %v and %v", values, formulas)
	}
	rt := values
	if rt.Kind() == reflect.Pointer {
		rt = rt.Elem()
	}
	format := reflect.TypeFor[sheet.Format]()
	found := false
	for field := range rt.Fields() {
		if field.Type == format {
			found = true
		}
	}
	if !found {
		t.Error("the Report should hold the Format it writes through as a field of type Format")
	}
}
