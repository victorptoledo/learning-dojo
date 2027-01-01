package orders

import (
	"cmp"
	"encoding/json"
	"fmt"
	"math"
	"net/http"
	"net/url"
	"slices"
	"strconv"
	"strings"
)

const maxSize = 100

// page is one page of a filtered, sorted orders collection.
type page struct {
	Items      []Order `json:"items"`
	Page       int     `json:"page"`
	Size       int     `json:"size"`
	TotalItems int     `json:"totalItems"`
	TotalPages int     `json:"totalPages"`
}

type comparison func(a, b Order) int

var sortable = map[string]comparison{
	"createdAt":  func(a, b Order) int { return a.CreatedAt.Compare(b.CreatedAt) },
	"id":         func(a, b Order) int { return cmp.Compare(a.ID, b.ID) },
	"totalCents": func(a, b Order) int { return cmp.Compare(a.TotalCents, b.TotalCents) },
}

// NewHandler serves the orders collection, one order, and the cancellation of an order.
func NewHandler(store *Store) http.Handler {
	api := api{store}
	mux := http.NewServeMux()
	mux.Handle("GET /orders", handler(api.list))
	mux.Handle("POST /orders", handler(api.place))
	mux.Handle("GET /orders/{id}", handler(api.one(store.Find)))
	mux.Handle("POST /orders/{id}/cancellation", handler(api.one(store.Cancel)))
	return mux
}

// handler is a handler that may fail before it writes anything.
type handler func(http.ResponseWriter, *http.Request) error

func (h handler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if err := h(w, r); err != nil {
		writeError(w, r, err)
	}
}

type api struct {
	store *Store
}

func (a api) list(w http.ResponseWriter, r *http.Request) error {
	query := r.URL.Query()
	number, err := numberOf(query, "page", 1, math.MaxInt32)
	if err != nil {
		return err
	}
	size, err := numberOf(query, "size", 10, maxSize)
	if err != nil {
		return err
	}
	status := Status(query.Get("status"))
	if query.Has("status") && !slices.Contains(Statuses, status) {
		return ParameterError{"status", fmt.Sprintf("status %q is not one of %v", status, Statuses)}
	}
	compare, err := comparisonOf(cmp.Or(query.Get("sort"), "id"))
	if err != nil {
		return err
	}
	matching := slices.DeleteFunc(a.store.All(), func(order Order) bool {
		return query.Has("status") && order.Status != status ||
			query.Has("customer") && order.Customer != query.Get("customer")
	})
	slices.SortFunc(matching, compare)

	total := len(matching)
	start := min((number-1)*size, total)
	result := page{
		Items: matching[start:min(start+size, total)], Page: number, Size: size,
		TotalItems: total, TotalPages: (total + size - 1) / size,
	}
	w.Header().Set("Link", links(r, number, result.TotalPages))
	return writeJSON(w, http.StatusOK, result)
}

func (a api) place(w http.ResponseWriter, r *http.Request) error {
	var request OrderRequest
	if err := json.NewDecoder(r.Body).Decode(&request); err != nil {
		return errMalformed
	}
	if err := request.Validate(); err != nil {
		return err
	}
	order := a.store.Place(request)
	w.Header().Set("Location", fmt.Sprintf("http://%s/orders/%d", r.Host, order.ID))
	return writeJSON(w, http.StatusCreated, order)
}

// one answers with the order that an action gives for the ID in the path.
func (a api) one(action func(id int64) (Order, error)) handler {
	return func(w http.ResponseWriter, r *http.Request) error {
		id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
		if err != nil {
			return NotFoundError{}
		}
		order, err := action(id)
		if err != nil {
			return err
		}
		return writeJSON(w, http.StatusOK, order)
	}
}

func numberOf(query url.Values, name string, fallback, limit int) (int, error) {
	if !query.Has(name) {
		return fallback, nil
	}
	number, err := strconv.Atoi(query.Get(name))
	if err != nil || number < 1 || number > limit {
		return 0, ParameterError{name, fmt.Sprintf("%s must be a whole number from 1 to %d", name, limit)}
	}
	return number, nil
}

// comparisonOf turns "totalCents,-id" into ascending total, then descending ID.
func comparisonOf(sort string) (comparison, error) {
	var keys []comparison
	for key := range strings.SplitSeq(sort, ",") {
		field, descending := strings.CutPrefix(key, "-")
		compare, ok := sortable[field]
		if !ok {
			return nil, ParameterError{"sort", fmt.Sprintf("sort field %q is not one of createdAt, id, totalCents", field)}
		}
		if descending {
			ascending := compare
			compare = func(a, b Order) int { return ascending(b, a) }
		}
		keys = append(keys, compare)
	}
	return func(a, b Order) int {
		for _, compare := range keys {
			if result := compare(a, b); result != 0 {
				return result
			}
		}
		return cmp.Compare(a.ID, b.ID)
	}, nil
}

func links(r *http.Request, number, totalPages int) string {
	link := func(number int, rel string) string {
		query := r.URL.Query()
		query.Set("page", strconv.Itoa(number))
		return fmt.Sprintf(`<http://%s%s?%s>; rel="%s"`, r.Host, r.URL.Path, query.Encode(), rel)
	}
	last := max(totalPages, 1)
	all := []string{link(1, "first")}
	if number > 1 {
		all = append(all, link(min(number-1, last), "prev"))
	}
	if number < totalPages {
		all = append(all, link(number+1, "next"))
	}
	return strings.Join(append(all, link(last, "last")), ", ")
}

func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}
