package customers_test

import (
	"encoding/json"
	"fmt"
	"maps"
	"net/http"
	"reflect"
	"strings"
	"testing"

	"dojo/customers"
)

const hedy = `{"givenName": "Hedy", "familyName": "Lamarr", "emails": ["hedy@example.com"], "country": "AT"}`

func newAPI() http.Handler { return customers.NewHandler(customers.NewStore()) }

func (a answer) wantProblem(status int) {
	a.t.Helper()
	a.wantStatus(status).wantHeader("Content-Type", "application/problem+json")
}

// wantBody compares the whole JSON body.
func (a answer) wantBody(want string) answer {
	a.t.Helper()
	var wanted any
	if err := json.Unmarshal([]byte(want), &wanted); err != nil {
		a.t.Fatal(err)
	}
	if !reflect.DeepEqual(a.json(), wanted) {
		a.t.Errorf("the body is %s, want %s", a.Body, want)
	}
	return a
}

// The old client keeps working (the same contract as legacy_client_contract_test.go).

func TestV1ReadsKeepTheirShape(t *testing.T) {
	api := newAPI()
	send(t, api, "GET", "/customers/1", "").wantStatus(200).wantBody(
		`{"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "phone": "+44 20 7946 0001", "status": "ACTIVE"}`)
	send(t, api, "GET", "/customers/2", "").wantBody(
		`{"id": 2, "name": "Linus Torvalds", "email": "linus@example.org", "phone": "+358 9 0000 0002", "status": "INACTIVE"}`)
	send(t, api, "GET", "/customers/3", "").want("INACTIVE", "status")
}

func TestV1SignupsKeepWorkingAndIgnoreFieldsTheyDoNotKnow(t *testing.T) {
	api := newAPI()
	send(t, api, "POST", "/customers", `{"name": "Alan Turing", "email": "alan@example.com", "nickname": "Prof"}`).
		wantStatus(201).
		wantHeader("Location", "/customers/4").
		wantBody(`{"id": 4, "name": "Alan Turing", "email": "alan@example.com", "phone": null, "status": "ACTIVE"}`)
	send(t, api, "GET", "/customers/424242", "").wantProblem(404)
}

func TestV1SignupsAreStillValidated(t *testing.T) {
	send(t, newAPI(), "POST", "/customers", `{"name": "", "email": "a@example.com"}`).wantProblem(400)
	send(t, newAPI(), "POST", "/customers", `{"name": "A", "email": "not-an-email"}`).wantProblem(400)
}

func TestANameWithoutASpaceHasAnEmptyFamilyName(t *testing.T) {
	api := newAPI()
	send(t, api, "POST", "/customers", `{"name": "Plato", "email": "p@example.com"}`).want("Plato", "name")
	send(t, api, "GET", "/v2/customers/4", "").want("Plato", "givenName").want("", "familyName")
}

// Version 1 announces its end.

func TestV1AnswersAreDeprecatedWithASunsetAndASuccessor(t *testing.T) {
	api := newAPI()
	read := send(t, api, "GET", "/customers/1", "")
	signup := send(t, api, "POST", "/customers", `{"name": "Katherine Johnson", "email": "kj@example.com"}`)
	for id, answer := range map[int]answer{1: read, 4: signup} {
		answer.wantHeader("Deprecation", "@1793491200").wantHeader("Sunset", "Tue, 01 Jun 2027 00:00:00 GMT")
		link := answer.Header().Get("Link")
		for _, want := range []string{
			fmt.Sprintf(`</v2/customers/%d>; rel="successor-version"`, id),
			`<https://api.dojo.example/docs/migrate-to-v2>; rel="deprecation"`,
		} {
			if !strings.Contains(link, want) {
				t.Errorf("Link: %s does not have %s", link, want)
			}
		}
	}
}

func TestV2IsNotDeprecated(t *testing.T) {
	send(t, newAPI(), "GET", "/v2/customers/1", "").wantStatus(200).
		wantHeader("Deprecation", "").wantHeader("Sunset", "")
}

// Version 2.

func TestV2ServesTheNewModel(t *testing.T) {
	api := newAPI()
	send(t, api, "GET", "/v2/customers/2", "").wantStatus(200).wantBody(`{
		"id": 2, "givenName": "Linus", "familyName": "Torvalds", "emails": ["linus@example.org", "lt@example.com"],
		"phoneNumber": "+358 9 0000 0002", "status": "INACTIVE", "country": "FI"}`)
	send(t, api, "GET", "/v2/customers/3", "").want("SUSPENDED", "status")
	send(t, api, "GET", "/v2/customers/424242", "").wantProblem(404)
}

func TestV2SignupsUseTheNewShape(t *testing.T) {
	send(t, newAPI(), "POST", "/v2/customers", hedy).wantStatus(201).
		wantHeader("Location", "/v2/customers/4").
		wantBody(`{
			"id": 4, "givenName": "Hedy", "familyName": "Lamarr", "emails": ["hedy@example.com"],
			"phoneNumber": null, "status": "ACTIVE", "country": "AT"}`)
}

func TestV2SignupsAreValidated(t *testing.T) {
	for _, wrong := range []map[string]any{
		{"country": nil}, {"country": "at"}, {"country": "AUT"}, {"emails": []string{}},
		{"emails": []string{"hedy@example.com", "nope"}}, {"givenName": " "}, {"familyName": nil},
	} {
		t.Run(fmt.Sprint(wrong), func(t *testing.T) {
			signup := map[string]any{}
			if err := json.Unmarshal([]byte(hedy), &signup); err != nil {
				t.Fatal(err)
			}
			maps.Copy(signup, wrong)
			body, _ := json.Marshal(signup)
			send(t, newAPI(), "POST", "/v2/customers", string(body)).wantProblem(400)
		})
	}
}

func TestOneCustomerTwoRepresentations(t *testing.T) {
	api := newAPI()
	send(t, api, "POST", "/v2/customers", `{
		"givenName": "Margaret", "familyName": "Hamilton", "country": "US",
		"emails": ["margaret@example.com", "mh@example.org"]}`).wantStatus(201)
	send(t, api, "GET", "/customers/4", "").
		want("Margaret Hamilton", "name").want("margaret@example.com", "email")

	send(t, api, "POST", "/customers", `{"name": "Barbara Liskov", "email": "b@example.com", "phone": "+1 617"}`).
		wantStatus(201)
	send(t, api, "GET", "/v2/customers/5", "").wantBody(`{
		"id": 5, "givenName": "Barbara", "familyName": "Liskov", "emails": ["b@example.com"],
		"phoneNumber": "+1 617", "status": "ACTIVE", "country": null}`)
}

func TestEachRepresentationHasItsOwnETagAndRevalidatesWith304(t *testing.T) {
	api := newAPI()
	const v1, v2 = "/customers/1", "/v2/customers/1"
	etag := map[string]string{}
	for _, path := range []string{v1, v2} {
		etag[path] = send(t, api, "GET", path, "").Header().Get("ETag")
		if etag[path] == "" {
			t.Fatalf("%s has no ETag", path)
		}
	}
	send(t, api, "GET", v1, "", "If-None-Match", etag[v1]).wantStatus(304)
	send(t, api, "GET", v2, "", "If-None-Match", etag[v2]).wantStatus(304)
	send(t, api, "GET", v1, "", "If-None-Match", etag[v2]).wantStatus(200)
	send(t, api, "GET", v2, "", "If-None-Match", etag[v1]).wantStatus(200)
	if send(t, api, "POST", "/v2/customers", hedy).Header().Get("ETag") == "" {
		t.Error("a sign-up has no ETag")
	}
}
