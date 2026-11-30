package notify_test

import (
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"reflect"
	"slices"
	"strings"
	"testing"

	"dojo/notify"
)

func send(t *testing.T, d *notify.Dispatcher, channel, user, text string, hour int) bool {
	t.Helper()
	sent, err := d.Send(channel, user, text, hour)
	if err != nil {
		t.Fatalf("Send(%s, %q, %d): %v", channel, text, hour, err)
	}
	return sent
}

func release(t *testing.T, d *notify.Dispatcher, hour int) int {
	t.Helper()
	n, err := d.ReleaseHeld(hour)
	if err != nil {
		t.Fatalf("ReleaseHeld(%d): %v", hour, err)
	}
	return n
}

func wantErr(t *testing.T, err error, message string) {
	t.Helper()
	if err == nil || (message != "" && err.Error() != message) {
		t.Errorf("got error %v, want %q", err, message)
	}
}

// ---- behaviour ------------------------------------------------------------------

func TestEmailIsSentAtAnyHourAndCostsNothing(t *testing.T) {
	d := notify.NewDispatcher()
	for _, hour := range []int{0, 6, 7, 21, 22, 23} {
		if !send(t, d, "email", "ana", "hello", hour) {
			t.Errorf("an email at %d:00 should go out", hour)
		}
	}
	if len(d.Sent()) != 6 || d.Sent()[0] != "EMAIL ana: hello" || d.CostCents() != 0 || len(d.Held()) != 0 {
		t.Errorf("sent %q, held %q, cost %d", d.Sent(), d.Held(), d.CostCents())
	}
}

func TestSmsIsCutAt160CharactersAndCostsFiveCents(t *testing.T) {
	d := notify.NewDispatcher()
	exact := strings.Repeat("a", 160)
	send(t, d, "sms", "bo", exact, 12)
	send(t, d, "sms", "bo", strings.Repeat("b", 161), 12)
	want := []string{"SMS bo: " + exact, "SMS bo: " + strings.Repeat("b", 157) + "..."}
	if !slices.Equal(d.Sent(), want) || d.CostCents() != 10 {
		t.Errorf("160 characters fit, 161 are cut; got %q, cost %d", d.Sent(), d.CostCents())
	}
}

func TestPushKeepsTheFirst40CharactersAndCostsOneCent(t *testing.T) {
	d := notify.NewDispatcher()
	send(t, d, "push", "cy", strings.Repeat("p", 45), 9)
	send(t, d, "push", "cy", "short", 9)
	want := []string{"PUSH cy: " + strings.Repeat("p", 40), "PUSH cy: short"}
	if !slices.Equal(d.Sent(), want) || d.CostCents() != 2 {
		t.Errorf("got %q, cost %d", d.Sent(), d.CostCents())
	}
}

func TestQuietHoursRunFrom22To7(t *testing.T) {
	d := notify.NewDispatcher()
	got := []bool{
		send(t, d, "sms", "d", "at 21", 21),
		send(t, d, "sms", "d", "at 22", 22),
		send(t, d, "push", "d", "at 0", 0),
		send(t, d, "push", "d", "at 6", 6),
		send(t, d, "push", "d", "at 7", 7),
	}
	if !slices.Equal(got, []bool{true, false, false, false, true}) {
		t.Errorf("sent flags %v", got)
	}
	if !slices.Equal(d.Sent(), []string{"SMS d: at 21", "PUSH d: at 7"}) {
		t.Errorf("sent %q", d.Sent())
	}
	if !slices.Equal(d.Held(), []string{"SMS d: at 22", "PUSH d: at 0", "PUSH d: at 6"}) {
		t.Errorf("held %q", d.Held())
	}
	if d.CostCents() != 6 {
		t.Errorf("held messages cost nothing until they are sent; cost %d", d.CostCents())
	}
}

func TestHeldMessagesGoOutInOrderOnceQuietHoursEnd(t *testing.T) {
	d := notify.NewDispatcher()
	send(t, d, "push", "e", "first", 23)
	send(t, d, "sms", "e", "second", 23)
	send(t, d, "email", "e", "third", 23)
	if release(t, d, 23) != 0 || release(t, d, 6) != 0 {
		t.Errorf("nothing is released during quiet hours")
	}
	if !slices.Equal(d.Held(), []string{"PUSH e: first", "SMS e: second"}) {
		t.Errorf("held %q", d.Held())
	}
	if n := release(t, d, 7); n != 2 {
		t.Errorf("released %d", n)
	}
	if !slices.Equal(d.Sent(), []string{"EMAIL e: third", "PUSH e: first", "SMS e: second"}) || len(d.Held()) != 0 || d.CostCents() != 6 {
		t.Errorf("sent %q, held %q, cost %d", d.Sent(), d.Held(), d.CostCents())
	}
	if n := release(t, d, 12); n != 0 {
		t.Errorf("nothing left to release, got %d", n)
	}
}

func TestBadInputIsRefusedWithItsMessage(t *testing.T) {
	d := notify.NewDispatcher()
	_, err := d.Send("fax", "f", "hi", 10)
	wantErr(t, err, "unknown channel: fax")
	_, err = d.Send("SMS", "f", "hi", 10)
	wantErr(t, err, "unknown channel: SMS")
	_, err = d.Send("sms", "f", "   ", 10)
	wantErr(t, err, "text is required")
	_, err = d.Send("fax", "f", "", 99)
	wantErr(t, err, "unknown channel: fax")
	_, err = d.Send("email", "f", "", 99)
	wantErr(t, err, "text is required")
	_, err = d.Send("email", "f", "hi", 24)
	wantErr(t, err, "hour must be 0-23")
	_, err = d.Send("email", "f", "hi", -1)
	wantErr(t, err, "")
	_, err = d.ReleaseHeld(24)
	wantErr(t, err, "")
	if len(d.Sent()) != 0 {
		t.Errorf("nothing is sent on a refusal; sent %q", d.Sent())
	}
}

func TestTheListsHandedOutAreCopies(t *testing.T) {
	d := notify.NewDispatcher()
	send(t, d, "email", "g", "one", 10)
	send(t, d, "sms", "g", "two", 23)
	d.Sent()[0] = "changed"
	d.Held()[0] = "changed"
	if d.Sent()[0] != "EMAIL g: one" || d.Held()[0] != "SMS g: two" {
		t.Errorf("sent %q, held %q", d.Sent(), d.Held())
	}
}

func TestEachChannelOwnsItsRules(t *testing.T) {
	var channels []notify.Channel
	for _, name := range []string{"email", "sms", "push"} {
		channel, err := notify.ParseChannel(name)
		if err != nil {
			t.Fatal(err)
		}
		channels = append(channels, channel)
	}
	costs := []int64{channels[0].CostCents(), channels[1].CostCents(), channels[2].CostCents()}
	waits := []bool{channels[0].WaitsForQuietHours(), channels[1].WaitsForQuietHours(), channels[2].WaitsForQuietHours()}
	if !slices.Equal(costs, []int64{0, 5, 1}) || !slices.Equal(waits, []bool{false, true, true}) {
		t.Errorf("costs %v, waits %v", costs, waits)
	}
	if got := channels[0].Format("h", "hi"); got != "EMAIL h: hi" {
		t.Errorf("email format %q", got)
	}
	if got := channels[2].Format("h", strings.Repeat("x", 41)); got != "PUSH h: "+strings.Repeat("x", 40) {
		t.Errorf("push format %q", got)
	}
	_, err := notify.ParseChannel("pigeon")
	wantErr(t, err, "unknown channel: pigeon")
}

// ---- structure ------------------------------------------------------------------

func kataFiles(t *testing.T) []string {
	t.Helper()
	files, err := filepath.Glob("*.go")
	if err != nil {
		t.Fatal(err)
	}
	return slices.DeleteFunc(files, func(file string) bool { return strings.HasSuffix(file, "_test.go") })
}

func TestStructureChannelIsASealedInterfaceWithThreeTypes(t *testing.T) {
	channel := reflect.TypeFor[notify.Channel]()
	sealer := ""
	for i := range channel.NumMethod() {
		if method := channel.Method(i); method.PkgPath != "" {
			sealer = method.Name
		}
	}
	if sealer == "" {
		t.Fatalf("Channel should have an unexported method, so only this package can implement it")
	}
	receivers := map[string]bool{}
	for _, file := range kataFiles(t) {
		for _, decl := range source(t, file).Decls {
			if fn, ok := decl.(*ast.FuncDecl); ok && fn.Recv != nil && fn.Name.Name == sealer {
				receivers[exprName(fn.Recv.List[0].Type)] = true
			}
		}
	}
	if len(receivers) != 3 {
		t.Errorf("email, sms and push: expected three types with %s(), found %v", sealer, receivers)
	}
	for _, name := range []string{"email", "sms", "push"} {
		parsed, _ := notify.ParseChannel(name)
		if kind := reflect.TypeOf(parsed).Kind(); kind != reflect.Struct {
			t.Errorf("%s should be a struct value, got a %s", name, kind)
		}
	}
}

func TestStructureTheNeedlessIndirectionIsGone(t *testing.T) {
	for _, file := range kataFiles(t) {
		tree := source(t, file)
		for _, decl := range tree.Decls {
			switch d := decl.(type) {
			case *ast.GenDecl:
				if d.Tok == token.VAR {
					t.Errorf("%s: a package-level var is global mutable state", file)
				}
				for _, spec := range d.Specs {
					if ts, ok := spec.(*ast.TypeSpec); ok {
						for _, suffix := range []string{"Factory", "Provider", "Strategy"} {
							if strings.HasSuffix(ts.Name.Name, suffix) {
								t.Errorf("remove %s: one sealed Channel replaces the chain", ts.Name.Name)
							}
						}
					}
				}
			case *ast.FuncDecl:
				if strings.Contains(d.Name.Name, "Instance") {
					t.Errorf("%s: %s is still a singleton", file, d.Name.Name)
				}
			}
		}
	}
}

func TestStructureEachChannelNameIsWrittenOnce(t *testing.T) {
	var all strings.Builder
	for _, file := range kataFiles(t) {
		raw, _ := os.ReadFile(file)
		all.Write(raw)
	}
	for _, name := range []string{"email", "sms", "push"} {
		if n := strings.Count(all.String(), `"`+name+`"`); n > 1 {
			t.Errorf(`the literal "%s" should appear at most once (in ParseChannel); found %d`, name, n)
		}
	}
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

func TestStructureFunctionsAreShortAndTheDispatcherIsSmall(t *testing.T) {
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
			if fn, ok := n.(*ast.FuncDecl); ok {
				body = fn.Body
			} else if lit, ok := n.(*ast.FuncLit); ok {
				body = lit.Body
			}
			if body != nil {
				if lines := codeLines(text, fset.Position(body.Lbrace).Line+1, fset.Position(body.Rbrace).Line-1); lines > 15 {
					t.Errorf("a function at %s has %d lines; keep each under 16", fset.Position(body.Pos()), lines)
				}
			}
			return true
		})
	}
	raw, _ := os.ReadFile("dispatcher.go")
	text := strings.Split(string(raw), "\n")
	if lines := codeLines(text, 1, len(text)); lines > 80 {
		t.Errorf("dispatcher.go has %d lines of code; keep it to 80", lines)
	}
	tree := source(t, "dispatcher.go")
	switches := count(tree, func(n ast.Node) bool {
		_, plain := n.(*ast.SwitchStmt)
		_, typed := n.(*ast.TypeSwitchStmt)
		return plain || typed
	})
	if switches > 0 {
		t.Errorf("the dispatcher should not switch on the channel")
	}
	literals := count(tree, func(n ast.Node) bool {
		bin, ok := n.(*ast.BinaryExpr)
		if !ok || (bin.Op != token.EQL && bin.Op != token.NEQ) {
			return false
		}
		for _, side := range []ast.Expr{bin.X, bin.Y} {
			if lit, ok := side.(*ast.BasicLit); ok && lit.Kind == token.STRING {
				return true
			}
		}
		return false
	})
	if literals > 0 {
		t.Errorf("the dispatcher should not compare channel names")
	}
	slicesHeld := 0
	dispatcher := reflect.TypeFor[notify.Dispatcher]()
	for i := range dispatcher.NumField() {
		if dispatcher.Field(i).Type.Kind() == reflect.Slice {
			slicesHeld++
		}
	}
	if slicesHeld > 2 {
		t.Errorf("no parallel slices: keep each held message with its channel")
	}
}
