package school_test

import (
	"errors"
	"go/ast"
	"io/fs"
	"math"
	"path/filepath"
	"reflect"
	"slices"
	"strconv"
	"strings"
	"testing"

	"dojo/school"
	"dojo/school/adapters"
	"dojo/school/domain"
	"dojo/school/legacy"
)

type world struct {
	students   *adapters.InMemoryStudents
	enrolments *adapters.InMemoryEnrolments
	grades     map[string][]domain.Grade
	mails      []string
	service    *domain.EnrolmentService
}

func newWorld() *world {
	w := &world{students: adapters.NewInMemoryStudents(), enrolments: adapters.NewInMemoryEnrolments(), grades: map[string][]domain.Grade{}}
	transcripts := domain.TranscriptsFunc(func(id string) []domain.Grade { return w.grades[id] })
	notifier := domain.NotifierFunc(func(s domain.Student, message string) { w.mails = append(w.mails, s.Name+": "+message) })
	w.service = domain.NewEnrolmentService(w.students, w.enrolments, transcripts, notifier)
	return w
}

func (w *world) student(t *testing.T, id string, credits int) {
	t.Helper()
	if err := w.students.Add(domain.Student{ID: id, Name: "name-" + id, Credits: credits}); err != nil {
		t.Fatal(err)
	}
}

func (w *world) enrol(t *testing.T, id string, course domain.Course) string {
	t.Helper()
	answer, err := w.service.Enrol(id, course)
	if err != nil {
		t.Fatalf("Enrol(%s, %s): %v", id, course.Code, err)
	}
	return answer
}

func mustCourse(t *testing.T, code string, capacity, minCredits int, prerequisite string) domain.Course {
	t.Helper()
	course, err := domain.NewCourse(code, capacity, minCredits, prerequisite)
	if err != nil {
		t.Fatal(err)
	}
	return course
}

func algebra(t *testing.T) domain.Course { return mustCourse(t, "MATH201", 2, 20, "MATH101") }
func art(t *testing.T) domain.Course { return mustCourse(t, "ART100", 30, 0, "") }

func applicant(credits int, transcript []domain.Grade, courses []string) domain.Applicant {
	return domain.Applicant{Student: domain.Student{ID: "x", Name: "X", Credits: credits}, Transcript: transcript, Enrolments: courses}
}

// ---- the use case ---------------------------------------------------------------

func TestAStudentWhoMeetsEveryRuleIsEnrolledAndTold(t *testing.T) {
	w := newWorld()
	w.student(t, "s1", 30)
	w.grades["s1"] = []domain.Grade{{Course: "MATH101", Points: 3.3}}
	if got := w.enrol(t, "s1", algebra(t)); got != "enrolled" {
		t.Errorf("got %q", got)
	}
	if got := w.enrolments.CoursesOf("s1"); !slices.Equal(got, []string{"MATH201"}) {
		t.Errorf("enrolments %v", got)
	}
	if !slices.Equal(w.mails, []string{"name-s1: enrolled in MATH201"}) {
		t.Errorf("mails %v", w.mails)
	}
}

func TestAnUnknownStudentIsAnError(t *testing.T) {
	_, err := newWorld().service.Enrol("ghost", art(t))
	if !errors.Is(err, domain.ErrUnknownStudent) || err.Error() != "unknown student: ghost" {
		t.Errorf("got %v, want unknown student: ghost wrapping ErrUnknownStudent", err)
	}
}

func TestRefusalsComeInTheOrderOfTheRules(t *testing.T) {
	w := newWorld()
	w.student(t, "low", 10)
	if got := w.enrol(t, "low", algebra(t)); got != "refused: needs 20 credits" {
		t.Errorf("credits are checked first: got %q", got)
	}
	w.student(t, "nopre", 20)
	if got := w.enrol(t, "nopre", algebra(t)); got != "refused: needs MATH101" {
		t.Errorf("exactly the minimum is enough credits: got %q", got)
	}
	w.student(t, "failed", 40)
	w.grades["failed"] = []domain.Grade{{Course: "MATH101", Points: 0}}
	if got := w.enrol(t, "failed", algebra(t)); got != "refused: needs MATH101" {
		t.Errorf("an F does not pass the prerequisite: got %q", got)
	}
	w.student(t, "busy", 40)
	for _, course := range []string{"A1", "A2", "A3", "A4", "A5"} {
		w.enrolments.Add("busy", course)
	}
	if got := w.enrol(t, "busy", art(t)); got != "refused: too many courses" {
		t.Errorf("got %q", got)
	}
	w.student(t, "twice", 40)
	w.enrolments.Add("twice", "ART100")
	if got := w.enrol(t, "twice", art(t)); got != "refused: already enrolled" {
		t.Errorf("got %q", got)
	}
}

func TestAFullCourseIsRefusedLast(t *testing.T) {
	w := newWorld()
	for _, id := range []string{"a", "b", "c"} {
		w.student(t, id, 40)
		w.grades[id] = []domain.Grade{{Course: "MATH101", Points: 0.7}}
	}
	got := []string{w.enrol(t, "a", algebra(t)), w.enrol(t, "b", algebra(t)), w.enrol(t, "c", algebra(t))}
	if !slices.Equal(got, []string{"enrolled", "enrolled", "refused: course full"}) {
		t.Errorf("a D- passes and the third student finds the course full; got %q", got)
	}
}

func TestARefusalRecordsNothingAndTellsNobody(t *testing.T) {
	w := newWorld()
	w.student(t, "low", 0)
	w.enrol(t, "low", algebra(t))
	if len(w.enrolments.CoursesOf("low")) != 0 || w.enrolments.CountIn("MATH201") != 0 || len(w.mails) != 0 {
		t.Errorf("a refusal left a trace: %v, %d, %v", w.enrolments.CoursesOf("low"), w.enrolments.CountIn("MATH201"), w.mails)
	}
}

func TestCoursesValidateThemselves(t *testing.T) {
	if _, err := domain.NewCourse(" ", 1, 0, ""); !errors.Is(err, domain.ErrInvalidCourse) || err.Error() != "invalid course: code is required" {
		t.Errorf("blank code gave %v", err)
	}
	if _, err := domain.NewCourse("X", 0, 0, ""); !errors.Is(err, domain.ErrInvalidCourse) {
		t.Errorf("capacity 0 gave %v", err)
	}
	if _, err := domain.NewCourse("X", 1, -1, ""); !errors.Is(err, domain.ErrInvalidCourse) {
		t.Errorf("negative credits gave %v", err)
	}
}

// ---- specifications -------------------------------------------------------------

func TestSpecificationsCombineWithAndOrAndNot(t *testing.T) {
	even := domain.Specification[int](func(n int) bool { return n%2 == 0 })
	positive := domain.Specification[int](func(n int) bool { return n > 0 })
	checks := []struct {
		name string
		got  bool
		want bool
	}{
		{"even and positive, 4", even.And(positive).IsSatisfiedBy(4), true},
		{"even and positive, -4", even.And(positive).IsSatisfiedBy(-4), false},
		{"even or positive, 3", even.Or(positive).IsSatisfiedBy(3), true},
		{"even or positive, -3", even.Or(positive).IsSatisfiedBy(-3), false},
		{"not even, 3", even.Not().IsSatisfiedBy(3), true},
		{"not even, 2", even.Not().IsSatisfiedBy(2), false},
		{"not even and not positive, -3", even.Not().And(positive.Not()).IsSatisfiedBy(-3), true},
	}
	for _, c := range checks {
		if c.got != c.want {
			t.Errorf("%s: got %v", c.name, c.got)
		}
	}
}

func TestEachRuleIsASpecificationOnItsOwn(t *testing.T) {
	transcript := []domain.Grade{{Course: "MATH101", Points: 0.7}, {Course: "PHYS101", Points: 0}}
	checks := []struct {
		name string
		got  bool
		want bool
	}{
		{"20 credits", domain.HasCredits(20).IsSatisfiedBy(applicant(20, nil, nil)), true},
		{"19 credits", domain.HasCredits(20).IsSatisfiedBy(applicant(19, nil, nil)), false},
		{"passed MATH101", domain.Passed("MATH101").IsSatisfiedBy(applicant(0, transcript, nil)), true},
		{"passed PHYS101", domain.Passed("PHYS101").IsSatisfiedBy(applicant(0, transcript, nil)), false},
		{"passed CHEM101", domain.Passed("CHEM101").IsSatisfiedBy(applicant(0, transcript, nil)), false},
		{"fewer than 2, one", domain.TakingFewerThan(2).IsSatisfiedBy(applicant(0, nil, []string{"A"})), true},
		{"fewer than 2, two", domain.TakingFewerThan(2).IsSatisfiedBy(applicant(0, nil, []string{"A", "B"})), false},
		{"enrolled in A", domain.EnrolledIn("A").IsSatisfiedBy(applicant(0, nil, []string{"A"})), true},
		{"enrolled in B", domain.EnrolledIn("B").IsSatisfiedBy(applicant(0, nil, []string{"A"})), false},
	}
	for _, c := range checks {
		if c.got != c.want {
			t.Errorf("%s: got %v", c.name, c.got)
		}
	}
}

func reasons(requirements []domain.Requirement) []string {
	var out []string
	for _, r := range requirements {
		out = append(out, r.Reason)
	}
	return out
}

func TestACourseListsItsRequirementsInOrder(t *testing.T) {
	if got := reasons(domain.ForCourse(algebra(t))); !slices.Equal(got, []string{"needs 20 credits", "needs MATH101", "too many courses", "already enrolled"}) {
		t.Errorf("MATH201: %q", got)
	}
	if got := reasons(domain.ForCourse(art(t))); !slices.Equal(got, []string{"needs 0 credits", "too many courses", "already enrolled"}) {
		t.Errorf("no prerequisite, no prerequisite rule: %q", got)
	}
	if domain.MaxCourses != 5 {
		t.Errorf("MaxCourses = %d", domain.MaxCourses)
	}
}

// ---- anti-corruption layer ------------------------------------------------------

func TestTheGradebookIsTranslatedIntoGradePoints(t *testing.T) {
	gradebook := legacy.NewGradebook()
	gradebook.Put("s1", "MATH101:B+;PHYS201:C;;broken;CHEM:Q;BIO:A+;ART:F-;HIST:D-;GEO:B-; LAT : A")
	grades := adapters.NewGradebookTranscripts(gradebook).Of("s1")
	wantCourses := []string{"MATH101", "PHYS201", "BIO", "ART", "HIST", "GEO", "LAT"}
	wantPoints := []float64{3.3, 2.0, 4.0, 0.0, 0.7, 2.7, 4.0}
	if len(grades) != len(wantCourses) {
		t.Fatalf("broken entries and unknown letters are skipped: got %v", grades)
	}
	for i, grade := range grades {
		if grade.Course != wantCourses[i] || math.Abs(grade.Points-wantPoints[i]) > 1e-9 {
			t.Errorf("grade %d: got %+v, want %s %.1f", i, grade, wantCourses[i], wantPoints[i])
		}
	}
	if got := adapters.NewGradebookTranscripts(gradebook).Of("nobody"); len(got) != 0 {
		t.Errorf("nobody has grades %v", got)
	}
}

func TestTheCompositionRootWiresTheRealAdapters(t *testing.T) {
	students, gradebook := adapters.NewInMemoryStudents(), legacy.NewGradebook()
	root := school.EnrolmentService(students, adapters.NewInMemoryEnrolments(), gradebook)
	_ = students.Add(domain.Student{ID: "s9", Name: "Rui", Credits: 25})
	gradebook.Put("s9", "MATH101:D")
	if got, err := root.Enrol("s9", algebra(t)); got != "enrolled" || err != nil {
		t.Errorf("got %q, %v", got, err)
	}
	_ = students.Add(domain.Student{ID: "s8", Name: "Eva", Credits: 25})
	gradebook.Put("s8", "MATH101:F")
	if got, _ := root.Enrol("s8", algebra(t)); got != "refused: needs MATH101" {
		t.Errorf("got %q", got)
	}
}

// ---- structure ------------------------------------------------------------------

func TestStructureThePortsAreInterfacesAndTheServiceHoldsOnlyThem(t *testing.T) {
	ports := []reflect.Type{reflect.TypeFor[domain.Students](), reflect.TypeFor[domain.Enrolments](), reflect.TypeFor[domain.Transcripts](), reflect.TypeFor[domain.Notifier]()}
	for _, port := range ports {
		if port.Kind() != reflect.Interface {
			t.Errorf("%s must be an interface (a port)", port.Name())
		}
	}
	service := reflect.TypeFor[domain.EnrolmentService]()
	if service.NumField() != 4 {
		t.Fatalf("EnrolmentService should hold its four ports and nothing else; it has %d fields", service.NumField())
	}
	var held []reflect.Type
	for i := range service.NumField() {
		held = append(held, service.Field(i).Type)
	}
	for _, port := range ports {
		if !slices.Contains(held, port) {
			t.Errorf("EnrolmentService should hold a %s", port.Name())
		}
	}
}

func TestStructureTheRulesLiveInSpecificationsNotInTheService(t *testing.T) {
	tree := source(t, "domain/service.go")
	ast.Inspect(tree, func(n ast.Node) bool {
		if ident, ok := n.(*ast.Ident); ok {
			name := strings.ToLower(ident.Name)
			if strings.Contains(name, "credits") || strings.Contains(name, "points") {
				t.Errorf("domain/service.go should not mention %s: the rules live in domain/rules.go", ident.Name)
			}
		}
		return true
	})
	for _, decl := range tree.Decls {
		if gen, ok := decl.(*ast.GenDecl); ok && gen.Tok.String() == "var" {
			t.Errorf("domain/service.go should hold no package-level state")
		}
	}
}

// goFiles lists the non-test Go files under dir.
func goFiles(dir string) []string {
	var files []string
	_ = filepath.WalkDir(dir, func(path string, entry fs.DirEntry, err error) error {
		if err == nil && !entry.IsDir() && strings.HasSuffix(path, ".go") && !strings.HasSuffix(path, "_test.go") {
			files = append(files, filepath.ToSlash(path))
		}
		return nil
	})
	return files
}

func TestStructureTheDomainDependsOnNothingOutsideIt(t *testing.T) {
	domainFiles := goFiles("domain")
	if len(domainFiles) < 4 {
		t.Fatalf("expected the model, the specification, the rules, the ports and the service in domain/")
	}
	for _, file := range domainFiles {
		tree := source(t, file)
		for _, spec := range tree.Imports {
			path, _ := strconv.Unquote(spec.Path.Value)
			if path == "dojo/school" || strings.HasPrefix(path, "dojo/school/adapters") || strings.HasPrefix(path, "dojo/school/legacy") || path == "os" {
				t.Errorf("%s must not import %s", file, path)
			}
		}
		for _, call := range calls(tree) {
			if strings.HasPrefix(call, "fmt.Print") {
				t.Errorf("%s must not print: that is an adapter's job", file)
			}
		}
		ast.Inspect(tree, func(n ast.Node) bool {
			if ident, ok := n.(*ast.Ident); ok && strings.HasPrefix(ident.Name, "InMemory") {
				t.Errorf("%s should not mention %s", file, ident.Name)
			}
			return true
		})
	}
	for _, file := range goFiles(".") {
		if strings.HasPrefix(file, "adapters/") || strings.HasPrefix(file, "legacy/") || file == "app.go" {
			continue
		}
		mentions := count(source(t, file), func(n ast.Node) bool {
			sel, ok := n.(*ast.SelectorExpr)
			return ok && (sel.Sel.Name == "Gradebook" || sel.Sel.Name == "NewGradebook")
		})
		if mentions > 0 {
			t.Errorf("%s: only the adapters and app.go may know the gradebook", file)
		}
	}
}
