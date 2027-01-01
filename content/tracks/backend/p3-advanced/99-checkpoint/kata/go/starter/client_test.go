package statements_test

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
)

// answer is a response, with helpers to look into it.
type answer struct {
	*httptest.ResponseRecorder
	t *testing.T
}

// send calls the handler in memory. headers are pairs: a name and its value.
func send(t *testing.T, handler http.Handler, method, target, body string, headers ...string) answer {
	t.Helper()
	request := httptest.NewRequest(method, target, strings.NewReader(body))
	if body != "" {
		request.Header.Set("Content-Type", "application/json")
	}
	for i := 0; i+1 < len(headers); i += 2 {
		request.Header.Set(headers[i], headers[i+1])
	}
	recorder := httptest.NewRecorder()
	handler.ServeHTTP(recorder, request)
	return answer{recorder, t}
}

// wantStatus stops the test on another status.
func (a answer) wantStatus(want int) answer {
	a.t.Helper()
	if a.Code != want {
		a.t.Fatalf("status %d, want %d; body: %s", a.Code, want, a.Body)
	}
	return a
}

// json decodes the body; numbers are float64.
func (a answer) json() any {
	a.t.Helper()
	var value any
	if err := json.Unmarshal(a.Body.Bytes(), &value); err != nil {
		a.t.Fatalf("the body is not JSON: %v: %s", err, a.Body)
	}
	return value
}

// at returns the value at a path of the JSON body, such as at("items", 0, "id"), or nil.
func (a answer) at(path ...any) any {
	a.t.Helper()
	value := a.json()
	for _, step := range path {
		switch key := step.(type) {
		case string:
			object, _ := value.(map[string]any)
			value = object[key]
		case int:
			list, _ := value.([]any)
			if key >= len(list) {
				return nil
			}
			value = list[key]
		}
	}
	return value
}

// want checks one value of the JSON body.
func (a answer) want(want any, path ...any) answer {
	a.t.Helper()
	if number, ok := want.(int); ok {
		want = float64(number)
	}
	if got := a.at(path...); !reflect.DeepEqual(got, want) {
		a.t.Errorf("%v is %v, want %v; body: %s", path, got, want, a.Body)
	}
	return a
}

// wantHeader checks one header.
func (a answer) wantHeader(name, want string) answer {
	a.t.Helper()
	if got := a.Header().Get(name); got != want {
		a.t.Errorf("%s: %q, want %q", name, got, want)
	}
	return a
}
