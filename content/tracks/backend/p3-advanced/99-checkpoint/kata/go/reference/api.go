package statements

import (
	"cmp"
	"net/http"
	"strconv"
)

// NewHandler is the HTTP side of the API.
func NewHandler(accounts *AccountService, slo *SloTracker) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /slo", func(w http.ResponseWriter, _ *http.Request) { respond(w, slo.Report(), nil) })
	handle := func(pattern string, action func(r *http.Request, user string, id int64) (any, error)) {
		mux.HandleFunc(pattern, func(w http.ResponseWriter, r *http.Request) {
			user, err := userOf(r)
			if err != nil {
				respond(w, nil, err)
				return
			}
			id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
			if err != nil {
				respond(w, nil, errAccountNotFound)
				return
			}
			value, err := action(r, user, id)
			respond(w, value, err)
		})
	}
	handle("GET /accounts/{id}", func(_ *http.Request, user string, id int64) (any, error) {
		return accounts.Get(user, id)
	})
	handle("PATCH /accounts/{id}", func(r *http.Request, user string, id int64) (any, error) {
		update, err := readUpdate(r)
		if err != nil {
			return nil, err
		}
		return accounts.Rename(user, id, update)
	})
	handle("GET /accounts/{id}/entries", func(r *http.Request, user string, id int64) (any, error) {
		query := r.URL.Query()
		size, err := strconv.Atoi(cmp.Or(query.Get("size"), "20"))
		if err != nil {
			return nil, badRequest("size must be a number")
		}
		return accounts.Entries(r.Context(), user, id, query.Get("q"), cmp.Or(query.Get("sort"), "-bookedOn"), size)
	})
	handle("GET /accounts/{id}/balance", func(r *http.Request, user string, id int64) (any, error) {
		currency := r.URL.Query().Get("in")
		if currency == "" {
			return nil, badRequest("in must be a currency")
		}
		return accounts.Balance(r.Context(), user, id, currency)
	})
	return measure(slo, mux)
}
