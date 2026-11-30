package shortener_test

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"sync"
	"testing"

	"dojo/shortener"
)

const base = "https://sho.rt"

var codePattern = regexp.MustCompile(`^[A-Za-z0-9]{7}$`)

func open(t *testing.T, file string) *shortener.Service {
	t.Helper()
	s, err := shortener.Open(file, base)
	if err != nil {
		t.Fatalf("Open(%q): %v", file, err)
	}
	t.Cleanup(func() { _ = s.Close() })
	return s
}

func dataFile(t *testing.T) string {
	return filepath.Join(t.TempDir(), "links.jsonl")
}

func do(s http.Handler, method, path, body string) *httptest.ResponseRecorder {
	request := httptest.NewRequest(method, path, strings.NewReader(body))
	recorder := httptest.NewRecorder()
	s.ServeHTTP(recorder, request)
	return recorder
}

type link struct {
	Code     string `json:"code"`
	URL      string `json:"url"`
	ShortURL string `json:"short_url"`
}

func shorten(t *testing.T, s http.Handler, target string) (int, link) {
	t.Helper()
	response := do(s, http.MethodPost, "/links", fmt.Sprintf(`{"url": %q}`, target))
	var got link
	if response.Code < 300 {
		if err := json.Unmarshal(response.Body.Bytes(), &got); err != nil {
			t.Fatalf("POST /links answered %q, not JSON: %v", response.Body.String(), err)
		}
	}
	return response.Code, got
}

func TestCreateAnswers201WithTheLink(t *testing.T) {
	s := open(t, dataFile(t))
	response := do(s, http.MethodPost, "/links", `{"url": "https://example.com/a?b=1"}`)
	if response.Code != http.StatusCreated {
		t.Fatalf("status %d, want 201 (body %q)", response.Code, response.Body.String())
	}
	if got := response.Header().Get("Content-Type"); !strings.HasPrefix(got, "application/json") {
		t.Errorf("Content-Type %q, want application/json", got)
	}
	var got link
	if err := json.Unmarshal(response.Body.Bytes(), &got); err != nil {
		t.Fatalf("body %q is not JSON: %v", response.Body.String(), err)
	}
	if !codePattern.MatchString(got.Code) {
		t.Errorf("code %q is not 7 letters and digits", got.Code)
	}
	if got.URL != "https://example.com/a?b=1" || got.ShortURL != base+"/"+got.Code {
		t.Errorf("got %+v, want the url and %s/<code>", got, base)
	}
	if location := response.Header().Get("Location"); location != got.ShortURL {
		t.Errorf("Location %q, want %q", location, got.ShortURL)
	}
}

func TestTheCodeRedirectsWith301(t *testing.T) {
	s := open(t, dataFile(t))
	_, created := shorten(t, s, "http://example.com/page")
	response := do(s, http.MethodGet, "/"+created.Code, "")
	if response.Code != http.StatusMovedPermanently {
		t.Fatalf("status %d, want 301", response.Code)
	}
	if location := response.Header().Get("Location"); location != "http://example.com/page" {
		t.Errorf("Location %q, want the original URL", location)
	}
}

func TestTheSameURLKeepsItsCode(t *testing.T) {
	s := open(t, dataFile(t))
	_, first := shorten(t, s, "https://example.com/same")
	status, second := shorten(t, s, "https://example.com/same")
	if status != http.StatusOK {
		t.Errorf("status %d for a URL already shortened, want 200", status)
	}
	if second.Code != first.Code || second.ShortURL != first.ShortURL {
		t.Errorf("codes %q and %q, want one code per URL", first.Code, second.Code)
	}
}

func TestDifferentURLsGetDifferentCodes(t *testing.T) {
	s := open(t, dataFile(t))
	seen := map[string]bool{}
	for i := range 200 {
		_, got := shorten(t, s, fmt.Sprintf("https://example.com/%d", i))
		if seen[got.Code] {
			t.Fatalf("code %q given twice", got.Code)
		}
		seen[got.Code] = true
	}
}

func TestBadRequestsAre400WithAnError(t *testing.T) {
	s := open(t, dataFile(t))
	for _, body := range []string{
		`not json`,
		`{"link": "https://example.com"}`,
		`{"url": "example.com/a"}`,
		`{"url": "ftp://example.com/a"}`,
		`{"url": "https://"}`,
		`{"url": "javascript:alert(1)"}`,
		fmt.Sprintf(`{"url": "https://example.com/%s"}`, strings.Repeat("a", 2048)),
	} {
		response := do(s, http.MethodPost, "/links", body)
		if response.Code != http.StatusBadRequest {
			t.Errorf("body %.40q: status %d, want 400", body, response.Code)
			continue
		}
		var got struct {
			Error string `json:"error"`
		}
		if err := json.Unmarshal(response.Body.Bytes(), &got); err != nil || got.Error == "" {
			t.Errorf("body %.40q: answer %q, want {\"error\": \"...\"}", body, response.Body.String())
		}
	}
}

func TestOtherMethodsOnLinksAre405(t *testing.T) {
	s := open(t, dataFile(t))
	for _, method := range []string{http.MethodGet, http.MethodPut, http.MethodDelete} {
		response := do(s, method, "/links", "")
		if response.Code != http.StatusMethodNotAllowed || response.Header().Get("Allow") != "POST" {
			t.Errorf("%s /links: status %d, Allow %q, want 405 and POST", method, response.Code, response.Header().Get("Allow"))
		}
	}
}

func TestAnUnknownCodeIs404(t *testing.T) {
	s := open(t, dataFile(t))
	if response := do(s, http.MethodGet, "/Zz9Zz9Z", ""); response.Code != http.StatusNotFound {
		t.Errorf("status %d, want 404", response.Code)
	}
}

func TestHealthz(t *testing.T) {
	s := open(t, dataFile(t))
	response := do(s, http.MethodGet, "/healthz", "")
	if response.Code != http.StatusOK || !strings.Contains(strings.ReplaceAll(response.Body.String(), " ", ""), `"status":"ok"`) {
		t.Errorf("GET /healthz: %d %q, want 200 and {\"status\": \"ok\"}", response.Code, response.Body.String())
	}
}

func TestLinksSurviveARestart(t *testing.T) {
	file := dataFile(t)
	first, err := shortener.Open(file, base)
	if err != nil {
		t.Fatal(err)
	}
	_, a := shorten(t, first, "https://example.com/a")
	_, b := shorten(t, first, "https://example.com/b")
	if err := first.Close(); err != nil {
		t.Fatal(err)
	}

	again := open(t, file)
	if location := do(again, http.MethodGet, "/"+a.Code, "").Header().Get("Location"); location != "https://example.com/a" {
		t.Errorf("after a restart %s redirects to %q", a.Code, location)
	}
	if _, same := shorten(t, again, "https://example.com/b"); same.Code != b.Code {
		t.Errorf("after a restart the URL got code %q, want %q", same.Code, b.Code)
	}
}

func TestEveryLinkIsOneJSONLineInTheFile(t *testing.T) {
	file := dataFile(t)
	s := open(t, file)
	_, a := shorten(t, s, "https://example.com/a")
	// Written before the answer: the file already has it, without Close.
	data, err := os.ReadFile(file)
	if err != nil {
		t.Fatal(err)
	}
	lines := strings.Split(strings.TrimSuffix(string(data), "\n"), "\n")
	if len(lines) != 1 || !strings.HasSuffix(string(data), "\n") {
		t.Fatalf("file %q, want one line ending in \\n", data)
	}
	var got map[string]string
	if err := json.Unmarshal([]byte(lines[0]), &got); err != nil || got["code"] != a.Code || got["url"] != "https://example.com/a" {
		t.Errorf("line %q, want {\"code\":%q,\"url\":\"https://example.com/a\"}", lines[0], a.Code)
	}
}

func TestAHalfWrittenLastLineIsIgnored(t *testing.T) {
	file := dataFile(t)
	content := `{"code":"Abc1234","url":"https://example.com/kept"}` + "\n" + `{"code":"Xyz98`
	if err := os.WriteFile(file, []byte(content), 0o600); err != nil {
		t.Fatal(err)
	}
	s := open(t, file)
	if location := do(s, http.MethodGet, "/Abc1234", "").Header().Get("Location"); location != "https://example.com/kept" {
		t.Errorf("the complete line was not loaded (Location %q)", location)
	}
	_, added := shorten(t, s, "https://example.com/new")
	_ = s.Close()

	again := open(t, file)
	if location := do(again, http.MethodGet, "/"+added.Code, "").Header().Get("Location"); location != "https://example.com/new" {
		t.Errorf("the link added after the half line is lost after a restart (Location %q)", location)
	}
}

func TestACorruptLineInTheMiddleIsAnError(t *testing.T) {
	file := dataFile(t)
	content := "garbage\n" + `{"code":"Abc1234","url":"https://example.com/kept"}` + "\n"
	if err := os.WriteFile(file, []byte(content), 0o600); err != nil {
		t.Fatal(err)
	}
	if s, err := shortener.Open(file, base); err == nil {
		_ = s.Close()
		t.Error("Open accepted a file with a line that is not a link")
	}
}

func TestConcurrentRequests(t *testing.T) {
	s := open(t, dataFile(t))
	var wg sync.WaitGroup
	codes := make([]string, 50)
	for i := range 50 {
		wg.Go(func() {
			response := do(s, http.MethodPost, "/links", fmt.Sprintf(`{"url": "https://example.com/%d"}`, i%10))
			var got link
			_ = json.Unmarshal(response.Body.Bytes(), &got)
			codes[i] = got.Code
			do(s, http.MethodGet, "/"+got.Code, "")
		})
	}
	wg.Wait()
	for i := range 50 {
		if codes[i] != codes[i%10] {
			t.Fatalf("URL %d got codes %q and %q under concurrent requests", i%10, codes[i%10], codes[i])
		}
	}
}
