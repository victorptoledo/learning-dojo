package links_test

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"regexp"
	"strings"
	"sync"
	"testing"

	"dojo/links"
)

func start() http.Handler { return links.NewHandler(links.NewShortener()) }

func shorten(t *testing.T, handler http.Handler, url, code string) answer {
	t.Helper()
	body, err := json.Marshal(map[string]string{"url": url, "code": code})
	if err != nil {
		t.Fatal(err)
	}
	return send(t, handler, "POST", "/links", string(body))
}

func TestACustomCodeRedirectsWith302ToTheTarget(t *testing.T) {
	handler := start()
	created := shorten(t, handler, "https://example.com/docs?page=2", "docs-2").wantStatus(201).
		want("docs-2", "code").want("https://example.com/docs?page=2", "url").want(0, "clicks")
	if location := created.Header().Get("Location"); !strings.HasSuffix(location, "/links/docs-2") {
		t.Errorf("Location: %q, want .../links/docs-2", location)
	}
	send(t, handler, "GET", "/docs-2", "").wantStatus(302).
		wantHeader("Location", "https://example.com/docs?page=2")
}

func TestGeneratedCodesAreSevenLettersOrDigitsAndUnique(t *testing.T) {
	handler, pattern, codes := start(), regexp.MustCompile(`^[A-Za-z0-9]{7}$`), map[string]bool{}
	for i := range 40 {
		body := fmt.Sprintf(`{"url": "https://example.com/%d"}`, i)
		code, _ := send(t, handler, "POST", "/links", body).wantStatus(201).at("code").(string)
		if !pattern.MatchString(code) {
			t.Errorf("code %q is not seven letters or digits", code)
		}
		codes[code] = true
	}
	if len(codes) != 40 {
		t.Errorf("%d different codes, want 40", len(codes))
	}
}

func TestOnlyAbsoluteHTTPAndHTTPSURLsAreAccepted(t *testing.T) {
	handler := start()
	for _, url := range []string{
		"ftp://example.com/file", "/relative/path", "javascript:alert(1)", "not a url", "https://",
		"https://exam ple.com", "",
	} {
		t.Run(url, func(t *testing.T) { shorten(t, handler, url, "").wantStatus(400) })
	}
	send(t, handler, "POST", "/links", "{}").wantStatus(400)
	shorten(t, handler, "http://example.com", "").wantStatus(201)
}

func TestCustomCodesMustBeValidAndFree(t *testing.T) {
	handler := start()
	for _, code := range []string{"ab", "has space", strings.Repeat("x", 21), "tab\tcode"} {
		t.Run(code, func(t *testing.T) { shorten(t, handler, "https://example.com", code).wantStatus(400) })
	}
	shorten(t, handler, "https://example.com", "taken-code").wantStatus(201)
	taken := shorten(t, handler, "https://other.com", "taken-code").wantStatus(409)
	if detail, _ := taken.at("detail").(string); !strings.Contains(detail, "taken-code") {
		t.Errorf("the detail %q does not name the code", detail)
	}
	send(t, handler, "GET", "/links/taken-code", "").want("https://example.com", "url")
}

func TestUnknownCodesAre404(t *testing.T) {
	handler := start()
	for _, path := range []string{"/nope-nope", "/links/nope-nope"} {
		send(t, handler, "GET", path, "").wantStatus(404).wantHeader("Content-Type", "application/problem+json")
	}
}

func TestEveryRedirectCountsOneClickEvenConcurrently(t *testing.T) {
	handler := start()
	shorten(t, handler, "https://example.com/hot", "hot-link").wantStatus(201)
	var group sync.WaitGroup
	for range 8 {
		group.Go(func() {
			for range 250 {
				handler.ServeHTTP(httptest.NewRecorder(), httptest.NewRequest("GET", "/hot-link", nil))
			}
		})
	}
	group.Wait()
	send(t, handler, "GET", "/links/hot-link", "").want(2000, "clicks")
}

func TestTopListsTheMostClickedFirstAndTiesByCode(t *testing.T) {
	handler := start()
	for _, link := range []struct {
		code   string
		clicks int
	}{{"top-d", 1}, {"top-a", 2}, {"top-b", 3}, {"top-c", 2}} {
		shorten(t, handler, "https://example.com/"+link.code, link.code).wantStatus(201)
		for range link.clicks {
			send(t, handler, "GET", "/"+link.code, "").wantStatus(302)
		}
	}
	send(t, handler, "GET", "/links/top?limit=3", "").wantStatus(200).
		want("top-b", 0, "code").want(3, 0, "clicks").
		want("top-a", 1, "code").want("top-c", 2, "code").want(nil, 3)
	send(t, handler, "GET", "/links/top", "").want("top-d", 3, "code")
}

func TestALimitOutOfRangeIs400(t *testing.T) {
	handler := start()
	for _, limit := range []string{"0", "-1", "101", "many"} {
		t.Run(limit, func(t *testing.T) { send(t, handler, "GET", "/links/top?limit="+limit, "").wantStatus(400) })
	}
}
