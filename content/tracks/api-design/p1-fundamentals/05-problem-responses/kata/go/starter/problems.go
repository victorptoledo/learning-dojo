package bank

import (
	"net/http"
)

// problemTypes is the base of every problem type URI.
const problemTypes = "https://api.dojo.example/problems/"

// writeError answers any error with an RFC 9457 problem detail.
func writeError(w http.ResponseWriter, r *http.Request, err error) {
	panic("todo answer each kind of error with its problem; see the README")
}
